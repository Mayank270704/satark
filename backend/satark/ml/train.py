"""Train the baseline classifier and score it.

    python -m satark.ml.train

TF-IDF turns a message into weighted word and letter patterns. Logistic regression learns which
patterns point to each label. It is small, fast, and the score any bigger model has to beat.
"""

import json

import joblib
import mlflow
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.pipeline import make_pipeline, make_union

from ..paths import DATA, MODELS, REPORTS, ROOT
from ..text import for_model

LABELS = ["safe", "promo", "scam"]
STRENGTHS = [1.0, 3.0, 10.0, 30.0]


def build(strength: float):
    return make_pipeline(
        make_union(
            TfidfVectorizer(preprocessor=for_model, token_pattern=r"(?u)\b\w+\b",
                            ngram_range=(1, 2), min_df=2, sublinear_tf=True),
            TfidfVectorizer(preprocessor=for_model, analyzer="char_wb", ngram_range=(2, 5),
                            min_df=3, sublinear_tf=True, max_features=80_000),
        ),
        LogisticRegression(alpha=1 / strength, class_weight="balanced", max_iter=2000),
    )


def score(truth, predicted) -> dict:
    report = classification_report(truth, predicted, labels=LABELS, output_dict=True,
                                   zero_division=0)
    return {
        "macro_f1": round(f1_score(truth, predicted, average="macro", labels=LABELS), 4),
        "per_label": {k: {m: round(report[k][m], 3) for m in ("precision", "recall", "f1-score")}
                      | {"messages": int(report[k]["support"])} for k in LABELS},
        "confusion_rows_true_columns_predicted": {
            "labels": LABELS,
            "counts": confusion_matrix(truth, predicted, labels=LABELS).tolist()},
    }


def by_source(test: pd.DataFrame, predicted) -> dict:
    """Share of correct answers per data source, so weak spots are not hidden by the average."""
    right = pd.Series(predicted, index=test.index) == test["label"]
    table = right.groupby(test["source"]).agg(["mean", "size"])
    return {k: {"correct": round(float(r["mean"]), 3), "messages": int(r["size"])}
            for k, r in table.iterrows()}


def main() -> None:
    df = pd.read_csv(DATA / "messages.csv")
    train, val, test = (df[df["split"] == s] for s in ("train", "val", "test"))
    mlflow.set_tracking_uri(f"sqlite:///{ROOT / 'mlflow.db'}")
    mlflow.set_experiment("satark-classifier")

    tried = {}
    for strength in STRENGTHS:
        model = build(strength).fit(train["text"], train["label"])
        tried[strength] = f1_score(val["label"], model.predict(val["text"]), average="macro")
        print(f"C={strength}: validation macro F1 {tried[strength]:.4f}")
    best = max(tried, key=tried.get)

    model = build(best).fit(train["text"], train["label"])
    predicted = model.predict(test["text"])
    result = {"model": "tfidf-logreg", "C": best, "validation_macro_f1": round(tried[best], 4),
              "test": score(test["label"], predicted), "test_by_source": by_source(test, predicted)}

    MODELS.mkdir(exist_ok=True)
    REPORTS.mkdir(exist_ok=True)
    joblib.dump(model, MODELS / "baseline.joblib", compress=3)
    (REPORTS / "baseline.json").write_text(json.dumps(result, indent=2) + "\n")
    with mlflow.start_run(run_name="tfidf-logreg"):
        mlflow.log_params({"C": best, "train_rows": len(train), "features": "word 1-2, char 2-5"})
        mlflow.log_metrics({"val_macro_f1": tried[best],
                            "test_macro_f1": result["test"]["macro_f1"]})
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
