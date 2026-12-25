# AI Pharmaceutical Bioinformatics

**A clinical decision-support prototype that helps nurses, pharmacists, and
physicians reason about a new patient by grounding the decision in medically
similar past cases.**

> ⚠️ **This is an educational prototype built on synthetic data.** It is not a
> medical device, it does not prescribe, and nothing it outputs is medical
> advice. Every figure below describes model performance on a synthetic
> dataset. See [Safety and limitations](#safety-and-limitations).

## Demo

[![Watch the demo video](docs/demo-preview.jpg)](https://github.com/SrijanGupta65/Personal-Projects/blob/main/Portfolio%20Website/media/ai-pharma-demo.mp4)

Click the image to watch the demo (2 min 50 s, with sound). It covers diagnosing
a patient and the automatic retraining pipeline.

---

## About the project

This project takes a patient's vital signs and symptoms and predicts their
illness. It then finds the most medically similar patients from past cases and
shows what treatment they received, so a clinician can build a treatment plan
for the new patient based on real comparable evidence.

It does three things:

1. **Predicts the illness** from vitals and symptoms, with a confidence score
   and the alternative diagnoses it considered.
2. **Finds the 5 most similar past patients**, ranked on both symptom match and
   vital-sign match, and shows their medication and dosage.
3. **Records a treatment plan** written by the professional, pre-filled with the
   model's prediction and editable at every field.

Dosage matters here. The same drug at the same dose affects two patients
differently depending on kidney function, weight, and age — so seeing what was
given to genuinely comparable patients is more useful than a generic guideline.

The system supports the decision. It does not make it. A clinician writes the
plan; the tool makes the evidence and the model's reasoning visible.

### Example scenario

A 71-year-old woman arrives with fever, a productive cough, and shortness of
breath. Her temperature is 38.9 °C, heart rate 112 bpm, respiratory rate 27, and
oxygen saturation 90%. She has type 2 diabetes, hypertension, reduced kidney
function (eGFR 62), and a penicillin allergy.

A nurse enters this into the intake form and presses Diagnose. The system
returns:

**Predicted illness — Pneumonia, 99% confidence.** Alternatives considered:
COPD exacerbation, influenza.

**5 most similar past patients**, each with a match breakdown. The closest is a
patient with 100% symptom similarity and 100% vitals similarity; the next is a
COPD case at 96% symptom / 85% vitals — visibly a weaker match on physiology,
and the interface says so rather than hiding it.

Opening a match shows that patient's full record: their medication, the exact
dosage they received, and the reasoning behind it. Because their kidney function
is comparable, the dose is relevant rather than something requiring adjustment
from a standard adult dose.

The nurse reviews the matches, notes that penicillin is ruled out by the
allergy, and writes the treatment plan on the next page. The prediction is
pre-filled and editable — if the clinician disagrees with the model, they change
it. The plan is saved against the patient, and the model is not updated from it,
because no outcome has been confirmed yet.

### Results

| Metric | Value |
|---|---|
| Illness classification accuracy (held-out test set) | **96%** |
| Illnesses classified | 12 |
| Synthetic patients | 310 |

Every training run is versioned with its own saved metrics under
`outputs/illness_classifier/`.

---

## How it works

```
Intake form  →  Feature preparation  →  ┌─ XGBoost classifier  → predicted illness + confidence
                                        │
                                        └─ Vector similarity   → 5 closest prior cases
                                                                         ↓
                                                          Treatment plan recorded by clinician
```

**Feature preparation.** Each patient becomes a 391-dimension vector: 7
clinical vitals plus a 384-dimension semantic embedding of their free-text
symptom description.

**Classification.** An XGBoost model predicts the illness and returns
probabilities, so the interface can show "Pneumonia, 99% confidence" together
with the runner-up diagnoses rather than a bare label.

**Similarity search.** Finding comparable patients uses a hybrid score, because
neither signal is sufficient alone — two patients can describe identical
symptoms while being physiologically very different:

- **Symptom similarity** — cosine similarity between sentence embeddings,
  computed in Postgres via `pgvector`
- **Vitals similarity** — Euclidean distance over z-scored vital signs

Both are min-max scaled to 0–1 and blended 50/50. The interface shows each
component separately, so a clinician can see *why* a case ranked highly.

**Explainability.** Confidence scores, alternative diagnoses, and the two
similarity components are all surfaced in the UI. A support tool whose
reasoning is opaque is one a professional cannot safely act on.

---

## Technologies used

### Machine learning

- **XGBoost** — gradient-boosted decision trees for multi-class illness
  classification. Chosen over a deep model because the dataset is small and
  tabular, where boosted trees typically outperform neural networks.
- **Sentence Transformers** (`all-MiniLM-L6-v2`) — encodes free-text symptom
  descriptions into 384-dimension semantic embeddings, so "shortness of breath"
  and "difficulty breathing" land near each other in vector space rather than
  being treated as unrelated strings.
- **scikit-learn** — train/test splitting, cross-validation, and z-score
  standardization of vital signs.

**ML concepts applied**

- Multi-class classification with probability outputs
- Semantic text embeddings and transfer learning from a pretrained model
- Vector similarity search (cosine similarity, k-nearest neighbours)
- Hybrid retrieval combining semantic and numeric distance
- Hyperparameter tuning with cross-validated search
- Class imbalance handling — classes with fewer than 10 patients are excluded
  rather than modelled on insufficient evidence
- Feature standardization so vitals on different scales contribute comparably
- Versioned, reproducible training runs with persisted metrics

### Data and storage

- **PostgreSQL 16** — relational store for patient records
- **pgvector** — vector similarity search executed inside the database, so
  embeddings never have to be pulled into Python to be compared
- **pandas / NumPy** — data preparation and feature assembly

### Backend and web

- **FastAPI** — web framework serving the application and its routes
- **Jinja2** — server-side templating for the patient-facing pages
- **Uvicorn** — ASGI server
- **HTML / CSS** — responsive interface, no frontend framework

### Infrastructure and DevOps

- **Docker** — the application is containerized, with CPU-only PyTorch and the
  sentence-transformer model baked into the image so a fresh container starts
  without downloading weights. Multi-architecture builds verified for both
  `arm64` (development) and `amd64` (cloud).
- **Docker Compose** — local Postgres + pgvector, running the same database
  engine as the cloud target so local and deployed behaviour match
- **AWS** *(deployment target — see [Roadmap](#roadmap))* — **RDS** for managed
  Postgres, **ECR** for the container registry, **App Runner** for the hosted
  service, **Secrets Manager** for the database credentials, and a **VPC
  connector** so the service reaches the database privately rather than over
  the public internet
- **Environment-based configuration** — a single `DATABASE_URL` variable
  selects local or cloud Postgres, so no code changes are needed to move
  between them

---

## Project structure

```
app.py                  FastAPI application and routes
retrain.py / train.py   Entry points for retraining the classifier
Dockerfile              Container image definition
docker-compose.yml      Local Postgres + pgvector

src/
  db.py                 Database connection (reads DATABASE_URL)
  data_preparation.py   Column constants and symptom embedding
  patient_store.py      Historical patients — reads and training data
  pending_store.py      New intakes awaiting a confirmed outcome
  similar_patients.py   Hybrid similarity search
  illness_classifier.py Model training and versioned run output
  predict.py            Inference against the latest trained run

ui/                     Jinja2 templates for the four pages
db/schema.sql           Table definitions
data/raw/               Original synthetic dataset (never modified)
outputs/                Versioned training runs with metrics
notebooks/              Exploration and hyperparameter tuning
docs/                   Build plan and design notes
```

---

## Running it locally

**Requirements:** Python 3.12+, Docker

```bash
# 1. Start Postgres with pgvector
docker compose up -d

# 2. Configure the database connection
cp .env.example .env

# 3. Install dependencies
python -m venv venv
./venv/bin/pip install -r requirements.txt

# 4. Load the synthetic patients
./venv/bin/python scripts/load_csv_to_db.py

# 5. Run the app
./venv/bin/uvicorn app:app --reload
```

Open http://localhost:8000. The intake form includes **sample patients** —
click one to populate every field, then press Diagnose.

**Or run the containerized version:**

```bash
docker build -t nurseassist-app .
docker run -p 8000:8000 \
  -e DATABASE_URL="postgresql://nurseassist:nurseassist@host.docker.internal:5432/nurseassist" \
  nurseassist-app
```

**Retraining:** point `NEW_DATA_PATH` in `retrain.py` at a CSV of new patients
and run `./venv/bin/python retrain.py`. Each run writes a new timestamped folder
under `outputs/illness_classifier/`; previous runs are never overwritten.

---

## Safety and limitations

This project is a technical prototype and a portfolio piece. It is deliberately
explicit about what it is not:

- **The data is entirely synthetic.** No real patient information is used, and
  no result reflects real clinical outcomes.
- **It does not prescribe.** Medication and dosage information shown alongside
  similar cases is synthetic reference data. Any treatment plan is written and
  owned by the professional using the tool.
- **96% accuracy is a benchmark on synthetic data**, not evidence of clinical
  validity. Real clinical deployment would require prospective validation,
  regulatory approval, and clinical governance that this project does not have.
- **12 illnesses are covered.** Three classes in the dataset had too few
  patients to model responsibly and were excluded rather than fitted on thin
  evidence.
- **New intakes never affect the model.** Submitted patients are stored in a
  separate `pending_patients` table specifically so unconfirmed cases cannot
  leak into training data or similarity results.

---

## Roadmap

- [x] Data pipeline, embeddings, and clustering
- [x] Illness classifier with versioned training runs
- [x] Postgres + pgvector similarity search
- [x] FastAPI web application with live diagnosis and matching
- [x] Treatment plan capture
- [x] Containerization with multi-architecture builds
- [ ] AWS deployment (RDS, ECR, App Runner)
- [ ] Outcome feedback loop — confirm whether treatment worked, then promote
      confirmed cases into the training set
- [ ] Three-store data split so the model trains on de-identified records only
