"""
FastAPI REST API & Static File Server for EduPulse AI —
Intelligent Learning Recommendation System Using Artificial Intelligence.

Interactive OpenAPI / Swagger Docs available at: http://127.0.0.1:8000/docs
"""

import os
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend import database as db
from backend import recommender as rec
from backend.seed_data import CAREER_TRACKS, DIFFICULTY_LEVELS, DOMAINS, LEARNING_STYLES, QUIZ_QUESTIONS

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_DIR = os.path.join(BASE_DIR, "static")

app = FastAPI(
    title="EduPulse AI — Intelligent Learning Recommendation System",
    description=(
        "Hybrid AI Learning Recommendation API combining TF-IDF Content-Based Filtering, "
        "User-User Collaborative Filtering, Bayesian Knowledge Tracing (BKT), K-Means "
        "Learner Clustering, and Explainable AI (XAI) ranking."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize and seed SQLite DB on startup
db.init_db()


# ---------- Request Schemas ----------
class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=80)
    email: str = Field(..., min_length=4, max_length=120)
    password: str = Field(..., min_length=3, max_length=120)
    target_track: str = "ml_engineer"
    level: str = "Beginner"
    learning_style: str = "Hands-On"
    weekly_hours: int = Field(8, ge=2, le=45)
    interests: List[str] = []


class LoginRequest(BaseModel):
    email: str
    password: str


class ProfileUpdateRequest(BaseModel):
    name: Optional[str] = None
    target_track: Optional[str] = None
    level: Optional[str] = None
    learning_style: Optional[str] = None
    weekly_hours: Optional[int] = Field(None, ge=2, le=45)
    interests: Optional[List[str]] = None
    bio: Optional[str] = None


class InteractionRequest(BaseModel):
    user_id: str
    course_id: str
    enrolled: Optional[bool] = None
    completed: Optional[bool] = None
    bookmarked: Optional[bool] = None
    progress: Optional[int] = Field(None, ge=0, le=100)
    rating: Optional[float] = Field(None, ge=1.0, le=5.0)


class QuizSubmitRequest(BaseModel):
    user_id: str
    domain: str = "Adaptive Mix"
    answers: Dict[str, int]  # {question_id: selected_option_index}


class AdvisorRequest(BaseModel):
    user_id: str
    question: str


# ---------- Meta & Health ----------
@app.get("/api/health")
def health():
    courses = db.get_all_courses()
    users = db.list_all_users(include_synthetic=True)
    return {
        "status": "ok",
        "project": "EduPulse AI — Intelligent Learning Recommendation System",
        "courses": len(courses),
        "users": len(users),
    }


@app.get("/api/meta")
def get_meta():
    return {
        "domains": DOMAINS,
        "career_tracks": CAREER_TRACKS,
        "learning_styles": LEARNING_STYLES,
        "difficulty_levels": DIFFICULTY_LEVELS,
        "default_weights": rec.DEFAULT_WEIGHTS,
        "quiz_domains": ["Adaptive Mix"] + DOMAINS,
    }


# ---------- Users & Authentication ----------
@app.get("/api/users")
def list_demo_and_student_users():
    return {"users": db.list_all_users(include_synthetic=False)}


@app.post("/api/auth/register")
def register_user(req: RegisterRequest):
    existing = db.get_user_by_email(req.email)
    if existing:
        raise HTTPException(status_code=400, detail="An account with this email already exists.")
    user = db.create_user(
        name=req.name,
        email=req.email,
        password=req.password,
        target_track=req.target_track,
        level=req.level,
        learning_style=req.learning_style,
        weekly_hours=req.weekly_hours,
        interests=req.interests,
    )
    return {"user": user}


@app.post("/api/auth/login")
def login_user(req: LoginRequest):
    record = db.get_user_by_email(req.email)
    if not record or not db.verify_password(req.password, record["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    record.pop("password_hash", None)
    return {"user": record}


@app.get("/api/users/{user_id}/dashboard")
def get_user_dashboard(user_id: str):
    user = db.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    interactions = db.get_user_interactions(user_id)
    skills = db.get_user_skills(user_id)
    quiz_history = db.get_quiz_history(user_id)
    activity = db.get_activity_summary(user_id)
    roadmap = rec.get_learning_roadmap(user_id)
    recs = rec.get_recommendations(user_id, limit=6)

    completed_cnt = sum(1 for it in interactions.values() if it["completed"])
    enrolled_cnt = sum(1 for it in interactions.values() if it["enrolled"] and not it["completed"])
    bookmarked_cnt = sum(1 for it in interactions.values() if it["bookmarked"])
    avg_mastery = round((sum(skills.values()) / max(len(skills), 1)) * 100, 1) if skills else 0.0
    avg_quiz = round(sum(q["score_pct"] for q in quiz_history) / max(len(quiz_history), 1), 1) if quiz_history else 0.0

    # Domain-level mastery rollup for radar chart
    courses = db.get_all_courses()
    domain_mastery = []
    for dom in DOMAINS:
        dom_skills = {sk for c in courses if c["domain"] == dom for sk in c["skills"]}
        vals = [skills[sk] for sk in dom_skills if sk in skills]
        score = round((sum(vals) / len(vals)) * 100, 1) if vals else 20.0
        domain_mastery.append(
            {
                "domain": dom,
                "short": (
                    dom.replace("Artificial Intelligence & ML", "AI & ML")
                    .replace("Data Science & Analytics", "Data Sci")
                    .replace("Web & Full-Stack Dev", "Web Dev")
                    .replace("Cloud & DevOps", "Cloud")
                    .replace("Cybersecurity", "Security")
                    .replace("Algorithms & Core CS", "Core CS")
                ),
                "mastery": score,
            }
        )

    weak_skills = [
        {"skill": sk, "mastery": round(val * 100, 1)}
        for sk, val in sorted(skills.items(), key=lambda x: x[1])[:5]
    ]
    strong_skills = [
        {"skill": sk, "mastery": round(val * 100, 1)}
        for sk, val in sorted(skills.items(), key=lambda x: x[1], reverse=True)[:5]
    ]

    return {
        "user": user,
        "stats": {
            "completed_courses": completed_cnt,
            "enrolled_courses": enrolled_cnt,
            "bookmarked_courses": bookmarked_cnt,
            "avg_mastery_pct": avg_mastery,
            "avg_quiz_pct": avg_quiz,
            "streak_days": user["streak_days"],
            "weekly_hours_logged": activity["weekly_total_hours"],
            "track_completion_pct": roadmap["completion_pct"],
        },
        "domain_mastery": domain_mastery,
        "weak_skills": weak_skills,
        "strong_skills": strong_skills,
        "skills": [{"skill": k, "mastery": round(v * 100, 1)} for k, v in skills.items()],
        "quiz_history": quiz_history,
        "activity": activity,
        "top_recommendations": recs["items"],
        "roadmap_summary": {
            "track_title": roadmap["track"]["title"],
            "completed_count": roadmap["completed_count"],
            "total_courses": roadmap["total_courses"],
            "completion_pct": roadmap["completion_pct"],
            "estimated_weeks": roadmap["estimated_weeks"],
        },
    }


@app.put("/api/users/{user_id}/profile")
def update_profile(user_id: str, req: ProfileUpdateRequest):
    user = db.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    updated = db.update_user_profile(user_id, req.model_dump(exclude_none=True))
    return {"user": updated}


# ---------- Recommendations & Courses ----------
@app.get("/api/recommendations")
def recommendations(
    user_id: str,
    w_content: Optional[float] = Query(None, ge=0, le=1),
    w_collab: Optional[float] = Query(None, ge=0, le=1),
    w_skill_gap: Optional[float] = Query(None, ge=0, le=1),
    w_difficulty: Optional[float] = Query(None, ge=0, le=1),
    w_style: Optional[float] = Query(None, ge=0, le=1),
    domain: Optional[str] = None,
    difficulty: Optional[str] = None,
    fmt: Optional[str] = None,
    search: Optional[str] = None,
    include_completed: bool = False,
    limit: int = Query(18, ge=1, le=50),
):
    weights = None
    if any(x is not None for x in [w_content, w_collab, w_skill_gap, w_difficulty, w_style]):
        weights = {
            "content": w_content if w_content is not None else rec.DEFAULT_WEIGHTS["content"],
            "collaborative": w_collab if w_collab is not None else rec.DEFAULT_WEIGHTS["collaborative"],
            "skill_gap": w_skill_gap if w_skill_gap is not None else rec.DEFAULT_WEIGHTS["skill_gap"],
            "difficulty": w_difficulty if w_difficulty is not None else rec.DEFAULT_WEIGHTS["difficulty"],
            "style": w_style if w_style is not None else rec.DEFAULT_WEIGHTS["style"],
        }
    return rec.get_recommendations(
        user_id=user_id,
        weights=weights,
        domain=domain,
        difficulty=difficulty,
        fmt=fmt,
        search=search,
        include_completed=include_completed,
        limit=limit,
    )


@app.get("/api/courses")
def list_courses(user_id: Optional[str] = None, domain: Optional[str] = None, difficulty: Optional[str] = None):
    courses = db.get_all_courses()
    interactions = db.get_user_interactions(user_id) if user_id else {}
    out = []
    for c in courses:
        if domain and domain != "All" and c["domain"] != domain:
            continue
        if difficulty and difficulty != "All" and c["difficulty"] != difficulty:
            continue
        it = interactions.get(c["id"], {})
        out.append(
            {
                **c,
                "user_state": {
                    "enrolled": bool(it.get("enrolled", False)),
                    "completed": bool(it.get("completed", False)),
                    "bookmarked": bool(it.get("bookmarked", False)),
                    "progress": int(it.get("progress", 0)),
                    "rating": it.get("rating"),
                },
            }
        )
    return {"courses": out}


@app.post("/api/interactions")
def save_interaction(req: InteractionRequest):
    if not db.get_user(req.user_id):
        raise HTTPException(status_code=404, detail="User not found.")
    if not db.get_course(req.course_id):
        raise HTTPException(status_code=404, detail="Course not found.")
    state = db.upsert_interaction(
        user_id=req.user_id,
        course_id=req.course_id,
        enrolled=req.enrolled,
        completed=req.completed,
        bookmarked=req.bookmarked,
        progress=req.progress,
        rating=req.rating,
    )
    return {"state": state}


# ---------- Learning Roadmap ----------
@app.get("/api/roadmap/{user_id}")
def roadmap(user_id: str):
    if not db.get_user(user_id):
        raise HTTPException(status_code=404, detail="User not found.")
    return rec.get_learning_roadmap(user_id)


# ---------- Diagnostic & Adaptive Quiz ----------
@app.get("/api/quiz/questions")
def get_quiz(domain: str = "Adaptive Mix", user_id: Optional[str] = None, count: int = Query(8, ge=3, le=20)):
    pool = db.get_quiz_questions(domain)
    if domain == "Adaptive Mix" and user_id:
        skills = db.get_user_skills(user_id)
        # Prioritize questions testing the learner's weaker skills
        pool = sorted(pool, key=lambda q: skills.get(q["skill"], 0.3))
    selected = pool[: min(count, len(pool))]
    # Omit answer keys before submission
    safe_qs = [
        {
            "id": q["id"],
            "domain": q["domain"],
            "skill": q["skill"],
            "difficulty": q["difficulty"],
            "question": q["question"],
            "options": q["options"],
        }
        for q in selected
    ]
    return {"domain": domain, "questions": safe_qs}


@app.post("/api/quiz/submit")
def submit_quiz(req: QuizSubmitRequest):
    if not db.get_user(req.user_id):
        raise HTTPException(status_code=404, detail="User not found.")
    q_map = {q["id"]: q for q in QUIZ_QUESTIONS}
    details = []
    correct_count = 0
    skill_updates = {}

    for qid, selected_idx in req.answers.items():
        q = q_map.get(qid)
        if not q:
            continue
        is_correct = int(selected_idx) == int(q["answer"])
        if is_correct:
            correct_count += 1
        old_m = db.get_user_skills(req.user_id).get(q["skill"], 0.30)
        new_m = db.update_skill_bkt(req.user_id, q["skill"], is_correct)
        skill_updates[q["skill"]] = {"before": round(old_m * 100, 1), "after": round(new_m * 100, 1)}
        details.append(
            {
                "id": qid,
                "question": q["question"],
                "skill": q["skill"],
                "selected": selected_idx,
                "correct_answer": q["answer"],
                "is_correct": is_correct,
                "explanation": q["explanation"],
            }
        )

    total = len(details)
    if total == 0:
        raise HTTPException(status_code=400, detail="No valid quiz answers submitted.")
    attempt = db.record_quiz_attempt(req.user_id, req.domain, total, correct_count, details)
    refreshed = rec.get_recommendations(req.user_id, limit=4)
    return {
        "attempt": attempt,
        "details": details,
        "skill_updates": skill_updates,
        "recommended_next": refreshed["items"],
    }


# ---------- Model Evaluation & Analytics (Viva Lab) ----------
@app.get("/api/analytics/evaluation")
def evaluation(k: int = Query(5, ge=3, le=10)):
    return rec.evaluate_models(k=k)


@app.get("/api/analytics/clusters")
def clusters(k: int = Query(4, ge=2, le=6)):
    return rec.compute_learner_clusters(n_clusters=k)


@app.get("/api/analytics/similarity-matrix")
def similarity_matrix():
    return rec.compute_domain_similarity_matrix()


# ---------- Grounded Offline AI Study Advisor ----------
@app.post("/api/advisor")
def advisor(req: AdvisorRequest):
    if not db.get_user(req.user_id):
        raise HTTPException(status_code=404, detail="User not found.")
    return rec.answer_study_advisor(req.user_id, req.question)


# ---------- Static Frontend ----------
if os.path.isdir(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def serve_index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))
