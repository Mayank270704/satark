"""Fine-tune a multilingual transformer on the same messages and compare it with the baseline.

    pip install -e ".[train,transformer]"
    python -m satark.ml.finetune
    python -m satark.ml.finetune --limit 300 --epochs 1      a quick try

The model has already read text in more than 50 languages. Fine-tuning changes all of its weights a
little, so that it learns this job. It uses a GPU when there is one. The website keeps using the
baseline: this script answers whether a bigger model is worth its cost.
"""

import argparse
import json
import time

import mlflow
import pandas as pd
import torch
from sklearn.metrics import f1_score
from torch.utils.data import DataLoader
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    get_linear_schedule_with_warmup,
)

from ..paths import DATA, MODELS, REPORTS, ROOT
from ..text import redact, tidy
from .train import LABELS, by_source, score

BASE = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
FOLDER = MODELS / "transformer"
MAX_TOKENS = 96  # longer messages are cut


def batches(tokenizer, texts: list[str], labels: list[int], size: int, shuffle: bool):
    def join(rows):
        batch = tokenizer([t for t, _ in rows], padding=True, truncation=True,
                          max_length=MAX_TOKENS, return_tensors="pt")
        return batch, torch.tensor([label for _, label in rows])

    return DataLoader(list(zip(texts, labels, strict=True)), size, shuffle, collate_fn=join)


@torch.inference_mode()
def predict(model, loader, device) -> list[str]:
    model.eval()
    found = []
    for batch, _ in loader:
        found += model(**batch.to(device)).logits.argmax(-1).tolist()
    return [LABELS[i] for i in found]


def golden_score(model, tokenizer, device) -> dict:
    """The hand-written test messages. No rules and no link checks, only this model."""
    lines = (DATA / "eval" / "golden.jsonl").read_text(encoding="utf-8").splitlines()
    cases = [c for c in map(json.loads, lines) if c["split"] == "test"]
    loader = batches(tokenizer, [redact(tidy(c["text"])) for c in cases], [0] * len(cases), 32,
                     False)
    answers = list(zip(cases, predict(model, loader, device), strict=True))
    scams = [label == "scam" for case, label in answers if case["expected"] == "scam"]
    safe = [label != "scam" for case, label in answers if case["expected"] == "safe"]
    return {"scams_caught": f"{sum(scams)}/{len(scams)}",
            "safe_kept_safe": f"{sum(safe)}/{len(safe)}"}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default=BASE)
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch", type=int, default=32)
    parser.add_argument("--rate", type=float, default=5e-5)
    parser.add_argument("--limit", type=int, help="use only this many messages, for a quick try")
    args = parser.parse_args()

    torch.manual_seed(7)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    df = pd.read_csv(DATA / "messages.csv")
    if args.limit:
        df = df.sample(args.limit, random_state=7)
    df["text"] = df["text"].map(lambda t: redact(tidy(t)))  # what it will see in real use
    train, val, test = (df[df["split"] == s] for s in ("train", "val", "test"))

    tokenizer = AutoTokenizer.from_pretrained(args.base)
    model = AutoModelForSequenceClassification.from_pretrained(
        args.base, num_labels=len(LABELS), id2label=dict(enumerate(LABELS)),
        label2id={label: i for i, label in enumerate(LABELS)}).to(device)

    def loader(part: pd.DataFrame, shuffle: bool = False):
        labels = [LABELS.index(label) for label in part["label"]]
        return batches(tokenizer, part["text"].tolist(), labels, args.batch, shuffle)

    # Rare labels count more, so the model cannot win by ignoring them.
    counts = train["label"].value_counts().reindex(LABELS).clip(lower=1).to_numpy()
    weights = torch.tensor(len(train) / (len(LABELS) * counts), dtype=torch.float32).to(device)
    loss_of = torch.nn.CrossEntropyLoss(weight=weights)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.rate, weight_decay=0.01)
    train_loader = loader(train, shuffle=True)
    steps = len(train_loader) * args.epochs
    schedule = get_linear_schedule_with_warmup(optimizer, steps // 10, steps)

    mlflow.set_tracking_uri(f"sqlite:///{ROOT / 'mlflow.db'}")
    mlflow.set_experiment("satark-classifier")
    with mlflow.start_run(run_name="transformer"):
        mlflow.log_params({"base": args.base, "epochs": args.epochs, "batch": args.batch,
                           "rate": args.rate, "train_rows": len(train)})
        best, began = -1.0, time.time()
        for epoch in range(1, args.epochs + 1):
            model.train()
            total = 0.0
            for step, (batch, labels) in enumerate(train_loader, 1):
                loss = loss_of(model(**batch.to(device)).logits, labels.to(device))
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
                schedule.step()
                optimizer.zero_grad()
                total += loss.item()
                if step % 25 == 0:
                    print(f"epoch {epoch} step {step}/{len(train_loader)} "
                          f"loss {total / step:.3f} {time.time() - began:.0f}s", flush=True)
            f1 = f1_score(val["label"], predict(model, loader(val), device), average="macro",
                          labels=LABELS)
            print(f"epoch {epoch}: validation macro F1 {f1:.4f}", flush=True)
            mlflow.log_metrics({"train_loss": total / len(train_loader), "val_macro_f1": f1},
                               step=epoch)
            if f1 > best:  # keep the best epoch, chosen on validation and never on test
                best = f1
                model.save_pretrained(FOLDER)
                tokenizer.save_pretrained(FOLDER)

        model = AutoModelForSequenceClassification.from_pretrained(FOLDER).to(device)
        predicted = predict(model, loader(test), device)
        result = {"model": args.base, "epochs": args.epochs, "rate": args.rate,
                  "train_rows": len(train), "minutes": round((time.time() - began) / 60, 1),
                  "device": device, "validation_macro_f1": round(best, 4),
                  "test": score(test["label"], predicted),
                  "test_by_source": by_source(test, predicted),
                  "golden_test_model_alone": golden_score(model, tokenizer, device)}
        mlflow.log_metric("test_macro_f1", result["test"]["macro_f1"])

    name = "transformer_quick_try.json" if args.limit else "transformer.json"
    (REPORTS / name).write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
