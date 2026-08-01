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

## Current state (as of 2026-07-31)

> **Phases 1–4 are DONE and verified end to end. Phase 5a (Dockerize) is DONE.
> Phase 5b (AWS deployment) is the next thing to build — it is the first step
> that costs money, so get explicit approval before creating resources.**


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

**UI (Jinja2 templates in `ui/`)** — clean design, blue/white theme, disclaimer
footer. Served by `app.py`; all pages are live (Phases 1–4 are done).
- `index.html` — landing page → button links to `/form`.
- `form.html` — patient intake form, `method="POST" action="/diagnose"`, every
  input has a `name` matching the CSV column. Also has a **"Try a sample
  patient"** row of 4 buttons (added 2026-07-31) that fill all 18 fields from
  synthetic demo patients for showcasing. They are `type="button"` and only
  fill the form — the user still clicks Diagnose. The 4 cases predict
  Pneumonia / Common cold / UTI / COPD exacerbation at 94–99% confidence.
  **Their symptom text deliberately uses the dataset's controlled vocabulary**
  ("productive cough", "chest discomfort", "wheezing"); free-prose wording made
  two of them mispredict.
- `results.html` — New Patient recap, live **Predicted Diagnosis** from
  `src/predict.py`, 5 live **Closest Matches** cards, modal with the patient's
  full record. → "Create Treatment Plan" button.
- `treatment_plan.html` — records illness/drug/dosage onto the pending patient.

**App layer**
- `app.py` — FastAPI. Routes: `GET /`, `GET /form`, `POST /diagnose`,
  `GET /treatment/{id}`, `POST /treatment/{id}`.
- `src/predict.py` — loads the newest run from `outputs/illness_classifier/`,
  caches the model, returns top illness + confidence + alternatives.
- `src/pending_store.py` — `add_pending_patient()` / `get_pending_patient()` /
  `update_treatment_plan()` against the `pending_patients` table.

**Known gaps / decisions still open**
- **No duplicate handling on intake.** Every Diagnose click inserts a new row
  with a fresh random `PEND-<8 hex>` id. Nothing checks whether that patient
  already exists, unlike `patient_store.add_patients()` which dedups via
  `ON CONFLICT (patient_id) DO NOTHING`. Submitting the same demo patient 5
  times gives 5 rows.
- **`requirements.txt` is unpinned.** `requirements-runtime.txt` is pinned, but
  a fresh `pip install -r requirements.txt` on another machine could pull
  pgvector 0.5.0 and break similarity search (see Phase 5a).
- **CSS is still inline in all 4 pages** — open question #3 below is now
  overdue.
- **Only 2 tables, not 3.** `load_training_data()` reads `patients`, which
  holds `Patient_Name`, so the model still trains on PII. Phase 6 splits this.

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

#### 5a — Dockerize (DONE, 2026-07-31)
- **`Dockerfile`** — `python:3.12-slim`, installs CPU-only torch first (the
  default install pulls the ~2.5GB CUDA build, useless with no GPU), then
  `requirements-runtime.txt`. Pre-downloads `all-MiniLM-L6-v2` at build time so
  the first request on a fresh server doesn't stall on a download. Copies
  `app.py`, `src/`, `ui/`, `outputs/`. Runs uvicorn on `0.0.0.0:8000`.
- **`.dockerignore`** — excludes `venv/`, `.env`, `.git/`, `data/`,
  `notebooks/`, docs, and the local-only tooling (`docker-compose.yml`, `db/`,
  `scripts/`, `retrain.py`, `train.py`).
- **`requirements-runtime.txt`** — serving-only deps, no jupyter/matplotlib/
  seaborn. **Versions are pinned to the local venv.** This matters: the first
  build was unpinned, pulled `pgvector` 0.5.0 (venv has 0.4.2), and similarity
  search crashed at `similar_patients.py:89` — 0.5.0 returns `Vector` objects
  where `np.linalg.norm` expects numpy arrays.
