"""
Automatic retraining: retrain the model every RETRAIN_THRESHOLD new patients.

How the trigger works:
  * retrain_state.json remembers how many patients were in the database the
    last time the model was trained.
  * After new patients are added, check_and_retrain() compares that number with
    the current count. Once 40+ new patients have arrived, it retrains the model
    and runs model selection (model_registry.select_model).

This file also runs the public RETRAINING DEMO shown on the /retrain page.
It has two scenarios (see SCENARIOS): one where the new data improves the
model (promoted), and one where it makes accuracy dip (rejected + a simulated
IT alert). Either way, 30 seconds after finishing, the model is reset in the
background so the next visitor can replay it.

All data is synthetic and for educational use only. Not medical advice.
"""

import json
import shutil
import threading
import time

import pandas as pd

from src import db, model_registry
from src.illness_classifier import train_and_save
from src.patient_store import add_patients
from src.predict import predict_illness

# 40 was chosen by experiment: with 40 new patients both test and CV accuracy
# rose by more than 1 point, while smaller batches (10-20) gave changes too
# small to tell apart from noise on a test set this size.
RETRAIN_THRESHOLD = 40

# After the demo finishes, wait this long, then reset it automatically.
AUTO_RESET_SECONDS = 30

STATE_FILE = model_registry.RUNS_DIR / "retrain_state.json"
DEMO_DIR = model_registry.PROJECT_ROOT / "data" / "demo"
DEMO_ID_PREFIX = "DEMO-"  # every demo patient's ID starts with this

# The two demo scenarios, each with its own fixed batch of 40 synthetic patients.
#   improve: 40 patients with Migraine, an illness the model has never seen.
#            Test accuracy goes up, so the new model is promoted.
#   drop:    40 patients with existing illnesses, but 3 of them carry a
#            labelling error (e.g. cold symptoms recorded as "Influenza").
#            Test accuracy dips slightly, so the new model is rejected and
#            the IT team is alerted.
SCENARIOS = {
    "improve": DEMO_DIR / "retrain_batch.csv",
    "drop": DEMO_DIR / "retrain_batch_bad.csv",
}

# A Migraine patient that is NOT in the demo batch. We ask the old and the new
# model about this same patient to show that the new model is really in use.
DEMO_TEST_PATIENT = {
    "Patient_Name": "Ava Lindqvist",
    "Symptoms": "Throbbing one-sided headache, nausea, sensitivity to light, visual aura",
    "Temperature_C": 36.8,
    "Heart_Rate_bpm": 78,
    "Systolic_BP_mmHg": 126,
    "Diastolic_BP_mmHg": 80,
    "SpO2_percent": 98,
    "Respiratory_Rate_bpm": 15,
    "Pain_0_10": 8,
}

# Steps shown in the animated tracker on the /retrain page. The 5th step's
# wording depends on whether the new model was promoted or rejected.
STEP_PROMOTED = "New model live"
STEP_REJECTED = "New model rejected · alert sent to IT team"


def demo_steps(scenario: str, result: dict = None) -> list:
    """The tracker steps for one scenario (uses the real outcome once known)."""
    promoted = result["promoted"] if result else scenario == "improve"
    return [
        "Waking up server",
        f"Adding {RETRAIN_THRESHOLD} new patients",
        "Retrain threshold reached",
        "Training new model",
        "Evaluating and selecting model",
        STEP_PROMOTED if promoted else STEP_REJECTED,
        "Model resetting back to original (demo purpose)",
    ]


# ---------------------------------------------------------------------------
# The automatic trigger
# ---------------------------------------------------------------------------

def count_patients() -> int:
    """Number of patients currently in the database."""
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM patients;")
            return cur.fetchone()[0]


def _read_state() -> dict:
    """Load retrain_state.json, creating it on first use."""
    if STATE_FILE.exists():
        with open(STATE_FILE) as f:
            return json.load(f)
    # First run: treat whatever is in the DB now as already trained on.
    state = {"patients_at_last_train": count_patients(), "baseline_run": None, "demo_runs": []}
    _write_state(state)
    return state


