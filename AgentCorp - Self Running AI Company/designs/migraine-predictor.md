# MigrainePredictor: System Design

## Overview
MigrainePredictor is a mobile/web application that leverages smartwatch sensor data (heart rate, skin temperature, motion, galvanic skin response, etc.) to forecast migraine attacks up to 24 hours in advance. The system ingests raw sensor streams, preprocesses them, feeds them into a lightweight recurrent neural network, and delivers real‑time warnings and preventive suggestions to the user. The architecture is designed for rapid prototyping, easy scaling, and compliance with medical data regulations.

---

## System Architecture  
```mermaid
flowchart TD
  subgraph Smartwatch[Smartwatch]
    A1[sensor streams] --> A2[HealthKit/HealthStore, Google Fit]
    A2 --> A3[watchOS App] 
  end

  subgraph MobileApp[Mobile App]
    B1[Android/iOS] --> B2[Local Data Buffer]
    B2 --> B3[Upload API] 
  end

  subgraph Backend[Backend Services]
    C1[API Gateway] -->|Auth| C2[Auth Service]
    C2 --> C5[User Service]
    C1 -->|Data| C3[Ingestion Service] 
    C3 --> C4[Preprocessing Service]
    C4 --> C6[Model Service]
    C6 --> C7[Prediction Service]
    C7 --> C8[Notification Service]
    C1 -->|Retrieve| C5
    C1 -->|Retrieve| C7
  end

  subgraph DataStore[Data Store]
    D1[PostgreSQL] --> D2[TimescaleDB]
    D3[Redis] 
    D3 --> C4
    D3 --> C7
    C4 --> D1
    C7 --> D1
  end

  subgraph Frontend[Frontend]
    E1[Web Dashboard] --> C5
    E1 --> C7
  end

  subgraph Controls[External Services]
    F1[Cloud ML Service] --> C6
    F2[SMS/FCM] --> C8
  end

  %% Connections
  B3 --> C1
  C5 --> D1
  C8 --> F2
  C6 --> F1

  classDef data color:#f9c; font-weight:bold
  classDef service color:#cfc; font-weight:bold
  classDef store color:#cff
  classDef external color:#fcc

  class A1,A2,A3,B1,B2,B3 service
  class C1,C2,C3,C4,C5,C6,C7,C8 service
  class D1,D2,D3 store
  class E1 service
  class F1,F2 external
```

---

## Workflow  

| Stage | Component | Responsibility |
|-------|-----------|----------------|
| 1. Data Capture | Smartwatch App | Collects sensor data and batches it locally. |
| 2. Data Transfer | Mobile App Upload API | Sends batches to backend over HTTPS. |
| 3. Authentication | Auth Service | Validates API keys / OAuth tokens. |
| 4. Ingestion | Ingestion Service | Stores raw readings, tags with timestamp/user. |
| 5. Preprocessing | Preprocessing Service | Normalizes, interpolates missing values, extracts features. |
| 6. Prediction | Model Service / Prediction Service | Executes model inference, timestamps predictions. |
| 7. Storage | TimescaleDB | Persists raw and processed data, predictions. |
| 8. Notification | Notification Service | Creates push notifications when risk ≥ threshold. |
| 9. User Interaction | Mobile/ Web Client | Displays predictions, alerts, and preventive tips. |

---

## Main User Flow  
```mermaid
sequenceDiagram
    participant U as User
    participant M as Mobile App
    participant AP as API Gateway
    participant IS as Ingestion Service
    participant PS as Preprocessing Service
    participant MS as Model Service
    participant NS as Notification Service
    participant W as Web Dashboard

    U->>M: Wear smartwatch, allow permissions
    M->>AP: POST /data (batch)
    AP->>IS: Pass raw data
    IS->>IS: Store raw in TimescaleDB
    IS->>PS: Trigger preprocessing
    PS->>PS: Feature extraction
    PS->>MS: Forward features
    MS->>MS: Run LSTM / RETAIN model
    MS->>NS: Send prediction
    NS->>M: Trigger push if risk > 70%
    M-->>U: Show migraine risk alert
    U->>W: View dashboard (predictions, history)
    W->>AP: GET /predictions
    AP->>IS: Retrieve predictions
    IS->>W: Return JSON
```

