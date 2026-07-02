# Build Plan — Full-Stack Clinical Decision-Support App

> **How to use this doc (for Claude):** This is the agreed roadmap for turning
> the current prototype into a deployed, portfolio-quality full-stack app. When
> the user says "follow the build plan," start at the lowest **incomplete**
> phase, re-read the "Current state" section to confirm what already exists,
> propose the specific files/changes for that phase, get approval, then build.
> Build **one phase at a time** and verify before moving on. Keep everything
> beginner-friendly and explainable. Always ask before making file changes.

> **Why this project matters (context):** The user is building this to showcase
> to recruiters / for job applications. It should look polished and demonstrate
> a real end-to-end ML system: data pipeline → vector search + classifier →
> web app → AWS deployment → human-in-the-loop feedback loop. Favor a clean,
> professional result over a bare-minimum one — but do not gold-plate or add
> scope beyond this plan without asking.

---

## Current state (as of 2026-07-02)

**Data & DB**
- Postgres + pgvector running locally via `docker-compose.yml` (image
  `pgvector/pgvector:pg16`, container `nurseassist-db`).
- Schema in `db/schema.sql`: one `patients` table with the readable clinical
  columns + `symptom_embedding vector(384)` + `created_at`.
- 310 synthetic patients loaded (via `scripts/load_csv_to_db.py`).
- Connection is chosen by the `DATABASE_URL` env var (`src/db.py`), so local vs
  AWS RDS is just a config change. `.env` holds the local URL; `.env.example`
  documents it.

**Python (in `src/`)**
- `db.py` — `get_connection()`, `check_connection()`. pgvector registered.
- `data_preparation.py` — embedding model (`all-MiniLM-L6-v2`, 384-dim,
  **symptoms only**), column constants (`VITAL_COLS`, `TEXT_COL`, `LABEL_COL`,
  `ID_COL`), `embed_symptoms()`.
- `patient_store.py` — `add_patient(dict)` / `add_patients(df)` (embed + insert,
  skips existing IDs), `load_training_data()` (returns model-ready DataFrame).
- `similar_patients.py` — `find_similar_patients(input_patient, k=5,
  w_symptoms=0.5, w_vitals=0.5)`. Hybrid scoring: cosine similarity on the
  symptom embedding + Euclidean distance on z-scored vitals, each min-max
  scaled to 0..1 and blended. Returns a ranked DataFrame with `match_score`,
  `symptom_sim`, `vitals_sim`, and display columns.
- `illness_classifier.py` — `train_and_save()` reads `load_training_data()`,
  trains XGBoost with tuned params from `model_params/…json`, saves a
  timestamped run to `outputs/illness_classifier/<ts>/` (model.json,
  labels.json, metrics.json). `MIN_PER_CLASS = 10`.
- `train.py` / `retrain.py` — entry points that call `train_and_save()`.

**UI (static, in `ui/`)** — clean design, blue/white theme, disclaimer footer.
- `index.html` — landing page → button links to `form.html`.
- `form.html` — patient intake form (all clinician-entered fields) → "Diagnose"
  button links to `results.html`. **No `name` attributes on inputs yet.**
- `results.html` — New Patient recap, **Predicted Diagnosis** section
  (hardcoded), 5 **Closest Matches** cards, click a card → modal with the
  patient's full organized record incl. highlighted Medication & Dosage.
  All data is currently **hardcoded** from a real run (PT-1001 etc.).

**Key gap:** the UI is static. Nothing connects the form to the Python
functions or the DB. That is what this plan builds.

---

## Target architecture

```
Browser (HTML/CSS/JS UI)
        │  form POST / fetch
        ▼
FastAPI backend  ──► src/ functions (similarity + classifier + embedding)
        │                    │
        │                    ▼
        └──────────────►  Postgres + pgvector  (local Docker → AWS RDS)
Deployment: Docker image → AWS App Runner ; DB → AWS RDS Postgres
```

- **Backend:** FastAPI (serves the HTML pages + a small JSON API; auto Swagger
  docs at `/docs` is a nice portfolio signal). **DECIDED.**
