"""
Predict a patient's likely illness using the active trained model.

Loads the ACTIVE run (see src/model_registry.py) from outputs/illness_classifier/
(model.json + labels.json), builds the same feature row the model was trained
on (7 vitals + 384 symptom-embedding dims), and returns the top illnesses with confidence.

All data is synthetic and for educational use only. Not medical advice.
"""

import json

import numpy as np
import pandas as pd
from xgboost import XGBClassifier

from src.data_preparation import TEXT_COL, VITAL_COLS, embed_symptoms
from src.model_registry import RUNS_DIR, get_active_run

EMBEDDING_DIM = 384

# Loaded models are cached by run name so we don't reload them on every request.
# (Caching by name means a newly promoted model is picked up automatically.)
_cache = {}


def _load(run_name: str):
    """Load and cache one run's model and its label names."""
    if run_name not in _cache:
        run_dir = RUNS_DIR / run_name
        model = XGBClassifier()
        model.load_model(run_dir / "model.json")
        with open(run_dir / "labels.json") as f:
            labels = json.load(f)
        _cache[run_name] = (model, labels)
    return _cache[run_name]


def _feature_row(input_patient: dict) -> pd.DataFrame:
    """Build the one-row feature frame (vitals + symptom embedding) to predict on."""
    row = {}
    for col in VITAL_COLS:
        try:
            row[col] = float(input_patient[col])
        except (KeyError, TypeError, ValueError):
            row[col] = np.nan  # XGBoost handles missing values

    symptoms = input_patient.get(TEXT_COL) or ""
    embedding = embed_symptoms([symptoms]).iloc[0]
    for i in range(EMBEDDING_DIM):
        row[f"emb_{i}"] = embedding[f"emb_{i}"]

    columns = VITAL_COLS + [f"emb_{i}" for i in range(EMBEDDING_DIM)]
    return pd.DataFrame([row], columns=columns)


def predict_illness(input_patient: dict, top_n: int = 3, run_name: str = None):
    """
    Predict the likely illness for one patient.

    Args:
        input_patient: dict with the symptom text ("Symptoms") and the 7 vitals.
        top_n: how many ranked possibilities to return.
        run_name: which trained run to use. Default (None) = the active model.

    Returns:
        List of (illness_name, probability) tuples, highest probability first.
    """
    model, labels = _load(run_name or get_active_run())
    features = _feature_row(input_patient)
    probabilities = model.predict_proba(features)[0]
    ranked = sorted(zip(labels, probabilities), key=lambda pair: pair[1], reverse=True)
    return ranked[:top_n]
