"""
Data access for the `pending_patients` table.

Pending patients are new intakes from the app whose illness is not yet
confirmed. They are stored separately from `patients` so they never leak into
model training or similarity matches. The treatment plan (predicted illness,
drug, dosage) is added later by the professional.

Input dicts use the CSV-style column names (e.g. "Temperature_C"), which is what
the intake form sends. The matching database column is the lowercase form.

All data is synthetic and for educational use only. Not medical advice.
"""

import uuid

from src import db
from src.data_preparation import TEXT_COL, embed_symptoms

# Intake fields: (form/CSV key, db column, kind). kind drives value cleaning.
INTAKE_FIELDS = [
    ("Patient_Name", "patient_name", "text"),
    ("Age", "age", "int"),
    ("Sex", "sex", "text"),
    ("Weight_kg", "weight_kg", "num"),
    ("Symptoms", "symptoms", "text"),
    ("Medical_History", "medical_history", "text"),
    ("Consciousness_Orientation", "consciousness_orientation", "text"),
    ("Temperature_C", "temperature_c", "num"),
    ("Heart_Rate_bpm", "heart_rate_bpm", "int"),
    ("Systolic_BP_mmHg", "systolic_bp_mmhg", "int"),
    ("Diastolic_BP_mmHg", "diastolic_bp_mmhg", "int"),
    ("SpO2_percent", "spo2_percent", "num"),
    ("Respiratory_Rate_bpm", "respiratory_rate_bpm", "int"),
    ("eGFR_mL_min", "egfr_ml_min", "num"),
    ("Blood_Glucose_mmol_L", "blood_glucose_mmol_l", "num"),
    ("Pain_0_10", "pain_0_10", "int"),
    ("Medication_Allergies", "medication_allergies", "text"),
    ("Food_Other_Allergies", "food_other_allergies", "text"),
]


def _clean(raw, kind):
    """Turn a raw form value into a typed value (or None if blank)."""
    if raw is None:
        return None
    text = str(raw).strip()
    if text == "":
        return None
    if kind == "int":
        return int(float(text))
    if kind == "num":
        return float(text)
    return text


def _new_id() -> str:
    """Generate a unique pending-patient id, e.g. 'PEND-3F9A2C71'."""
    return "PEND-" + uuid.uuid4().hex[:8].upper()


def add_pending_patient(patient: dict) -> str:
    """
    Embed the symptoms and insert a new unconfirmed intake.

    Args:
        patient: form data keyed by CSV column names (see INTAKE_FIELDS).

    Returns:
        The generated patient_id.
    """
    patient_id = _new_id()

    symptoms = patient.get(TEXT_COL) or ""
    embedding = embed_symptoms([symptoms]).iloc[0].to_numpy()

    db_cols = ["patient_id"] + [col for _, col, _ in INTAKE_FIELDS] + ["symptom_embedding"]
    values = (
        [patient_id]
        + [_clean(patient.get(key), kind) for key, _, kind in INTAKE_FIELDS]
        + [embedding]
    )
    placeholders = ", ".join(["%s"] * len(db_cols))
    sql = f"INSERT INTO pending_patients ({', '.join(db_cols)}) VALUES ({placeholders});"

    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, values)
    return patient_id


def get_pending_patient(patient_id: str):
    """Return one pending patient as a dict, or None if not found."""
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM pending_patients WHERE patient_id = %s;", (patient_id,)
            )
            row = cur.fetchone()
            if row is None:
                return None
            colnames = [desc[0] for desc in cur.description]
    return dict(zip(colnames, row))


def update_treatment_plan(patient_id: str, predicted_illness: str,
                          prescribed_drug: str, dosage: str) -> None:
    """Save the professional's treatment plan onto a pending patient (Phase 4)."""
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE pending_patients
                SET predicted_illness = %s,
                    prescribed_drug = %s,
                    dosage = %s,
                    status = 'planned'
                WHERE patient_id = %s;
                """,
                (predicted_illness, prescribed_drug, dosage, patient_id),
            )