---

## Component Specs  

| Component | Purpose | Inputs | Outputs | Completion Sign‑post |
|-----------|---------|--------|---------|----------------------|
| Smartwatch App | Capture sensor data | Sensor APIs (hr, ecg, gsr, etc.) | Timestamped data bundle | Data bundle < 5 MB, includes checksum |
| Mobile Upload API | Transfer data to backend | Auth token, data bundle | ACK response | 200 OK, record ID stored |
| Auth Service | Secure access | OAuth2/OpenID token | JWT / session ID | Valid token & permissions |
| Ingestion Service | Persist raw data | Data bundle | DB insert status | Rows inserted, no errors |
| Preprocessing Service | Clean & feature‐engineer | Raw readings | Feature vector JSON | Valid JSON, no missing fields |
| Model Service | Run prediction | Feature vector | Probability score (0–1) | Score > 0.5 indicates risk |
| Prediction Service | Persist & expose predictions | Score, user ID | Stored record | Record timestamped, status=complete |
| Notification Service | Send alerts | User device token, risk score | Push/FCM message | Message delivered or queued |
| Web Dashboard | User portal | Auth token, request | HTML/JSON | Rendered UI, API latency < 1s |
| Data Store | Long‑term storage | All components | Persistent data | No data loss, TTL / retention policies |

---

## Data Model  
```mermaid
erDiagram
    USER {
        integer id PK
        string  email
        string  password_hash
        datetime created_at
    }

    SESSION {
        integer id PK
        integer user_id FK
        datetime start
        datetime end
    }

    READING {
        integer id PK
        integer session_id FK
        datetime timestamp
        double heart_rate
        double skin_temp
        double gsr
        double accel_x
        double accel_y
        double accel_z
    }

    FEATURE {
        integer id PK
        integer reading_id FK
        double mean_hr
        double std_hr
        double mean_gsr
    }

    PREDICTION {
        integer id PK
        integer session_id FK
        datetime prediction_time
        double risk_score
        string  status
    }

    NOTIFICATION {
        integer id PK
        integer user_id FK
        datetime sent_at
        string  title
        string  body
    }

    USER ||--o{ SESSION : owns
    SESSION ||--o{ READING : contains
    READING ||--|{ FEATURE : produces
    SESSION ||--o{ PREDICTION : generates
    USER ||--o{ NOTIFICATION : receives
```

**Explanation**  
- `USER` stores credentials and demographics.  
- `SESSION` represents a watch or monitoring session (e.g., overnight).  
- `READING` records raw sensor samples.  
- `FEATURE` holds derived statistical features used by the model.  
- `PREDICTION` stores each inference result with a timestamp.  
- `NOTIFICATION` logs alerts sent to the user.

---

## API Endpoints  

| Method | Path | Purpose | Request Body | Response |
|--------|------|---------|--------------|----------|
| POST | `/api/auth/login` | User login | `{email, password}` | `{token, expires}` |
| POST | `/api/auth/signup` | Create account | `{email, password}` | `{user_id}` |
| POST | `/api/data/batch` | Upload sensor data | `{session_id, readings: [{ts, hr, temp, gsr, ax, ay, az}]}` | `{status, inserted_count}` |
| GET  | `/api/predictions?start=<>&end=<>&user_id=<id>` | Retrieve predictions | none | `[{prediction_time, risk_score, status}]` |
| GET  | `/api/notifications?user_id=<id>` | List notifications | none | `[{id, sent_at, title, body}]` |
| POST | `/api/settings` | Update user preferences (threshold, notification opt‑in) | `{threshold, fcm_token, opt_in}` | `{status}` |
| GET  | `/api/model/info` | Get model version and health | none | `{model_version, loaded, latency_ms}` |

*All endpoints are authenticated via Bearer JWT.*

