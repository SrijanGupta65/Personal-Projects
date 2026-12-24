"""
Keep track of the trained model runs and which one is ACTIVE.

Every training run saves its own folder under outputs/illness_classifier/.
Instead of always using the newest run, the app uses the run named in
active_model.json. A new run only becomes active if it passes model selection
(select_model below), so a worse model never silently replaces a better one.

All data is synthetic and for educational use only. Not medical advice.
"""

import json
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RUNS_DIR = PROJECT_ROOT / "outputs" / "illness_classifier"
ACTIVE_FILE = RUNS_DIR / "active_model.json"

# Model selection rule: a new model only replaces the current one if it has a
# HIGHER test accuracy. A tie or a drop keeps the current model.


def list_runs() -> list:
    """Return all run folder names that have a saved model, oldest first."""
    runs = [d.name for d in RUNS_DIR.iterdir() if d.is_dir() and (d / "model.json").exists()]
    # Folder names start with the date/time, so sorting = training order.
    return sorted(runs)


def load_metrics(run_name: str) -> dict:
    """Read a run's metrics.json."""
    with open(RUNS_DIR / run_name / "metrics.json") as f:
        return json.load(f)


def load_labels(run_name: str) -> list:
    """Read the illness names a run can predict."""
    with open(RUNS_DIR / run_name / "labels.json") as f:
        return json.load(f)


def get_active_run() -> str:
    """Return the active run's name (falls back to the newest run)."""
    runs = list_runs()
    if not runs:
        raise FileNotFoundError(f"No trained model found under {RUNS_DIR}. Run train.py first.")
    if ACTIVE_FILE.exists():
        with open(ACTIVE_FILE) as f:
            name = json.load(f).get("active_run")
        if name in runs:
            return name
    return runs[-1]


def set_active_run(run_name: str) -> None:
    """Make run_name the model the app uses for predictions."""
    with open(ACTIVE_FILE, "w") as f:
        json.dump({"active_run": run_name}, f, indent=2)


def select_model(new_run: str, current_run: str) -> dict:
    """
    Decide whether the newly trained run should replace the current one.

    Returns:
        dict with "promoted" (bool) and a plain-English "reason".
    """
    new_acc = load_metrics(new_run)["test_accuracy"]
    old_acc = load_metrics(current_run)["test_accuracy"]

    if new_acc > old_acc:
        set_active_run(new_run)
        reason = f"New model test accuracy {new_acc:.1%} is higher than the current {old_acc:.1%}, so it was promoted."
        return {"promoted": True, "reason": reason}

    # Pin the current model explicitly, so the rejected (newest) run can never
    # become active through the "newest run" fallback in get_active_run().
    set_active_run(current_run)
    reason = (
        f"New model test accuracy {new_acc:.1%} is not higher than the current "
        f"{old_acc:.1%}, so the current model was kept."
    )
    return {"promoted": False, "reason": reason}


def model_card(run_name: str) -> dict:
    """Summary of one run for display (no patient counts, by design)."""
    metrics = load_metrics(run_name)
    trained = datetime.strptime(metrics["trained_at"], "%Y-%m-%d %H:%M:%S")
    return {
        "run": run_name,
        "version": list_runs().index(run_name) + 1,
        "trained_at": trained.strftime("%b %d, %Y · %H:%M"),
        "test_accuracy": round(metrics["test_accuracy"] * 100, 1),
        "cv_accuracy": round(metrics["cv_accuracy"] * 100, 1),
        "labels": load_labels(run_name),
        "active": run_name == get_active_run(),
    }


def badge_text() -> str:
    """Short label for the badge shown on every page, e.g. 'Model v5 · Dec 09, 2026'."""
    try:
        card = model_card(get_active_run())
    except FileNotFoundError:
        return "No model trained"
    return f"Model v{card['version']} · trained {card['trained_at'].split(' · ')[0]}"
