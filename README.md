# Swasthya CKD Portal — Explainable AI Clinical Screening Platform

An end-to-end, production-deployed **Chronic Kidney Disease (CKD) Screening & Clinical Decision Support System** built with a **React + Tailwind** hospital portal, **Node.js / Express + MongoDB** backend, a modular **Python FastAPI + SHAP** machine learning pipeline, and **Groq (`openai/gpt-oss-20b`)** AI clinical guidance.

**Live Application:** [ckd-prediction-ten.vercel.app](https://ckd-prediction-ten.vercel.app)  
**Backend API:** [ckd-backend-gxlu.onrender.com](https://ckd-backend-gxlu.onrender.com)  
**ML Microservice:** [ckd-ml-api.onrender.com](https://ckd-ml-api.onrender.com)

---

## Architecture

```text
┌───────────────────────────┐      REST / JWT       ┌────────────────────────────────┐
│  React 19 + Vite Portal   │ ────────────────────▶ │  Express 5 + Mongoose API      │
│  (Vercel)                 │                       │  (Render + MongoDB Atlas)      │
│  • Hospital Intake UI     │ ◀──────────────────── │  • Auth & Role Access          │
│  • SHAP Charts & Gauge    │                       │  • Groq AI (Chat & Diet Plan)  │
│  • PDF Export & Trends    │                       │  • Nodemailer High-Risk Alerts │
└───────────────────────────┘                       └───────────────┬────────────────┘
                                                                    │ JSON / Retries
                                                                    ▼
                                                    ┌────────────────────────────────┐
                                                    │  FastAPI ML Service (Render)   │
                                                    │  • Modular Training Pipeline   │
                                                    │  • Pickled Models & Scaler     │
                                                    │  • TreeSHAP Explainability     │
                                                    └────────────────────────────────┘
```

---

## Key Features

- **Role-Based Clinical Portal:** Separate **Doctor** and **Patient** workflows with JWT authentication and bcrypt password hashing.
- **18-Feature Non-Leakage Screening:** Drops post-diagnosis target-leakage flags (`htn`, `dm`, `cad`, `appet`, `pe`, `ane`) and predicts CKD risk across 5 trained ML models (`RF`, `XGBoost`, `Logistic Regression`, `SVM`, `Decision Tree`).
- **Explainable AI (SHAP) & Risk Gauge:** Visualizes top positive/negative clinical risk drivers alongside a semicircle risk gauge meter.
- **EMR History, Trends & PDF Reports:** Persists patient screenings and AI diet plans in MongoDB Atlas, tracks longitudinal patient risk trends, and exports printable PDF reports (`jsPDF`).
- **AI Dietitian & Guardrailed Nephrology Chatbot:** Powered by **Groq (`openai/gpt-oss-20b`)** with bilingual **English / Hindi** support, quick-prompt chips, and strict CKD-only topic guardrails.
- **Automated High-Risk Email Alerts:** Optional SMTP alert (`nodemailer`) when a high-risk CKD prediction is detected.

---

## Industry-Standard ML Pipeline (`ml-api/`)

The ML service follows a modular production structure with structured logging, custom exception handling, schema validation, and `.pkl` artifact serialization:

```text
ml-api/
├── train.py                          # End-to-end training entrypoint
├── main.py                           # FastAPI inference server
├── src/
│   ├── logger.py                     # Structured file + console logging
│   ├── exception.py                  # Custom CKDException with file/line trace
│   ├── utils.py                      # Pickle save_object / load_object helpers
│   ├── components/
│   │   ├── data_ingestion.py         # Stratified 80/20 train/test split
│   │   ├── data_validation.py        # Schema & target validation report
│   │   ├── data_transformation.py    # ColumnTransformer -> preprocessor.pkl
│   │   └── model_trainer.py          # Trains 5 models -> *.pkl + metrics.json
│   └── pipeline/
│       ├── train_pipeline.py         # Orchestrates full training workflow
│       └── predict_pipeline.py       # Loads pickled artifacts & SHAP explainers
└── artifacts/                        # Pickled models, preprocessor.pkl & metrics.json
```

### Model Evaluation Results (Held-out Test Set, n = 80)

| Model | Key | Accuracy | F1 Score | ROC-AUC |
|-------|-----|----------|----------|---------|
| **Support Vector Machine (Best)** | `svm` | **1.0000** | **1.0000** | **1.0000** |
| Logistic Regression | `lr` | 0.9875 | 0.9901 | 1.0000 |
| Random Forest | `rf` | 0.9750 | 0.9804 | 0.9993 |
| XGBoost | `xgb` | 0.9750 | 0.9804 | 0.9993 |
| Decision Tree | `dt` | 0.9750 | 0.9804 | 0.9667 |

---

## Tech Stack

- **Frontend:** React 19, Vite, Tailwind CSS v4, Recharts, jsPDF, Lucide Icons
- **Backend:** Node.js, Express 5, MongoDB Atlas (Mongoose 9), JWT, bcryptjs, Groq SDK, Nodemailer
- **ML & XAI:** Python, FastAPI, scikit-learn, XGBoost, SHAP, Pandas, NumPy
- **Deployment:** Vercel (Frontend), Render (Backend & ML API), MongoDB Atlas

---

## Local Setup

```bash
# 1. Train ML artifacts & start FastAPI service (port 8000)
cd ml-api
pip install -r requirements.txt
python train.py
uvicorn main:app --host 0.0.0.0 --port 8000

# 2. Configure backend/.env (from backend/.env.example) & start API (port 5000)
cd backend
npm install
npm start

# 3. Configure frontend/.env (VITE_API_URL=http://localhost:5000) & start UI (port 5173)
cd frontend
npm install
npm run dev
```
