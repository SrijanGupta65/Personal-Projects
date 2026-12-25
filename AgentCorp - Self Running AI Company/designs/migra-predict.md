# MigraPredict: System Design
---

## Overview  
MigraPredict is a lightweight mobile-focused service that predicts imminent migraines using smartwatch sensor data. The app streams heart‑rate, skin‑conductance, movement, and other telemetry to a backend that extracts features, runs a trained model, and returns a risk score. Users receive a notification 30‑60 minutes in advance, enabling them to take preventative action.

---

## System Architecture  

```mermaid
flowchart TD
    %% Subgraph: Mobile Front‑end
    subgraph Mobile
        A[User] -->|Sync watch data| B[Smartwatch API]
        B -->|POST /data| C[API Gateway]
    end

    %% Subgraph: API & Processing
    subgraph Backend
        C -->|POST /data| D[Lambda: Ingest]
        D -->|Put item| E["SQS (Data Queue)"]
        E -->|Consume| F[Lambda: Preprocess/Feature]
        F -->|Invoke| G[SageMaker Endpoint]
        G -->|Result| H[Lambda: Persist]
        H -->|Store| I[PostgreSQL]
        H -->|Notify| J[WebSocket/Broker]
    end

    classDef client fill:#fde68a,stroke:#b45309,color:#000
    classDef svc fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef db fill:#f0fdf4,stroke:#16a34a,color:#111827
    classDef msg fill:#f9fafb,stroke:#64748b,color:#111827
    class Mobile client
    class Backend,D,E,F,G,H svc
    class I db
    class J msg
```

* Data originates on a smartwatch and is pushed to the backend via the mobile client.  
* `API Gateway` exposes REST endpoints.  
* A Lambda function ingests data, enqueues it for processing.  
* Another Lambda extracts features and calls a SageMaker endpoint.  
* Results are persisted in PostgreSQL and pushed to the user via WebSocket.  

---

## Workflow  

| Stage | Component | Responsibility |
|-------|-----------|----------------|
|1|Mobile App|Collect sensor data, authenticate user, push to backend.|
|2|API Gateway|Route incoming `/data` requests, enforce throttling.|
|3|Ingest Lambda|Validate payload, store raw data, enqueue for processing.|
|4|Data Queue (SQS)|Decouple ingestion from feature extraction.|
|5|Feature Lambda|Pre‑process raw values, compute statistical/temporal features.|
|6|Model Endpoint|Run inference on extracted features.|
|7|Persist Lambda|Store predictions, update user timeline.|
|8|Notification Service|Send push via WebSocket / FCM when risk > threshold.|

---

## Main User Flow  

```mermaid
sequenceDiagram
    participant U as User
    participant M as Mobile App
    participant GW as API Gateway
    participant L1 as Ingest Lambda
    participant Q as SQS
    participant L2 as Feature Lambda
    participant SM as SageMaker
    participant L3 as Persist Lambda
    participant DB as PostgreSQL
    participant NS as Notification Service

    U->>M: Sync data (heart rate, etc.)
    M->>GW: POST /data
    GW->>L1: Invoke Ingest
    L1->>Q: Enqueue data item
    Q->>L2: Invoke Feature Lambda
    L2->>SM: Invoke inference
    SM-->>L2: Prediction (score)
    L2->>L3: Store prediction
    L3->>DB: INSERT prediction
    L3->>NS: Send push if score ≥ 0.75
    NS-->>M: WebSocket notification
    M->>U: Show migraine risk alert
```

---

## Component Specs  

| Component | Purpose | Inputs | Outputs | Success Criteria |
|-----------|---------|--------|---------|------------------|
| **Mobile App** | Interface for the user and data capture | Watch data packets, user auth token | POST `/data` to backend, push notification | Data payload < 1 kb, signed JWT verified |
| **API Gateway** | Public entry point, throttling, CORS | HTTP request | HTTP response, invoke Lambda | 200 OK for valid calls, 4xx for invalid |
| **Ingest Lambda** | Validate, store raw packet, enqueue | HTTP POST JSON | SQS message with packet ID | Message published within 1 sec |
| **SQS Queue** | Decouple ingestion & processing | Message | Trigger Feature Lambda | 99.9 % delivery |
| **Feature Lambda** | Compute time‑window + statistical features | Raw packet | Feature vector | Features computed in < 500 ms |
| **SageMaker Endpoint** | Model inference | Feature vector | Probability of migraine | ≥95 % inference latency |
| **Persist Lambda** | Store prediction, update timeline | Feature vector + score | DB row in `predictions` | Insert succeeded, upsert on id |
| **PostgreSQL** | Durable storage for user profile, data packets, predictions | SQL INSERT/SELECT | Confirmation | 99.9 % availability |
| **Notification Service** | Push real‑time alerts via WebSocket/FCM | Prediction score | Push notification | Delivered within 5 sec |
| **WebSocket Gateway** | Real‑time channel between server & mobile app | WebSocket frames | Ack | 99.9 % open connections |

