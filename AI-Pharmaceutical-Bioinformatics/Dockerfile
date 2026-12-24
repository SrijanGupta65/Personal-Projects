# Docker image for the clinical decision-support web app.
#
# Build it:   docker build -t nurseassist-app .
# Run it:     docker run -p 8000:8000 -e DATABASE_URL=... nurseassist-app
#
# The app reads patients from Postgres, so DATABASE_URL must point at a running
# database (local Docker Postgres for development, AWS RDS in production).

FROM python:3.12-slim

# Keep Python output unbuffered so logs show up immediately in Docker/AWS logs,
# and skip writing .pyc files we would never reuse.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Install PyTorch from the CPU-only index FIRST. sentence-transformers depends
# on torch, and the default install pulls the much larger GPU (CUDA) build,
# which is useless here because the server has no GPU.
RUN pip install --no-cache-dir torch==2.12.0 --index-url https://download.pytorch.org/whl/cpu

# Then the rest of the app's packages from normal PyPI.
COPY requirements-runtime.txt .
RUN pip install --no-cache-dir -r requirements-runtime.txt

# Run the app as a normal (non-root) user with ID 1000. Hugging Face Spaces
# requires this, and it is safer everywhere else too. The ML libraries crash if
# the running user has no account entry, so we create a real one.
RUN useradd -m -u 1000 user && chown user /app
USER user

# Download the sentence-transformer model into the image at BUILD time.
# Without this, the first request on a fresh server would stall while the model
# downloaded from the internet.
ENV HF_HOME=/app/.cache/huggingface
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

# Application code, page templates, and the trained model runs.
# predict.py loads the ACTIVE run from outputs/illness_classifier/.
# model_params/ (tuned hyperparameters) and data/demo/ (the demo patient
# batches) are needed by the retraining demo on the /retrain page.
# --chown lets the app write new model runs into outputs/.
COPY --chown=user app.py .
COPY --chown=user src/ ./src/
COPY --chown=user ui/ ./ui/
COPY --chown=user outputs/ ./outputs/
COPY --chown=user model_params/ ./model_params/
COPY --chown=user data/demo/ ./data/demo/

# App Runner sends traffic to this port.
EXPOSE 8000

# Bind to 0.0.0.0 (not 127.0.0.1) so the server is reachable from outside
# the container.
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