def _write_state(state: dict) -> None:
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def new_patients_since_last_train() -> int:
    """How many patients were added since the model was last trained."""
    return count_patients() - _read_state()["patients_at_last_train"]


def check_and_retrain() -> dict:
    """
    Retrain if at least RETRAIN_THRESHOLD new patients arrived since last training.

    Returns:
        None if not enough new patients yet. Otherwise a dict with the
        previous run, the new run, and the model-selection decision.
    """
    if new_patients_since_last_train() < RETRAIN_THRESHOLD:
        return None

    previous_run = model_registry.get_active_run()
    new_run = train_and_save()
    decision = model_registry.select_model(new_run, previous_run)

    state = _read_state()
    state["patients_at_last_train"] = count_patients()
    _write_state(state)

    return {"previous_run": previous_run, "new_run": new_run, **decision}


def add_new_patients(df: pd.DataFrame) -> dict:
    """Add patients to the database, then retrain automatically if the threshold is hit."""
    add_patients(df)
    return check_and_retrain()


# ---------------------------------------------------------------------------
# The public retraining demo (/retrain page)
# ---------------------------------------------------------------------------

# Live progress, read by the page every second. Only one demo runs at a time.
# state: "idle" -> "running" (steps 0-5) -> "resetting" (step 6, countdown)
#        -> "finished" (model reset in the background, results kept for display)
_status_lock = threading.Lock()
_status = {
    "state": "idle", "scenario": "improve", "step": 0, "counter": 0,
    "result": None, "error": None, "reset_in": 0,
}


def _set_status(**changes) -> None:
    with _status_lock:
        _status.update(changes)


def get_status() -> dict:
    """Current demo progress, plus the live counter and threshold."""
    with _status_lock:
        status = dict(_status)
    if status["state"] in ("idle", "finished"):
        status["counter"] = max(0, new_patients_since_last_train())
    status["threshold"] = RETRAIN_THRESHOLD
    status["steps"] = demo_steps(status["scenario"], status["result"])
    status["demo_applied"] = demo_already_applied()
    return status


def demo_already_applied() -> bool:
    """True if demo patients are still in the database."""
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM patients WHERE patient_id LIKE %s;", (DEMO_ID_PREFIX + "%",))
            return cur.fetchone()[0] > 0


def _prediction(run_name: str) -> dict:
    """Top prediction for the demo test patient from one specific run."""
    name, prob = predict_illness(DEMO_TEST_PATIENT, top_n=1, run_name=run_name)[0]
    return {"illness": name, "confidence": round(float(prob) * 100)}


def _it_alert(before: dict, after: dict, batch_size: int) -> dict:
    """
    A short report for the IT team when a retrained model is rejected.

    SIMULATED: nothing is sent and no file is attached. The page shows this to
    illustrate what a real monitoring alert would contain.
    """
    today = time.strftime("%Y-%m-%d")
    return {
        "to": "IT / ML Operations team",
        "subject": f"Retraining alert: model v{after['version']} rejected (accuracy dropped)",
        "summary": [
            f"Trigger: {batch_size} new patient records reached the retrain threshold.",
            f"Candidate model v{after['version']}: test accuracy {after['test_accuracy']}% "
            f"(current v{before['version']}: {before['test_accuracy']}%).",
            f"CV accuracy: {after['cv_accuracy']}% vs {before['cv_accuracy']}%.",
            "Suggested next step: review the new batch for data-entry or labelling errors before retraining.",
        ],
        "attachment": f"new_patient_batch_{today}.csv",
        "attachment_rows": batch_size,
    }