- **DB:** the existing Postgres/pgvector, later on AWS RDS.
- **Hosting:** Docker container on **AWS App Runner** (handles heavy ML deps;
  plain Lambda is too small for sentence-transformers + torch). RDS for the DB.
  **DECIDED.**

---

## Data model — THREE separate stores (privacy-conscious)

The single `patients` table splits into three, so personal info is separated
from the data used to train the model. Build these in Phase 2 / Phase 6.

1. **Confirmed patients WITH personal info** (`patients` — the main record).
   - Full record incl. PII (name, etc.), vitals, symptoms, allergies, history,
     confirmed illness, and the medication/dosage that worked.
   - Used to **display** similar-case details to the clinician.
   - Source of truth for real patients whose outcome is confirmed.

2. **Pending / pre-confirmation intakes** (`pending_patients`).
   - New patients from the form whose illness is **not yet confirmed**.
   - Holds intake fields + `symptom_embedding` + the clinician's treatment plan
     (predicted illness, drug, dosage — filled via the Treatment Plan page) +
     a `status` + survey/confirmation fields + `created_at`.
   - **Never** used for training or as a similarity match until confirmed.

3. **De-identified training set** (no personal info).
   - Vitals + symptom embedding + confirmed illness label (and any non-PII
     clinical fields needed by the model). **No name / PII.**
   - This is the ONLY thing the model trains on → privacy-friendly + clean.
   - Built from store (1): strip PII, keep model features + label.

**Promotion flow (the feedback loop):**
```
Form intake ──► pending_patients (unconfirmed)
   └─ Treatment Plan entered ──► pending row updated with illness+drug+dosage
        └─ (future) survey to patient ──► confirmed cured?
             └─ yes ──► copy into patients (with PII) AND into the
                        de-identified training set ──► retrain model
```

Similarity search + training read from **confirmed data only** (stores 1 & 3),
never from `pending_patients`.

---

## Build phases

> Do these in order. Each lists the goal, files, key details, and how to verify.

### Phase 1 — FastAPI backend skeleton wired to the form
**Goal:** the form actually reaches Python; pages are served by the backend.
- **New:** `app.py` (or `src/app.py`) — FastAPI app.
  - Serve `ui/` pages: `/` → index, `/form` → form, `/results` (POST) → results.
  - Serve static CSS if we split it out (currently CSS is inline — fine to keep).
  - `POST /diagnose`: read form fields into an `input_patient` dict whose keys
    match `VITAL_COLS` + `TEXT_COL` (+ the extra intake fields).
- **Change:** `form.html` — add `name="..."` to every input matching the dict
  keys (e.g. `name="Symptoms"`, `name="Temperature_C"`, `name="Heart_Rate_bpm"`,
  …). Make the form actually `method="POST" action="/diagnose"`.
- **Deps:** add `fastapi`, `uvicorn`, `jinja2`, `python-multipart` to
  `requirements.txt`.
- **Templating:** convert `results.html` to a Jinja2 template so real data can
  be injected (Phase 3 fills it; Phase 1 can just echo the submitted values).
- **Verify:** run `uvicorn app:app --reload`, submit the form, confirm the
  posted values show up on the results page.

### Phase 2 — `pending_patients` table + save intake on Diagnose
**Goal:** every form submission is saved as a pending record.
- **Change:** `db/schema.sql` — add `pending_patients` table: all intake columns
  + `symptom_embedding vector(384)` + treatment-plan columns (nullable:
  `predicted_illness`, `prescribed_drug`, `dosage`) + `status TEXT DEFAULT
  'pending'` + `created_at`. (Recreate the DB or run an ALTER — document which.)
- **New:** `src/pending_store.py` — `add_pending_patient(dict) -> patient_id`
  (generate an ID, embed symptoms, insert), `get_pending_patient(id)`,
  `update_treatment_plan(id, illness, drug, dosage)`.
- **ID scheme:** decide a `Patient_ID` generator (e.g. `PEND-<uuid>` or a
  sequence). Keep it distinct from the historical `PT-####` ids.
- **Change:** `POST /diagnose` also calls `add_pending_patient()`.
- **Verify:** submit the form, confirm a new row appears in `pending_patients`
  with an embedding and `status='pending'`.

