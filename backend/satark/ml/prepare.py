"""Build the training table from the raw files.

    python -m satark.ml.prepare

Three labels: scam (someone tries to steal), promo (advertising, annoying but honest) and safe.
"""

import random
import re
import urllib.request

import numpy as np
import pandas as pd
from scipy.sparse.csgraph import connected_components
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors

from ..paths import DATA, RAW
from ..text import for_model, tidy
from .templates import (
    BAD_LINKS,
    BANKS,
    CITIES,
    NAMES,
    SAFE,
    SCAM,
    fake_date,
    fake_phone,
    fill,
)

GITHUB = "https://raw.githubusercontent.com"
SOURCES = {
    "imc25_smishing.csv": f"{GITHUB}/reportsmishing/Smishing-Dataset-IMC25/HEAD/dataset/"
    "final_dataset_output.csv",
    "india_sms.csv": f"{GITHUB}/junioralive/india-spam-sms-classification/HEAD/dataset/"
    "spam_ham_india.csv",
    "uci_sms.tsv": f"{GITHUB}/justmarkham/pycon-2016-tutorial/master/data/sms.tsv",
}
GLOBAL_SCAMS = 2500  # reported outside India, for variety
COPIES = 12  # messages made from each hand-written pattern
SIMILAR = 0.75  # messages at least this alike always land in the same split

MAX_TEST_GROUP = 40


def download() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in SOURCES.items():
        if not (RAW / name).exists():
            urllib.request.urlretrieve(url, RAW / name)


def fill_placeholders(text: str, rng: random.Random) -> str:
    """Put made-up values where the researchers removed real ones.

    The removed details look like <URL> or <DATE_TIME> and appear only in the scam file. Left alone,
    the model would learn "has a placeholder, so it is a scam" and look perfect for no good reason.
    """
    brand = rng.choice(BANKS).split()[0].lower()
    code = "".join(rng.choices("abcdefghjkmnpqrstuvwxyz23456789", k=6))
    values = {
        "URL": lambda: rng.choice(BAD_LINKS).format(b=brand, r=code),
        "DATE_TIME": lambda: rng.choice([fake_date(rng), "today", "tonight", "24 hours"]),
        "NAMED_ENTITY": lambda: rng.choice([*BANKS, *NAMES]),
        "LOCATION": lambda: rng.choice(CITIES),
        "NRP": lambda: "Indian",
        "PHONE_NUMBER": lambda: fake_phone(rng),
        "EMAIL_ADDRESS": lambda: f"{rng.choice(NAMES).lower()}@gmail.com",
        "IP_ADDRESS": lambda: "",
    }

    def number() -> str:  # every other tag was some kind of number
        return str(rng.randint(1000, 10**9))

    return re.sub(r"<\s?([A-Z_ ]+?)\s?>", lambda m: values.get(m.group(1), number)(), text)


def usable(text: str) -> bool:
    letters = sum(c.isalpha() for c in text)
    words = text.split()
    return 15 <= len(text) <= 700 and letters >= 12 and max(map(len, words)) < 90 and len(words) > 2


def reported_scams(rng: random.Random) -> pd.DataFrame:
    df = pd.read_csv(RAW / "imc25_smishing.csv", low_memory=False)
    df = df[~df["scam_type"].isin(["spam", "wrong number"])]  # ads and small talk, not theft
    india = (df["original_network_country"] == "IND") | (df["language"] == "Hindi")
    english = df["language"] == "English"
    rows = [df[india & (english | (df["language"] == "Hindi"))].assign(source="reported_india")]
    world = df[~india & english].drop_duplicates("text")
    rows.append(world.sample(GLOBAL_SCAMS, random_state=0).assign(source="reported_world"))
    out = pd.concat(rows)[["text", "source"]].drop_duplicates("text")
    out["text"] = [fill_placeholders(t, rng) for t in out["text"]]
    return out.assign(label="scam")


def india_sms() -> pd.DataFrame:
    df = pd.read_csv(RAW / "india_sms.csv").rename(columns={"Msg": "text"})
    # In this file "spam" means shop and telecom advertising, which is not the same as a scam.
    label = df["Label"].map({"spam": "promo", "ham": "safe"})
    return df.assign(label=label, source="india_sms")[["text", "source", "label"]]


def personal_sms() -> pd.DataFrame:
    df = pd.read_csv(RAW / "uci_sms.tsv", sep="\t", names=["label", "text"], quoting=3)
    df = df[df["label"] == "ham"]
    return df.assign(label="safe", source="uci_sms")[["text", "source", "label"]]


def synthetic(rng: random.Random) -> pd.DataFrame:
    rows = [
        {"text": fill(template, rng), "label": label, "source": f"synthetic_{label}",
         "pattern": f"{label}{n}"}
        for label, templates in (("safe", SAFE), ("scam", SCAM))
        for n, template in enumerate(templates)
        for _ in range(COPIES)
    ]
    return pd.DataFrame(rows)


def group_similar(df: pd.DataFrame) -> np.ndarray:
    """Give near-identical messages one group id, so no template sits in both train and test."""
    words = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=2)
    vectors = words.fit_transform(df["masked"])
    near = NearestNeighbors(radius=1 - SIMILAR, metric="cosine").fit(vectors)
    graph = near.radius_neighbors_graph(vectors).tolil()
    for rows in df.groupby("pattern").groups.values():  # copies of one hand-written pattern
        graph[rows[0], list(rows)] = 1
    return connected_components(graph.tocsr(), directed=False)[1]


def split(df: pd.DataFrame) -> pd.Series:
    """About 70% train, 15% validation, 15% test, keeping whole groups together.

    A very large group (one scam sent in hundreds of versions) would swamp a small split and decide
    the score on its own, so those always go to train.
    """
    rng = np.random.default_rng(0)
    groups = df["group"].unique()
    draw = pd.Series(rng.random(len(groups)), index=groups)
    sizes = df["group"].value_counts()
    draw[sizes.index[sizes > MAX_TEST_GROUP]] = 0.0
    return pd.cut(df["group"].map(draw), [-1, 0.70, 0.85, 1], labels=["train", "val", "test"])


def main() -> None:
    download()
    rng = random.Random(0)
    df = pd.concat([reported_scams(rng), india_sms(), personal_sms(), synthetic(rng)])
    df = df.dropna(subset=["text"])
    df["text"] = df["text"].map(tidy)
    df = df[df["text"].map(usable)]
    df["masked"] = df["text"].map(for_model)
    clash = df.groupby("masked")["label"].transform("nunique") > 1
    df = df[~clash].drop_duplicates("masked").reset_index(drop=True)
    df["group"] = group_similar(df)
    df["split"] = split(df)
    df[["text", "label", "source", "group", "split"]].to_csv(DATA / "messages.csv", index=False)
    print(pd.crosstab([df["source"], df["label"]], df["split"], margins=True))
    print(df["group"].nunique(), "groups")


if __name__ == "__main__":
    main()
