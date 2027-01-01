---
title: Nigeria Housing Price Predictor
emoji: 🏠
colorFrom: green
colorTo: yellow
sdk: docker
pinned: false
---

# Nigeria Housing Price Predictor (End-to-End MLOps)

[![MLOps End-to-End Pipeline](https://github.com/samuel-shaibu/nigeria-housing-mlops/actions/workflows/ci.yml/badge.svg)](https://github.com/samuel-shaibu/nigeria-housing-mlops/actions/workflows/ci.yml)

An end-to-end **Machine Learning Microservice** that predicts housing prices in Nigeria using real-world data.  
This project demonstrates **production-grade MLOps practices**, including automated data pipelines, containerization, CI integration, and model deployment.

---

## System Architecture

The project follows a modular MLOps architecture, separating:
- **Experimentation (Model Development)**
- **Production (API Serving & Deployment)**

```mermaid
graph LR
    A[Raw Data CSV] -->|ETL Pipeline| B(Preprocessing & Cleaning)
    B -->|Train| C{Random Forest Model}
    C -->|Serialize| D[Model Artifact .pkl]
    D -->|Load| E[Flask Microservice]
    E -->|Dockerize| F[Production Container]
   
    subgraph CI_CD [GitHub Actions Pipeline]
    G[Push Code] --> H[Install Dependencies]
    H --> I[Run Pytest]
    I -->|Pass| J[Build Docker Image]
    end
````

---

## 🛠 Tech Stack

### **Core**

* Python 3.12
* Pandas
* Scikit-Learn (Pipelines)

### **API**

* Flask (RESTful Microservice)
* Gunicorn (production WSGI server)

### **Containerization & Orchestration**

* Docker (slim image, Tini init)
* Kubernetes (k3s) with health probes and replicas

### **CI/CD**

* GitHub Actions (Automated Testing)

### **Environment**

* WSL 2 (Ubuntu Linux)

---

## 🚀 Quick Start

You can run this project using **Docker (recommended)** or directly via **Python**.

---

### **Option 1: Using Docker**

Train the model first (the `.pkl` is not stored in the repo), then:

```bash
python model_development/train_model.py
docker build -t housing-predictor .
docker run -p 7860:7860 housing-predictor
```

The container runs the app with Gunicorn on port 7860.

---

### **Option 2: Local Python Environment (Development)**

```bash
# 1. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Train the model (Generates the .pkl artifact)
python model_development/train_model.py

# 4. Start the API server
python app/main.py
```

### **Option 3: Kubernetes (k3s)**

```bash
docker build -t housing-predictor:latest .
docker save housing-predictor:latest | sudo k3s ctr images import -
sudo k3s kubectl apply -f housing-predictor-k8s.yaml
curl localhost:30080/health
```

Scale and test self-healing:

```bash
sudo k3s kubectl scale deployment housing-predictor --replicas=3
sudo k3s kubectl delete pod <pod-name>
```
---

## ⚡ API Usage

Once the server is running at **http://localhost:7860**, you can check its health and request predictions.

### **Endpoints**

```
GET  /health      Returns {"status": "ok"} when the service is up
POST /predict     Returns a predicted price for the given property
```

### **Example Request (cURL)**

```bash
curl -X POST http://localhost:7860/predict \
     -H "Content-Type: application/json" \
     -d '{"bedrooms": 4, "bathrooms": 4, "toilets": 5, "parking_space": 3, "town": "Lekki", "state": "Lagos"}'

```

---

### **Example Response**

```json
{
    "formatted_price": "₦ 112,655,283.33",
    "predicted_price": 112655283.33379728,
    "status": "success"
}
```

---

## 📂 Project Structure

```
nigeria-housing-mlops/
├── .github/workflows/    # CI/CD Pipeline Configuration
├── app/                  # Flask Production App
│   └── main.py           # API Entry Point
├── data/                 # Local Data Storage (Ignored by Git)
├── model_development/    # Data Science Environment
│   └── train_model.py    # Training & Serialization Script
├── tests/                # Automated Tests
│   └── test_app.py       # API Integration Tests
├── Dockerfile            # Container Instructions
├── requirements.txt      # Dependency Lockfile
└── README.md             # Project Documentation
```

---

## 🧪 Testing

Run automated tests using **pytest**:

```bash
pytest
```

---

## Kubernetes Deployment (k3s)

- Flask + gunicorn API with `/health` (liveness) and `/ready` (model loaded) checks
- Autoscaling from 2 to 6 pods at 70% average CPU
- Predictions logged to PostgreSQL (StatefulSet with persistent storage)

### Run it

```bash
kubectl create secret generic postgres-secret --from-literal=POSTGRES_PASSWORD='your-password'
docker build -t housing-predictor:v5 .
docker save housing-predictor:v5 | sudo k3s ctr images import -
kubectl apply -f postgres.yaml -f housing-predictor-k8s.yaml -f hpa.yaml
```

### Load testing (ApacheBench, 50 concurrent requests, 8-core machine)

| Finding | Fix | Result |
|---|---|---|
| New DB connection per request | Reuse one connection per worker | 109 to 166 req/s |
| Health checks timed out under load | Longer probe timeouts | No failed requests in 3 minutes |
| 48 to 58% of CPU periods throttled | Removed CPU limit | 95th percentile 1810 to 1429 ms |
| Suspected thread contention | One maths thread per worker | 89 to 101 req/s |

The connection test used 1,000 requests. The last two comparisons ran for 180 seconds, so don't compare their throughput with the first.