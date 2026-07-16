"""
Predict a patient's likely illness using the latest trained model.

Loads the most recent run saved under outputs/illness_classifier/ (model.json +
labels.json), builds the same feature row the model was trained on (7 vitals +
384 symptom-embedding dims), and returns the top illnesses with confidence.

All data is synthetic and for educational use only. Not medical advice.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from xgboost import XGBClassifier

from src.data_preparation import TEXT_COL, VITAL_COLS, embed_symptoms

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RUNS_DIR = PROJECT_ROOT / "outputs" / "illness_classifier"
EMBEDDING_DIM = 384

# Loaded once and cached so we don't reload the model on every request.
_model = None
_labels = None


def _latest_run_dir() -> Path:
    """Return the newest run folder that has a saved model."""
    runs = [d for d in RUNS_DIR.iterdir() if d.is_dir() and (d / "model.json").exists()]
    if not runs:
        raise FileNotFoundError(
            f"No trained model found under {RUNS_DIR}. Run train.py first."
        )
    # Folder names are timestamps (YYYY-MM-DD_HHMM), so max() = most recent.
    return max(runs, key=lambda d: d.name)


def _load():
    """Load and cache the latest model and its label names."""
    global _model, _labels
    if _model is None:
        run_dir = _latest_run_dir()
        model = XGBClassifier()
        model.load_model(run_dir / "model.json")
        with open(run_dir / "labels.json") as f:
            labels = json.load(f)
        _model, _labels = model, labels
    return _model, _labels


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


def predict_illness(input_patient: dict, top_n: int = 3):
    """
    Predict the likely illness for one patient.

    Args:
        input_patient: dict with the symptom text ("Symptoms") and the 7 vitals.
        top_n: how many ranked possibilities to return.

    Returns:
        List of (illness_name, probability) tuples, highest probability first.
    """
    model, labels = _load()
    features = _feature_row(input_patient)
    probabilities = model.predict_proba(features)[0]
    ranked = sorted(zip(labels, probabilities), key=lambda pair: pair[1], reverse=True)
    return ranked[:top_n]
