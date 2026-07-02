"""
Find the historical patients most similar to a given patient.

Similarity blends two very different kinds of data:
  * Symptoms -> cosine similarity of the 384-dim symptom embedding.
  * Vitals   -> closeness of the 7 vital signs, standardized (z-scored) first so
                no single vital dominates just because its numbers are bigger.

Each part is scaled to 0..1 across the candidate patients and combined with
weights (default 50/50), so the final match_score is easy to explain: you can
see how much the symptoms vs the vitals contributed.

The scoring runs in Python over all patients, which is instant at the current
data size. See docs/concern.md for the note on moving to a single combined
pgvector column if the table ever grows very large.

All data is synthetic and for educational use only. Not medical advice.
"""

import numpy as np
import pandas as pd

from src import db
from src.data_preparation import TEXT_COL, VITAL_COLS, embed_symptoms

# Readable columns returned for each match (feeds the future dashboard).
DISPLAY_COLS = [
    "patient_id",
    "patient_name",
    "primary_illness",
    "symptoms",
    "medication_dosage_fixed_period",
    "medication_allergies",
    "food_other_allergies",
]


def _minmax(values: np.ndarray) -> np.ndarray:
    """Scale an array to 0..1. If every value is equal, return all 1s."""
    low, high = values.min(), values.max()
    if high - low < 1e-12:
        return np.ones_like(values)
    return (values - low) / (high - low)


def _fetch_candidates() -> pd.DataFrame:
    """Load every patient's display fields, vitals, and symptom embedding."""
    vital_db_cols = [c.lower() for c in VITAL_COLS]
    select_cols = DISPLAY_COLS + vital_db_cols + ["symptom_embedding"]
    query = (
        f"SELECT {', '.join(select_cols)} FROM patients "
        f"WHERE symptom_embedding IS NOT NULL;"
    )
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            rows = cur.fetchall()
            colnames = [desc[0] for desc in cur.description]
    return pd.DataFrame(rows, columns=colnames)


def find_similar_patients(
    input_patient: dict,
    k: int = 5,
    w_symptoms: float = 0.5,
    w_vitals: float = 0.5,
) -> pd.DataFrame:
    """
    Return the k historical patients most similar to input_patient.

    Args:
        input_patient: dict with the symptom text (key "Symptoms") and the 7
            vitals (keys in VITAL_COLS, e.g. "Temperature_C", "Heart_Rate_bpm").
        k: how many matches to return.
        w_symptoms, w_vitals: weights for the two parts (should sum to 1).

    Returns:
        DataFrame of the top k matches with match_score, symptom_sim, vitals_sim,
        and the readable clinical columns. Empty if there are no patients.
    """
    candidates = _fetch_candidates()
    if candidates.empty:
        return candidates

    # --- Symptoms: cosine similarity between embeddings (higher = closer) ---
    query_emb = embed_symptoms([input_patient[TEXT_COL]]).iloc[0].to_numpy()
    cand_emb = np.vstack(candidates["symptom_embedding"].to_numpy())
    query_norm = np.linalg.norm(query_emb) + 1e-12
    cand_norms = np.linalg.norm(cand_emb, axis=1) + 1e-12
    symptom_sim_raw = (cand_emb @ query_emb) / (cand_norms * query_norm)

    # --- Vitals: Euclidean distance on z-scored vitals (lower = closer) ---
    vital_db_cols = [c.lower() for c in VITAL_COLS]
    cand_vitals = candidates[vital_db_cols].to_numpy(dtype=float)
    means = cand_vitals.mean(axis=0)
    stds = cand_vitals.std(axis=0) + 1e-12
    cand_vitals_z = (cand_vitals - means) / stds
    query_vitals = np.array([float(input_patient[c]) for c in VITAL_COLS])
    query_vitals_z = (query_vitals - means) / stds
    vitals_dist = np.linalg.norm(cand_vitals_z - query_vitals_z, axis=1)

    # --- Scale each part to 0..1 so the weights mean something, then blend ---
    symptom_sim = _minmax(symptom_sim_raw)   # higher similarity -> closer to 1
    vitals_sim = _minmax(-vitals_dist)       # smaller distance -> closer to 1
    match_score = w_symptoms * symptom_sim + w_vitals * vitals_sim

    result = candidates[DISPLAY_COLS].copy()
    result["match_score"] = match_score.round(3)
    result["symptom_sim"] = symptom_sim.round(3)
    result["vitals_sim"] = vitals_sim.round(3)
    result = result.sort_values("match_score", ascending=False).head(k)

    # Put the scores up front for readability.
    ordered = [
        "patient_id",
        "patient_name",
        "match_score",
        "symptom_sim",
        "vitals_sim",
        "primary_illness",
        "symptoms",
        "medication_dosage_fixed_period",
        "medication_allergies",
        "food_other_allergies",
    ]
    return result[ordered].reset_index(drop=True)


if __name__ == "__main__":
    # Manual input for testing (stands in for the future UI).
    # Only Symptoms + the 7 vitals matter for similarity. To test another case,
    # just swap these values with a row from our data.
    input_patient = {
        "Symptoms": "Runny nose, sore throat, mild cough, fatigue",
        "Temperature_C": 37.2,
        "Heart_Rate_bpm": 82,
        "Systolic_BP_mmHg": 112,
        "Diastolic_BP_mmHg": 72,
        "SpO2_percent": 98,
        "Respiratory_Rate_bpm": 16,
        "Pain_0_10": 2,
    }

    print(f"Input symptoms: {input_patient[TEXT_COL]}\n")
    matches = find_similar_patients(input_patient, k=5)
    print(matches.to_string(index=False))