def _run_demo(scenario: str) -> None:
    """The demo itself (runs in a background thread)."""
    try:
        # Step 0: wake up the server. On a free host the database may be paused
        # and the ML models not yet in memory; touching them here wakes them up.
        started = time.time()
        count_patients()                      # wakes the database
        before_run = model_registry.get_active_run()
        before_pred = _prediction(before_run)  # loads the embedding + XGBoost models
        time.sleep(max(0.0, 1.5 - (time.time() - started)))  # keep the step visible

        state = _read_state()
        if state.get("baseline_run") is None:
            state["baseline_run"] = before_run  # what the reset goes back to
            _write_state(state)

        # Step 1: add the patients one at a time so the counter visibly climbs.
        _set_status(step=1)
        batch = pd.read_csv(SCENARIOS[scenario])
        for i in range(len(batch)):
            add_patients(batch.iloc[[i]])
            _set_status(counter=new_patients_since_last_train())
            time.sleep(0.1)

        # Step 2: the trigger fires. Steps 3-4 happen inside check_and_retrain(),
        # so the tracker moves to "Training" right before calling it.
        _set_status(step=2)
        time.sleep(1.0)
        _set_status(step=3)
        outcome = check_and_retrain()
        if outcome is None:
            raise RuntimeError("Threshold not reached, so no retraining happened.")

        _set_status(step=4)
        time.sleep(1.0)  # selection is instant; pause so the step is visible

        state = _read_state()
        state["demo_runs"].append(outcome["new_run"])
        _write_state(state)

        before = model_registry.model_card(outcome["previous_run"])
        after = model_registry.model_card(outcome["new_run"])
        result = {
            "scenario": scenario,
            "promoted": outcome["promoted"],
            "reason": outcome["reason"],
            "before": before,
            "after": after,
            "new_labels": sorted(set(after["labels"]) - set(before["labels"])),
            "test_patient": DEMO_TEST_PATIENT,
            "before_pred": before_pred,
            "after_pred": _prediction(outcome["new_run"]),
            "alert": None if outcome["promoted"] else _it_alert(before, after, len(batch)),
        }
        _set_status(step=5, result=result)
        time.sleep(1.5)

        # Step 6: count down, then put the model back for the next visitor.
        # The results stay on screen ("finished"); only the model is reset.
        _set_status(state="resetting", step=6)
        for seconds_left in range(AUTO_RESET_SECONDS, 0, -1):
            _set_status(reset_in=seconds_left)
            time.sleep(1)
        _reset_everything()
        _set_status(state="finished", step=7, reset_in=0)
    except Exception as exc:  # show the error on the page instead of hanging
        _set_status(state="error", error=str(exc))


def start_demo(scenario: str = "improve") -> str:
    """Start a demo scenario in the background. Returns an error message, or '' if started."""
    if scenario not in SCENARIOS:
        return f"Unknown demo scenario: {scenario}"
    with _status_lock:
        if _status["state"] in ("running", "resetting"):
            return "The demo is already running."
    if demo_already_applied():
        return "The demo patients were already added. Click Reset demo to replay it."
    _set_status(state="running", scenario=scenario, step=0, counter=0, result=None, error=None, reset_in=0)
    threading.Thread(target=_run_demo, args=(scenario,), daemon=True).start()
    return ""


def reset_demo() -> str:
    """Manual reset (only needed if the server restarted mid-demo)."""
    with _status_lock:
        if _status["state"] in ("running", "resetting"):
            return "Please wait, the demo resets itself when it finishes."
    _reset_everything()
    _set_status(state="idle", step=0, counter=0, result=None, error=None, reset_in=0)
    return ""


def _reset_everything() -> None:
    """Remove the demo patients and demo-trained runs, and restore the original model."""
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM patients WHERE patient_id LIKE %s;", (DEMO_ID_PREFIX + "%",))

    state = _read_state()
    if state.get("baseline_run"):
        model_registry.set_active_run(state["baseline_run"])
    for run in state.get("demo_runs", []):
        run_dir = model_registry.RUNS_DIR / run
        if run and run_dir.is_dir():
            shutil.rmtree(run_dir)
    state["demo_runs"] = []
    state["patients_at_last_train"] = count_patients()
    _write_state(state)