### Phase 3 — Live results (real similarity + classifier)
**Goal:** replace all hardcoded results-page data with real output.
- **Similarity:** call `find_similar_patients(input_patient, k=5)` → render the
  5 cards + the modal details from the returned rows (pull full display fields
  for those matched patient_ids from `patients`).
- **Classifier:** add `src/predict.py` — load the latest run from
  `outputs/illness_classifier/<latest>/`, build the feature row (vitals +
  symptom embedding), return top predicted illness + `predict_proba` confidence
  + top-N alternatives. Render into the Predicted Diagnosis section.
- **Change:** `results.html` template — loop over matches; fill diagnosis
  section; keep the modal but drive it from server-provided data (embed a JSON
  blob or fetch per-patient).
- **Safety:** keep the "model estimate, not a diagnosis" note + disclaimer.
- **Verify:** submit a made-up patient, confirm matches + diagnosis reflect real
  model/DB output (not the hardcoded PT-1001 set).

### Phase 4 — Treatment Plan page
**Goal:** clinician records the plan; it updates the pending record.
- **New:** `ui/treatment_plan.html` (or a Jinja template) — form with
  predicted illness (pre-filled from the model, editable), drug prescribed,
  dosage. Reached via a **"Treatment Plan"** button on the results page.
- **Change:** results page — add the "Treatment Plan" button, carrying the
  pending `patient_id`.
- **Backend:** `GET /treatment/{id}` (render page) + `POST /treatment/{id}`
  (call `update_treatment_plan(...)`, show a confirmation).
- **Verify:** enter a plan, confirm the pending row is updated with
  illness+drug+dosage.

### Phase 5 — Dockerize + deploy to AWS
**Goal:** the app runs on AWS with RDS.
- **New:** `Dockerfile` for the app (Python + deps + model files + uvicorn).
  Consider a multi-stage build; pre-download the sentence-transformer model into
  the image so cold starts don't fetch it.
- **New:** `.dockerignore` (venv, data, .git, __pycache__, outputs if large).
- **DB:** create **AWS RDS Postgres**, enable pgvector
  (`CREATE EXTENSION vector;`), run `db/schema.sql`, load data. Set the app's
  `DATABASE_URL` to the RDS endpoint (via App Runner env vars / secrets).
- **Deploy:** push image to ECR → **AWS App Runner** service from that image.
  Alternative: Elastic Beanstalk (Docker platform).
- **Verify:** public App Runner URL serves the app and talks to RDS.

### Phase 6 (future) — Feedback loop + the 3-store split
**Goal:** confirm outcomes and grow the training data cleanly.
- Split data into the **three stores** described above (patients-with-PII,
  pending, de-identified training set). Update `load_training_data()` to read
  the de-identified store.
- **Survey:** simple mechanism to ask a patient if the medication/dosage cured
  them (email/SMS/link — design later).
- **On confirmation:** fill outcome columns, copy the record into `patients`
  (with PII) and into the de-identified training set (no PII), then retrain.
- Add a retrain trigger/threshold (e.g. after N newly confirmed patients).

---

## Cross-cutting requirements

- **Safety/ethics (from `CLAUDE.md`):** every user-facing page keeps the
  "synthetic / educational, not medical advice" disclaimer. Never present output
  as a real prescription. Diagnosis is a "model estimate / support tool."
- **Privacy:** PII lives only in stores (1) and (2); the model trains on the
  de-identified store (3).
- **Config:** never hardcode DB credentials; always read `DATABASE_URL`. Keep
  `.env` out of git (already in `.gitignore`).
- **Keep it explainable:** show *why* a match ranked (symptom vs vitals
  similarity) and show diagnosis confidence.

## Decided
- **Backend:** FastAPI.
- **Hosting:** Docker container on AWS App Runner + AWS RDS Postgres.

## Open questions to confirm at build time
1. Exact **`Patient_ID` generation** scheme for pending patients.
2. Which fields count as **PII to strip** for the de-identified training set
   (at minimum `Patient_Name`; likely keep `Patient_ID` only as an internal key).
3. Whether to **split CSS** into a shared file once there are 4+ pages.
4. RDS instance size / cost ceiling before deploying.