---

## Security  

1. **Transport Layer** – All traffic via HTTPS/TLS 1.3.  
2. **Authentication** – OAuth2 / OpenID Connect for user login; token rotates every 24 h.  
3. **Authorization** – Role‑based access; only owners can query their data.  
4. **Data Encryption** –  
   - On‑device encryption for local buffers (AES‑256).  
   - At‑rest encryption for PostgreSQL tables (pgcrypto).  
5. **Audit Logging** – Every read/write operation logged with user ID, IP, and timestamp.  
6. **GDPR / HIPAA** – Data anonymized for training; user can delete all data.  
7. **Rate Limiting** – 100 req/min per user to prevent abuse.  
8. **Serverless Compartmentalization** – Each microservice runs in its own Docker container with least‑privilege IAM roles.  
9. **Secret Management** – AWS Secrets Manager for API keys, DB credentials.

---

## Technologies Used  

| Layer | Tool / Library |
|-------|----------------|
| **Wearable** | watchOS (Swift), HealthKit, Android Wear API |
| **Mobile** | Kotlin / Swift, Retrofit / Alamofire (HTTP) |
| **Backend** | Python 3.11, FastAPI, Docker, uvicorn |
| **Model** | TensorFlow 2.11 (LSTM or RETAIN) in a lightweight container |
| **Database** | PostgreSQL + TimescaleDB (time‑series), Redis (cache) |
| **Messaging** | FCM / APNS for push, Amazon SNS for SMS fallback |
| **API Gateway** | Kong or AWS API Gateway |
| **Deployment** | AWS ECS (Fargate) or Kubernetes, CloudWatch for monitoring |
| **CI/CD** | GitHub Actions, Terraform for infra |
| **Testing** | PyTest, Postman, Jest for mobile |
| **Security** | Keycloak for auth, Vault for secrets |

---

## Folder Structure  

```
migrainpredictor/
├─ app/                         # Main application code
│  ├─ backend/
│  │  ├─ ingestion/
│  │  ├─ preprocessing/
│  │  ├─ model/
│  │  └─ notifications/
│  ├─ models/                   # ML models, training scripts
│  ├─ resources/                # Configs, Dockerfiles, terraform
│  └─ tests/
├─ mobile/
│  ├─ ios/
│  │  └─ MigrainPredictor.swift
│  └─ android/
│     └─ Main.kt
├─ web/
│  ├─ src/
│  ├─ public/
│  └─ build/
├─ docs/
│  ├─ architecture.md
│  └─ api_spec.md
├─ scripts/                     # DB migration, seed data
├─ .env.example
├─ Dockerfile
├─ docker-compose.yml
├─ README.md
└─ LICENSE
```

---

## Build Order  

1. **Setup Development Environment**  
   ```bash
   git clone <repo>
   cd migrainpredictor
   cp .env.example .env
   ```

2. **Deploy Databases**  
   ```bash
   docker-compose up -d db
   ```

3. **Run Migrations**  
   ```bash
   python -m app.migrations.apply
   ```

4. **Build Backend Services**  
   ```bash
   docker build -t mgp/backend .
   docker run -p 8000:8000 mgp/backend
   ```

5. **Train / Load ML Model**  
   ```bash
   python -m app.models.train
   python -m app.models.export
   ```

6. **Deploy Mobile / Web Clients**  
   - iOS: Xcode build.  
   - Android: Gradle build.  
   - Web: `npm install && npm run build`.

7. **Configure API Gateway & FCM/APNS** (update `.env` with keys).

8. **Run Integration Tests**  
   ```bash
   pytest app/tests
   ```

9. **Start Production Orchestration**  
   ```bash
   docker stack deploy -c docker-compose.yml mGP
   ```

10. **Verify Health** – Check `/api/model/info`, push notifications, and dashboard data.

---

*This design focuses on a minimal viable product while keeping the architecture modular for future enhancements (e.g., adding additional sensors, more complex models, data sharing with clinicians, or expanded dashboards).*