---

## Data Model  

```mermaid
erDiagram
    USER {
        int id PK
        string name
        string email
        string device_id
        datetime created_at
    }
    DATA_PACKET {
        int id PK
        int user_id FK
        json payload
        datetime recorded_at
    }
    PREDICTION {
        int id PK
        int data_packet_id FK
        float score
        datetime created_at
    }
    USER ||--o{ DATA_PACKET : "has"
    DATA_PACKET ||--o{ PREDICTION : "generates"
```

* `USER` stores basic account info and device linkage.  
* `DATA_PACKET` logs raw telemetry (JSON).  
* `PREDICTION` links to the packet and contains the risk score.

---

## API Endpoints  

| Method | Path | Description | Request | Response | Auth |
|--------|------|-------------|---------|----------|------|
| POST | `/api/data` | Ingest raw smartwatch data | `{ user_id, device_id, timestamp, sensor_values }` | `{ status: "queued", packet_id }` | API Key or OAuth |
| GET | `/api/predictions?user_id={}` | Retrieve user’s recent predictions | N/A | `[ { packet_id, score, recorded_at } ]` | Bearer JWT |
| POST | `/api/notifications/register` | Register WebSocket connection for notifications | `{ user_id, device_token }` | `{ status: "registered" }` | Bearer JWT |

---

## Security  

| Aspect | Measures |
|--------|----------|
| **Transport** | HTTPS everywhere; TLS‑1.3 |
| **Authentication** | OAuth 2.0 (PKCE) for mobile flows; API keys for backend services |
| **Authorization** | RBAC: users can only access own data |
| **Encryption** | AES‑256 on data at rest in S3 / DB; forward‑ secrecy in WebSockets |
| **Rate Limiting** | API Gateway quotas (100 req/min per device) |
| **Secrets** | AWS Secrets Manager to store DB creds, model keys |
| **Logging** | CloudWatch with log retention 90 days, filter for suspicious patterns |
| **Vulnerability Scanning** | Dependabot for dependencies, weekly Snyk scans |

---

## Technologies Used  

| Layer | Tool / Library |
|-------|----------------|
| Frontend (Android/iOS) | Kotlin/Swift + Wear OS/WatchOS APIs |
| MQTT / WebSocket | Amazon API Gateway WebSocket API |
| Backend API | Node.js 20 / TypeScript |
| Serverless Functions | AWS Lambda (Python 3.12 + Node) |
| Queue | Amazon SQS Standard |
| Inference | Amazon SageMaker (pre‑trained XGBoost/RNN) |
| Persistence | Amazon RDS PostgreSQL (Aurora Serverless v2) |
| Auth | AWS Cognito (OAuth 2.0) |
| DevOps | Terraform + Docker (for local dev) |
| Monitoring | Amazon CloudWatch + Lambda Insights |
| CI/CD | GitHub Actions |
| Packaging | Amazon S3 (model artifacts) |

---

## Folder Structure  

```
migrapredict/
├── backend/
│   ├── lambda/
│   │   ├── ingest/
│   │   │   └── handler.ts
│   │   ├── preprocess/
│   │   │   └── handler.ts
│   │   ├── persist/
│   │   │   └── handler.ts
│   ├── api-gateway/
│   │   └── spec.yml
│   ├── db/
│   │   ├── migrations/
│   │   │   └── V01__init.sql
│   │   └── seeders/
│   ├── tests/
│   └── package.json
├── mobile/
│   ├── android/
│   └── ios/
├── terraform/
│   ├── main.tf
│   ├── variables.tf
│   └── outputs.tf
├── docs/
│   └── system_design.md
└── .gitignore
```

---

## Build Order  

1. **Set up IaC** – Run `terraform apply` to provision API Gateway, Lambda roles, SQS queue, and RDS.  
2. **Create DB Schema** – Execute migrations in `backend/db/migrations`.  
3. **Deploy Lambda Functions** – Package and push using `zip` or `serverless` framework.  
4. **Configure SageMaker** – Deploy trained model endpoint.  
5. **Mobile App** – Implement data sync and WebSocket registration.  
6. **Set up Cognito** – Create user pool, authorizer for API Gateway.  
7. **Integrate Security** – Configure API keys, IAM policies, and CloudWatch logs.  
8. **Run Integration Tests** – Validate end‑to‑end flow using `backend/tests`.  
9. **Deploy to Production** – After passing checks, promote to `prod` stage.  
10. **Monitor & Iterate** – Set up dashboards, alarms, and schedule model retraining.

---