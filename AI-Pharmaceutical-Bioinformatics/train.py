from src import model_registry
from src.illness_classifier import train_and_save

# Training now reads all patients straight from the Postgres database.
# New patients are added separately (by the input interface, or by
# scripts/load_csv_to_db.py) -- this script just (re)trains on what's in the DB.
# Retraining also happens automatically every 40 new patients
# (see src/retrain_pipeline.py).


def main():
    """Train the model on the current patients in the database, then run model selection."""
    current_run = model_registry.get_active_run()

    print("\nSTEP 1/2: Training the model...", flush=True)
    new_run = train_and_save()

    print("\nSTEP 2/2: Model selection...", flush=True)
    decision = model_registry.select_model(new_run, current_run)
    print(decision["reason"])

    print("\nDone.", flush=True)


if __name__ == "__main__":
    main()
