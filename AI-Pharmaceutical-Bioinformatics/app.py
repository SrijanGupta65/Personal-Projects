"""
FastAPI backend for the clinical decision-support app.

Phase 1 of docs/BUILD_PLAN.md: serve the existing UI pages and receive the
intake form. The results page currently echoes the submitted patient values;
the real similarity search + classifier get wired in Phase 3.

Run it locally (with the project venv):

    ./venv/bin/uvicorn app:app --reload

Then open http://localhost:8000

All data is synthetic and for educational use only. Not medical advice.
"""

import json
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from src import model_registry, retrain_pipeline
from src.data_preparation import TEXT_COL, VITAL_COLS
from src.patient_store import get_patients_by_ids
from src.pending_store import (
    add_pending_patient,
    get_pending_patient,
    update_treatment_plan,
)
from src.predict import predict_illness
from src.similar_patients import find_similar_patients

# The HTML pages live in ui/ and double as Jinja2 templates.
UI_DIR = Path(__file__).resolve().parent / "ui"
templates = Jinja2Templates(directory=str(UI_DIR))

# Every page shows a small "Model vN" badge (ui/_model_badge.html) so viewers
# can see which trained model is currently making predictions.
templates.env.globals["model_badge"] = model_registry.badge_text

app = FastAPI(title="AI Pharmaceutical Bioinformatics")


@app.get("/", response_class=HTMLResponse)
def landing(request: Request):
    """Landing page."""
    return templates.TemplateResponse(request, "index.html")


@app.get("/form", response_class=HTMLResponse)
def patient_form(request: Request):
    """Patient intake form."""
    return templates.TemplateResponse(request, "form.html")


def _txt(value, blank="—"):
    """Text for display, or a blank placeholder if empty/None."""
    if value is None or str(value).strip() == "":
        return blank
    return str(value)


def _numstr(value, blank="—"):
    """Format a number for display: drop a trailing '.0', or blank if None."""
    if value is None or str(value).strip() == "":
        return blank
    number = float(value)
    return str(int(number)) if number == int(number) else str(number)


def _build_match(rank, sim_row, detail):
    """Combine a similarity row + the patient's full record into one dict."""
    symptom_sim = float(sim_row["symptom_sim"])
    vitals_sim = float(sim_row["vitals_sim"])
    match_score = float(sim_row["match_score"])
    return {
        "rank": rank,
        "patient_id": sim_row["patient_id"],
        "name": _txt(detail.get("patient_name"), "Unknown"),
        "illness": _txt(detail.get("primary_illness")),
        "symptom_sim": f"{symptom_sim:.2f}",
        "vitals_sim": f"{vitals_sim:.2f}",
        "symptom_pct": round(symptom_sim * 100),
        "vitals_pct": round(vitals_sim * 100),
        "match_pct": round(match_score * 100),
        "age": _numstr(detail.get("age")),
        "sex": _txt(detail.get("sex")),
        "weight": _numstr(detail.get("weight_kg")),
        "symptoms": _txt(detail.get("symptoms")),
        "history": _txt(detail.get("medical_history")),
        "consciousness": _txt(detail.get("consciousness_orientation")),
        "temp": _numstr(detail.get("temperature_c")),
        "hr": _numstr(detail.get("heart_rate_bpm")),
        "rr": _numstr(detail.get("respiratory_rate_bpm")),
        "sys": _numstr(detail.get("systolic_bp_mmhg")),
        "dia": _numstr(detail.get("diastolic_bp_mmhg")),
        "spo2": _numstr(detail.get("spo2_percent")),
        "egfr": _numstr(detail.get("egfr_ml_min")),
        "glucose": _numstr(detail.get("blood_glucose_mmol_l")),
        "pain": _numstr(detail.get("pain_0_10")),
        "medAllergies": _txt(detail.get("medication_allergies"), "None recorded"),
        "foodAllergies": _txt(detail.get("food_other_allergies"), "None recorded"),
        "dosage": _txt(detail.get("medication_dosage_fixed_period")),
        "reasoning": _txt(detail.get("medication_reasoning")),
        "impact": _txt(detail.get("treatment_impact_notes")),
    }


def _model_input(fields: dict) -> dict:
    """Extract the fields the model/similarity need, with vitals as floats."""
    patient = {TEXT_COL: fields.get(TEXT_COL) or ""}
    for col in VITAL_COLS:
        raw = fields.get(col, "")
        try:
            patient[col] = float(raw)
        except (TypeError, ValueError):
            patient[col] = 0.0
    return patient


