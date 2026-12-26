"""The trained classifier, loaded once."""

from functools import lru_cache

import joblib

from .paths import MODELS

NAME = "baseline.joblib"


@lru_cache
def _model():
    path = MODELS / NAME
    if not path.exists():
        raise FileNotFoundError("no trained model yet: run `python -m satark.ml.train`")
    return joblib.load(path)


def probabilities(text: str) -> dict[str, float]:
    model = _model()
    return {str(k): round(float(p), 4)
            for k, p in zip(model.classes_, model.predict_proba([text])[0], strict=True)}