- **Note:** the image uses **Python 3.12**, not the venv's 3.14, because torch's
  Linux wheel coverage for 3.14 was uncertain. Untested on 3.14.
- **Verified:** both `nurseassist-app:latest` (arm64) and
  `nurseassist-app:amd64` build and run against the local Postgres. All four
  demo patients return the same predictions as the local server, and the
  treatment-plan save returns 200. The amd64 image is confirmed `amd64/linux`
  — App Runner is amd64 while the dev Mac is arm64, so the deploy build **must**
  use `docker build --platform linux/amd64` or the container dies with
  `exec format error`.

#### 5b — AWS deployment (NOT STARTED — first billable step)
AWS CLI is configured with profile **`pharmaai`** (IAM user `PharmaAI`,
account `738107485501`, region `us-east-1`). The user's `default` profile is a
separate practice user and should not be used for this project.
- **RDS:** create Postgres (planned: `db.t4g.micro`, 20GB — dataset is ~2MB).
  Then `CREATE EXTENSION vector;`, run `db/schema.sql`, and load patients by
  running `scripts/load_csv_to_db.py` with `DATABASE_URL` pointed at RDS (no
  code change needed).
- **ECR:** create repo, build with `--platform linux/amd64`, push.
- **App Runner:** service from the ECR image, port 8000. Put `DATABASE_URL` in
  **Secrets Manager** rather than a plaintext env var — it contains the DB
  password.
- **VPC connector:** App Runner runs *outside* the VPC and RDS lives *inside*
  one, so by default they cannot talk (fails as a generic connection timeout).
  Attach a VPC connector and allow 5432 from it to the RDS security group. Do
  **not** make RDS public — App Runner's egress IPs aren't static, so that means
  opening `0.0.0.0/0`.
- **Cost:** ~$20/month total, billed continuously whether or not anyone visits.
  Check free-tier eligibility first. Fully reversible — deleting the RDS
  instance and App Runner service stops the charges.
- **Verify:** public App Runner URL serves the app and talks to RDS.

#### 5c — Run AWS temporarily, then switch back to local (user's plan)
The user wants AWS live for a while, then torn down to save money, while the
repo keeps showing the AWS work for recruiters.
- **No code fork.** `src/db.py` reads `DATABASE_URL` and nothing else decides
  the database, so local and AWS are the *same* codebase with different config.
- **While it's live, capture proof** (this is the part that survives teardown):
  screenshots of the App Runner console, the RDS instance, and the live app on
  its public URL. Add a README architecture section. A dead link on a résumé is
  worse than no link, so the screenshots matter more than the URL.
- **Optional:** write `docs/DEPLOY_AWS.md` *as the deployment happens* (not
  guessed upfront) so it records what actually worked and doubles as the
  teardown checklist.
- **Teardown:** delete RDS + App Runner, set `DATABASE_URL` back to the local
  Docker URL. `Dockerfile`, `.dockerignore`, `requirements-runtime.txt` and the
  docs stay in the repo permanently.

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
1. ~~Exact **`Patient_ID` generation** scheme for pending patients.~~
   **RESOLVED:** `PEND-<8 hex>` from `uuid4`, in `pending_store._new_id()`.
2. Which fields count as **PII to strip** for the de-identified training set
   (at minimum `Patient_Name`; likely keep `Patient_ID` only as an internal key).
3. Whether to **split CSS** into a shared file once there are 4+ pages.
   **Now overdue** — there are 4 pages, each with its own inline copy.
4. RDS instance size / cost ceiling before deploying. **Proposed but not yet
   confirmed by the user:** `db.t4g.micro`, 20GB, ~$13–15/mo. Check free-tier
   eligibility first.
5. **Should intake dedup?** Repeat Diagnose clicks create duplicate pending
   rows (see Known gaps). Fine for a demo; decide before Phase 6 feedback loop,
   since duplicates would pollute the training set.
