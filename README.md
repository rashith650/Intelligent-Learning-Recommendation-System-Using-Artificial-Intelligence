# EduPulse AI — Intelligent Learning Recommendation System Using Artificial Intelligence

A complete, full-stack **Final Year Project** web application built with **FastAPI**, **scikit-learn**, **NumPy**, **SQLite**, and a modern zero-CDN SPA frontend with native SVG visualizations.

## Key Features
- **Hybrid AI Recommendation Engine** combining 5 explainable signals:
  1. **Content-Based Filtering** — Bi-gram TF-IDF vectorization + Cosine Similarity (`scikit-learn`)
  2. **Collaborative Filtering** — User-User Cosine KNN similarity with co-rating shrinkage
  3. **Skill-Gap Targeting** — Dynamic competency gap scoring against target career track
  4. **Difficulty & Prerequisite Readiness Fit** — Respects completed prerequisites
  5. **Learning Style Match** — Aligns course format (`Visual`, `Hands-On`, `Reading`, `Mixed`)
- **Live Interactive Hybrid Weight Controls** — Tune algorithm weights with sliders and watch recommendations re-rank in real time
- **Explainable AI (XAI) Breakdown** — Every recommendation explains *why* it was chosen with exact sub-score bars
- **Diagnostic & Adaptive Quiz (BKT)** — Updates skill mastery probabilities via Bayesian Knowledge Tracing and refreshes recommendations instantly
- **Prerequisite-Aware Learning Roadmap** — Topological week-by-week career schedule paced by weekly study hours
- **Course Catalog & My Learning** — 42 curated courses across 6 domains with enroll, bookmark, complete, and 1–5 star ratings (feeds live back into Collaborative Filtering)
- **Grounded Offline AI Study Advisor** — Zero-API-key intelligent chatbot grounded in your live mastery profile, roadmap, and TF-IDF catalog search
- **Model Evaluation & Viva Lab** — Live offline holdout benchmark comparing *Popularity Baseline*, *Content-Based*, *Collaborative Filtering*, and *Hybrid AI Ensemble* (`Precision@K`, `Recall@K`, `F1@K`, `NDCG@K`, `Hit Rate@K`, `Catalog Coverage`), plus **K-Means + PCA Learner Clustering** and **Domain Similarity Heatmap**
- **Built-in Printable Project Report** — Ready-to-print academic documentation with live evaluation results (`Print / Save as PDF`)
- **Interactive OpenAPI / Swagger Docs** — Automatically available at `/docs`

## Demo Accounts
All pre-seeded demo student accounts use password: `demo` (and can also be switched with one click inside the app):
- `aarav@edupulse.edu` — Aspiring ML Engineer (Beginner, Hands-On)
- `priya@edupulse.edu` — Full-Stack Developer (Intermediate, Visual)
- `rohan@edupulse.edu` — Cyber & Cloud Explorer (Intermediate, Mixed)

## How to Run
Double-click `start.bat` on Windows, **or** run:

```powershell
cd C:\Users\admin\.gemini\antigravity\scratch\intelligent-learning-recommendation-system
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

Then open:
- **Web App:** http://127.0.0.1:8000
- **API Docs (Swagger):** http://127.0.0.1:8000/docs

## Project Structure
```text
intelligent-learning-recommendation-system/
├── backend/
│   ├── __init__.py
│   ├── app.py           # FastAPI REST API + static file server
│   ├── database.py      # SQLite schema, PBKDF2 auth, BKT mastery updater
│   ├── recommender.py   # Hybrid AI engine, K-Means PCA, holdout eval, advisor
│   └── seed_data.py     # 42 courses, 5 tracks, 30 quiz Qs, synthetic learners
├── static/
│   ├── index.html       # Responsive multi-view SPA shell
│   ├── styles.css       # Design system + print report CSS
│   ├── charts.js        # Zero-dependency native SVG chart library
│   └── app.js           # Full frontend interactivity & views
├── requirements.txt
├── start.bat            # One-click Windows launcher
└── README.md
```
