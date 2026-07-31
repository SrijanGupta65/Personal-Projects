# Resume Bullet Points — AI Pharmaceutical Bioinformatics

Pick the bullets that fit your resume space. Keep the one-line summary at the
top of the project entry, then 3–5 bullets under it.

> Note: the project uses **XGBoost** (a gradient-boosting model). The bullets say
> XGBoost to match the actual code. All patient data is synthetic/educational.

---

## One-line project summary

- Built a full-stack clinical decision-support prototype where an XGBoost model
  predicts a patient's likely illness and a pgvector similarity search retrieves
  the most medically similar past cases, surfacing both to a medical
  professional in a web dashboard to support diagnosis and treatment decisions.

## Machine learning

- Trained and fine-tuned an **XGBoost** multi-class illness-classification model,
  running hyperparameter tuning (cross-validated) to improve accuracy over a
  baseline, and versioned every training run with its metrics for reproducibility.
- Engineered a mixed numeric + text feature pipeline, encoding free-text patient
  symptoms into 384-dimensional embeddings (SentenceTransformers, all-MiniLM-L6-v2)
  alongside vital-sign features.

## Database & vector search

- Designed a **PostgreSQL** database and added **vector search** capability with
  the **pgvector** extension, storing 384-dim symptom embeddings for fast
  similarity queries over patient records.
- Implemented a hybrid similarity-search algorithm combining cosine similarity on
  symptom embeddings with distance on normalized vital signs to rank the most
  medically similar historical cases.

## Full-stack & cloud deployment

- Developed a **FastAPI** backend and web UI serving live model predictions and
  similarity results, with auto-generated API documentation.
- Containerized the application with **Docker** and **deployed to AWS** using
  **App Runner** for the service and **Amazon RDS (PostgreSQL)** for the managed
  database, with configuration driven by environment variables for portable
  local-to-cloud deploys.

## Design & engineering practices (extra, recruiter-friendly)

- Architected a privacy-conscious data model that separates patient PII from the
  de-identified data used for model training.
- Built a human-in-the-loop workflow: clinician intake → model prediction +
  similar-case retrieval → treatment-plan capture, laying groundwork for a
  feedback loop that grows the training set from confirmed outcomes.
- Emphasized safety and explainability — every output is labeled a decision-support
  estimate (not medical advice) and shows *why* a case matched (symptom vs. vitals).