@app.post("/diagnose", response_class=HTMLResponse)
async def diagnose(request: Request):
    """
    Receive the intake form, save it, and render real results.

    Steps: save the intake as a pending patient, run the illness classifier for
    a predicted diagnosis, and run the similarity search for the 5 closest past
    cases (with their full records for the detail popups).
    """
    form = await request.form()
    fields = {key: value for key, value in form.items()}

    # Save the new (unconfirmed) intake and get its generated id.
    patient_id = add_pending_patient(fields)

    model_input = _model_input(fields)

    # Predicted diagnosis (top illness + alternatives) from the classifier.
    ranked = predict_illness(model_input, top_n=3)
    diagnosis = {
        "top": {"name": ranked[0][0], "confidence": round(ranked[0][1] * 100)},
        "alts": [{"name": name, "pct": round(prob * 100)} for name, prob in ranked[1:]],
    }

    # 5 closest past cases + their full records for the detail popups.
    sim_df = find_similar_patients(model_input, k=5)
    details = get_patients_by_ids(sim_df["patient_id"].tolist())
    matches = [
        _build_match(rank, sim_row, details.get(sim_row["patient_id"], {}))
        for rank, (_, sim_row) in enumerate(sim_df.iterrows(), start=1)
    ]
    patients_json = json.dumps({m["patient_id"]: m for m in matches})

    recap = {
        "symptoms": fields.get("Symptoms", ""),
        "temp": fields.get("Temperature_C", ""),
        "hr": fields.get("Heart_Rate_bpm", ""),
        "sys": fields.get("Systolic_BP_mmHg", ""),
        "dia": fields.get("Diastolic_BP_mmHg", ""),
        "spo2": fields.get("SpO2_percent", ""),
        "resp": fields.get("Respiratory_Rate_bpm", ""),
        "pain": fields.get("Pain_0_10", ""),
    }
    return templates.TemplateResponse(
        request,
        "results.html",
        {
            "patient": recap,
            "patient_id": patient_id,
            "diagnosis": diagnosis,
            "matches": matches,
            "patients_json": patients_json,
        },
    )


@app.get("/treatment/{patient_id}", response_class=HTMLResponse)
def treatment_form(request: Request, patient_id: str, illness: str = ""):
    """
    Treatment Plan page for a pending patient (Phase 4).

    The predicted illness is passed along from the results page (option A) and
    pre-filled here, but stays editable. The drug and dosage are entered by the
    professional.
    """
    pending = get_pending_patient(patient_id)
    return templates.TemplateResponse(
        request,
        "treatment_plan.html",
        {
            "patient_id": patient_id,
            "pending": pending,
            "illness": illness,
            "saved": False,
        },
    )


@app.post("/treatment/{patient_id}", response_class=HTMLResponse)
async def save_treatment(request: Request, patient_id: str):
    """Save the professional's treatment plan onto the pending patient."""
    form = await request.form()
    illness = str(form.get("predicted_illness") or "").strip()
    drug = str(form.get("prescribed_drug") or "").strip()
    dosage = str(form.get("dosage") or "").strip()

    update_treatment_plan(patient_id, illness, drug, dosage)

    pending = get_pending_patient(patient_id)
    return templates.TemplateResponse(
        request,
        "treatment_plan.html",
        {
            "patient_id": patient_id,
            "pending": pending,
            "illness": illness,
            "saved": True,
        },
    )


# ---------------------------------------------------------------------------
# Retraining demo: add 40 new patients -> automatic retrain -> model selection
# ---------------------------------------------------------------------------

@app.get("/retrain", response_class=HTMLResponse)
def retrain_page(request: Request):
    """Retraining demo page. The cards are filled in live from /retrain/status."""
    return templates.TemplateResponse(
        request,
        "retrain.html",
        {
            "threshold": retrain_pipeline.RETRAIN_THRESHOLD,
            "test_patient": retrain_pipeline.DEMO_TEST_PATIENT,
        },
    )


@app.get("/retrain/status")
def retrain_status():
    """Live demo progress + current model info (polled by the page every second)."""
    active = model_registry.model_card(model_registry.get_active_run())
    return {**retrain_pipeline.get_status(), "active": active}


@app.post("/retrain/start")
def retrain_start(scenario: str = "improve"):
    """Send a demo batch ("improve" or "drop"), which triggers retraining in the background."""
    error = retrain_pipeline.start_demo(scenario)
    return JSONResponse({"ok": not error, "error": error}, status_code=409 if error else 200)


@app.post("/retrain/reset")
def retrain_reset():
    """Undo the demo so it can be replayed."""
    error = retrain_pipeline.reset_demo()
    return JSONResponse({"ok": not error, "error": error}, status_code=409 if error else 200)
