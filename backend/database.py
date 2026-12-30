"""
SQLite persistence layer for EduPulse AI.
Manages users, courses, interactions (enrollments, completions, bookmarks, ratings),
skill mastery probabilities, quiz attempts, and learning activity logs.
"""

import hashlib
import json
import os
import secrets
import sqlite3
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from backend.seed_data import (
    CAREER_TRACKS,
    COURSES,
    DEMO_USERS,
    QUIZ_QUESTIONS,
    generate_synthetic_learners,
)

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "edupulse.db")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def hash_password(password: str, salt: Optional[str] = None) -> str:
    salt = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return f"{salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    if "$" not in stored_hash:
        return False
    salt, expected = stored_hash.split("$", 1)
    actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000).hex()
    return secrets.compare_digest(actual, expected)


def init_db(force_reseed: bool = False) -> None:
    if force_reseed and os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = get_conn()
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'student',
            persona TEXT DEFAULT 'Learner',
            target_track TEXT DEFAULT 'ml_engineer',
            level TEXT DEFAULT 'Beginner',
            learning_style TEXT DEFAULT 'Hands-On',
            weekly_hours INTEGER DEFAULT 8,
            interests_json TEXT DEFAULT '[]',
            bio TEXT DEFAULT '',
            streak_days INTEGER DEFAULT 1,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS courses (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            domain TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            format TEXT NOT NULL,
            duration_hours INTEGER NOT NULL,
            rating REAL NOT NULL,
            provider TEXT NOT NULL,
            skills_json TEXT NOT NULL,
            prerequisites_json TEXT NOT NULL,
            tags_json TEXT NOT NULL,
            description TEXT NOT NULL,
            modules_json TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS interactions (
            user_id TEXT NOT NULL,
            course_id TEXT NOT NULL,
            enrolled INTEGER NOT NULL DEFAULT 0,
            completed INTEGER NOT NULL DEFAULT 0,
            bookmarked INTEGER NOT NULL DEFAULT 0,
            progress INTEGER NOT NULL DEFAULT 0,
            rating REAL,
            updated_at TEXT NOT NULL,
            PRIMARY KEY (user_id, course_id),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS skill_mastery (
            user_id TEXT NOT NULL,
            skill TEXT NOT NULL,
            mastery REAL NOT NULL,
            attempts INTEGER NOT NULL DEFAULT 0,
            correct INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL,
            PRIMARY KEY (user_id, skill),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS quiz_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            domain TEXT NOT NULL,
            total_questions INTEGER NOT NULL,
            correct_answers INTEGER NOT NULL,
            score_pct REAL NOT NULL,
            details_json TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            action TEXT NOT NULL,
            label TEXT NOT NULL,
            hours REAL NOT NULL DEFAULT 0.5,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        """
    )

    existing_courses = cur.execute("SELECT COUNT(*) FROM courses").fetchone()[0]
    if existing_courses == 0:
        for c in COURSES:
            cur.execute(
                """
                INSERT INTO courses (
                    id, title, domain, difficulty, format, duration_hours, rating,
                    provider, skills_json, prerequisites_json, tags_json, description, modules_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    c["id"], c["title"], c["domain"], c["difficulty"], c["format"],
                    c["duration_hours"], c["rating"], c["provider"],
                    json.dumps(c["skills"]), json.dumps(c["prerequisites"]),
                    json.dumps(c["tags"]), c["description"], json.dumps(c["modules"]),
                ),
            )

    existing_users = cur.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if existing_users == 0:
        now = datetime.now()
        # Seed demo users
        for u in DEMO_USERS:
            _insert_seeded_user(cur, u, now)
        # Seed synthetic learners
        for su in generate_synthetic_learners(seed=42, count=32):
            _insert_seeded_user(cur, su, now)

    conn.commit()
    conn.close()


def _insert_seeded_user(cur: sqlite3.Cursor, u: Dict[str, Any], now: datetime) -> None:
    cur.execute(
        """
        INSERT OR IGNORE INTO users (
            id, name, email, password_hash, role, persona, target_track, level,
            learning_style, weekly_hours, interests_json, bio, streak_days, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            u["id"], u["name"], u["email"], hash_password(u["password"]),
            u.get("role", "student"), u.get("persona", "Learner"),
            u.get("target_track", "ml_engineer"), u.get("level", "Beginner"),
            u.get("learning_style", "Hands-On"), u.get("weekly_hours", 8),
            json.dumps(u.get("interests", [])), u.get("bio", ""),
            u.get("streak_days", 1), now.isoformat(),
        ),
    )

    completed_set = set(u.get("completed", []))
    enrolled_set = set(u.get("enrolled", []))
    bookmarked_set = set(u.get("bookmarked", []))
    ratings = u.get("ratings", {})
    all_cids = completed_set | enrolled_set | bookmarked_set | set(ratings.keys())

    for cid in all_cids:
        is_comp = 1 if cid in completed_set else 0
        is_enr = 1 if (cid in enrolled_set or is_comp) else 0
        is_bm = 1 if cid in bookmarked_set else 0
        progress = 100 if is_comp else (45 if is_enr else 0)
        rating = ratings.get(cid)
        cur.execute(
            """
            INSERT OR IGNORE INTO interactions (
                user_id, course_id, enrolled, completed, bookmarked, progress, rating, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (u["id"], cid, is_enr, is_comp, is_bm, progress, rating, now.isoformat()),
        )

    for skill, val in u.get("initial_skills", {}).items():
        cur.execute(
            """
            INSERT OR IGNORE INTO skill_mastery (user_id, skill, mastery, attempts, correct, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (u["id"], skill, float(val), 4, int(round(val * 4)), now.isoformat()),
        )

    # Seed realistic 7-day activity logs for demo users
    if u.get("role") == "student":
        sample_hours = [1.2, 0.8, 1.5, 2.0, 1.1, 1.8, 1.4]
        actions = [
            ("lesson", "Completed module quiz"),
            ("study", "Reviewed core concepts"),
            ("practice", "Solved hands-on lab"),
            ("quiz", "Diagnostic assessment"),
            ("study", "Watched visual walkthrough"),
            ("lesson", "Finished course checkpoint"),
            ("practice", "Updated learning roadmap"),
        ]
        for idx, hrs in enumerate(sample_hours):
            ts = (now - timedelta(days=6 - idx)).isoformat()
            act, lbl = actions[idx % len(actions)]
            cur.execute(
                "INSERT INTO activity_logs (user_id, action, label, hours, created_at) VALUES (?, ?, ?, ?, ?)",
                (u["id"], act, lbl, hrs, ts),
            )
        # Initial quiz attempt so dashboard chart feels rich immediately
        cur.execute(
            """
            INSERT INTO quiz_attempts (user_id, domain, total_questions, correct_answers, score_pct, details_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                u["id"],
                "Baseline Diagnostic",
                6,
                4 if u["id"] == "USR-DEMO-1" else 5,
                66.7 if u["id"] == "USR-DEMO-1" else 83.3,
                json.dumps([]),
                (now - timedelta(days=3)).isoformat(),
            ),
        )


def row_to_course(row: sqlite3.Row) -> Dict[str, Any]:
    return {
        "id": row["id"],
        "title": row["title"],
        "domain": row["domain"],
        "difficulty": row["difficulty"],
        "format": row["format"],
        "duration_hours": row["duration_hours"],
        "rating": row["rating"],
        "provider": row["provider"],
        "skills": json.loads(row["skills_json"]),
        "prerequisites": json.loads(row["prerequisites_json"]),
        "tags": json.loads(row["tags_json"]),
        "description": row["description"],
        "modules": json.loads(row["modules_json"]),
    }


def row_to_user(row: sqlite3.Row, include_private: bool = False) -> Dict[str, Any]:
    data = {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"],
        "role": row["role"],
        "persona": row["persona"],
        "target_track": row["target_track"],
        "level": row["level"],
        "learning_style": row["learning_style"],
        "weekly_hours": row["weekly_hours"],
        "interests": json.loads(row["interests_json"]),
        "bio": row["bio"],
        "streak_days": row["streak_days"],
        "created_at": row["created_at"],
    }
    if include_private:
        data["password_hash"] = row["password_hash"]
    return data


def get_all_courses() -> List[Dict[str, Any]]:
    conn = get_conn()
    rows = conn.execute("SELECT * FROM courses ORDER BY id").fetchall()
    conn.close()
    return [row_to_course(r) for r in rows]


def get_course(course_id: str) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    row = conn.execute("SELECT * FROM courses WHERE id = ?", (course_id,)).fetchone()
    conn.close()
    return row_to_course(row) if row else None


def get_user(user_id: str) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return row_to_user(row) if row else None


def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE LOWER(email) = LOWER(?)", (email,)).fetchone()
    conn.close()
    return row_to_user(row, include_private=True) if row else None


def list_all_users(include_synthetic: bool = True) -> List[Dict[str, Any]]:
    conn = get_conn()
    if include_synthetic:
        rows = conn.execute("SELECT * FROM users ORDER BY role, id").fetchall()
    else:
        rows = conn.execute("SELECT * FROM users WHERE role != 'synthetic' ORDER BY created_at DESC").fetchall()
    conn.close()
    return [row_to_user(r) for r in rows]


def create_user(
    name: str,
    email: str,
    password: str,
    target_track: str = "ml_engineer",
    level: str = "Beginner",
    learning_style: str = "Hands-On",
    weekly_hours: int = 8,
    interests: Optional[List[str]] = None,
) -> Dict[str, Any]:
    uid = f"USR-{secrets.token_hex(4).upper()}"
    now = datetime.now().isoformat()
    track_obj = next((t for t in CAREER_TRACKS if t["id"] == target_track), CAREER_TRACKS[0])
    interests = interests or [track_obj["domain"]]

    conn = get_conn()
    conn.execute(
        """
        INSERT INTO users (
            id, name, email, password_hash, role, persona, target_track, level,
            learning_style, weekly_hours, interests_json, bio, streak_days, created_at
        ) VALUES (?, ?, ?, ?, 'student', ?, ?, ?, ?, ?, ?, ?, 1, ?)
        """,
        (
            uid, name.strip(), email.strip().lower(), hash_password(password),
            f"Aspiring {track_obj['title']}", target_track, level, learning_style,
            int(weekly_hours), json.dumps(interests),
            f"Personalized learner pursuing {track_obj['title']}.", now,
        ),
    )

    # Initialize modest baseline mastery for track skills
    base = 0.25 if level == "Beginner" else (0.50 if level == "Intermediate" else 0.70)
    for sk in track_obj["target_skills"]:
        conn.execute(
            """
            INSERT OR IGNORE INTO skill_mastery (user_id, skill, mastery, attempts, correct, updated_at)
            VALUES (?, ?, ?, 0, 0, ?)
            """,
            (uid, sk, base, now),
        )
    conn.execute(
        "INSERT INTO activity_logs (user_id, action, label, hours, created_at) VALUES (?, 'profile', 'Joined EduPulse AI', 0.5, ?)",
        (uid, now),
    )
    conn.commit()
    conn.close()
    return get_user(uid)


def update_user_profile(user_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    allowed = ["name", "target_track", "level", "learning_style", "weekly_hours", "interests", "bio", "persona"]
    fields = []
    values = []
    for k in allowed:
        if k in updates and updates[k] is not None:
            if k == "interests":
                fields.append("interests_json = ?")
                values.append(json.dumps(updates[k]))
            else:
                fields.append(f"{k} = ?")
                values.append(updates[k])
    if not fields:
        return get_user(user_id)
    values.append(user_id)
    conn = get_conn()
    conn.execute(f"UPDATE users SET {', '.join(fields)} WHERE id = ?", values)
    conn.commit()
    conn.close()
    return get_user(user_id)


def get_user_interactions(user_id: str) -> Dict[str, Dict[str, Any]]:
    conn = get_conn()
    rows = conn.execute("SELECT * FROM interactions WHERE user_id = ?", (user_id,)).fetchall()
    conn.close()
    return {
        r["course_id"]: {
            "user_id": r["user_id"],
            "course_id": r["course_id"],
            "enrolled": bool(r["enrolled"]),
            "completed": bool(r["completed"]),
            "bookmarked": bool(r["bookmarked"]),
            "progress": r["progress"],
            "rating": r["rating"],
            "updated_at": r["updated_at"],
        }
        for r in rows
    }


def get_all_interactions() -> List[Dict[str, Any]]:
    conn = get_conn()
    rows = conn.execute("SELECT * FROM interactions").fetchall()
    conn.close()
    return [
        {
            "user_id": r["user_id"],
            "course_id": r["course_id"],
            "enrolled": bool(r["enrolled"]),
            "completed": bool(r["completed"]),
            "bookmarked": bool(r["bookmarked"]),
            "progress": r["progress"],
            "rating": r["rating"],
        }
        for r in rows
    ]


def upsert_interaction(
    user_id: str,
    course_id: str,
    enrolled: Optional[bool] = None,
    completed: Optional[bool] = None,
    bookmarked: Optional[bool] = None,
    progress: Optional[int] = None,
    rating: Optional[float] = None,
) -> Dict[str, Any]:
    now = datetime.now().isoformat()
    conn = get_conn()
    existing = conn.execute(
        "SELECT * FROM interactions WHERE user_id = ? AND course_id = ?",
        (user_id, course_id),
    ).fetchone()

    cur_enr = int(existing["enrolled"]) if existing else 0
    cur_comp = int(existing["completed"]) if existing else 0
    cur_bm = int(existing["bookmarked"]) if existing else 0
    cur_prog = int(existing["progress"]) if existing else 0
    cur_rat = existing["rating"] if existing else None

    if enrolled is not None:
        cur_enr = 1 if enrolled else 0
    if completed is not None:
        cur_comp = 1 if completed else 0
        if cur_comp == 1:
            cur_enr = 1
            cur_prog = 100
    if bookmarked is not None:
        cur_bm = 1 if bookmarked else 0
    if progress is not None:
        cur_prog = max(0, min(100, int(progress)))
        if cur_prog == 100:
            cur_comp = 1
            cur_enr = 1
    if rating is not None:
        cur_rat = max(1.0, min(5.0, float(rating)))

    conn.execute(
        """
        INSERT INTO interactions (user_id, course_id, enrolled, completed, bookmarked, progress, rating, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(user_id, course_id) DO UPDATE SET
            enrolled = excluded.enrolled,
            completed = excluded.completed,
            bookmarked = excluded.bookmarked,
            progress = excluded.progress,
            rating = excluded.rating,
            updated_at = excluded.updated_at
        """,
        (user_id, course_id, cur_enr, cur_comp, cur_bm, cur_prog, cur_rat, now),
    )

    # Log meaningful activity & boost skills on course completion
    course = conn.execute("SELECT title, skills_json FROM courses WHERE id = ?", (course_id,)).fetchone()
    if course:
        title = course["title"]
        if completed is True and (not existing or existing["completed"] == 0):
            conn.execute(
                "INSERT INTO activity_logs (user_id, action, label, hours, created_at) VALUES (?, 'complete', ?, 2.0, ?)",
                (user_id, f"Completed {title}", now),
            )
            for sk in json.loads(course["skills_json"]):
                row_s = conn.execute(
                    "SELECT mastery, attempts, correct FROM skill_mastery WHERE user_id = ? AND skill = ?",
                    (user_id, sk),
                ).fetchone()
                old_m = row_s["mastery"] if row_s else 0.2
                new_m = round(min(0.98, old_m + 0.22 * (1.0 - old_m) + 0.08), 3)
                conn.execute(
                    """
                    INSERT INTO skill_mastery (user_id, skill, mastery, attempts, correct, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(user_id, skill) DO UPDATE SET
                        mastery = excluded.mastery,
                        attempts = excluded.attempts,
                        correct = excluded.correct,
                        updated_at = excluded.updated_at
                    """,
                    (user_id, sk, new_m, (row_s["attempts"] if row_s else 0) + 1, (row_s["correct"] if row_s else 0) + 1, now),
                )
        elif enrolled is True and (not existing or existing["enrolled"] == 0):
            conn.execute(
                "INSERT INTO activity_logs (user_id, action, label, hours, created_at) VALUES (?, 'enroll', ?, 0.5, ?)",
                (user_id, f"Enrolled in {title}", now),
            )
        elif rating is not None:
            conn.execute(
                "INSERT INTO activity_logs (user_id, action, label, hours, created_at) VALUES (?, 'rate', ?, 0.2, ?)",
                (user_id, f"Rated {title} ({cur_rat:.0f}/5)", now),
            )

    conn.commit()
    conn.close()
    return {
        "user_id": user_id,
        "course_id": course_id,
        "enrolled": bool(cur_enr),
        "completed": bool(cur_comp),
        "bookmarked": bool(cur_bm),
        "progress": cur_prog,
        "rating": cur_rat,
    }


def get_user_skills(user_id: str) -> Dict[str, float]:
    conn = get_conn()
    rows = conn.execute("SELECT skill, mastery FROM skill_mastery WHERE user_id = ? ORDER BY mastery DESC", (user_id,)).fetchall()
    conn.close()
    return {r["skill"]: round(float(r["mastery"]), 3) for r in rows}


def update_skill_bkt(user_id: str, skill: str, is_correct: bool) -> float:
    """
    Bayesian Knowledge Tracing (BKT)-inspired posterior update:
    P(L_t | obs) updates prior skill mastery p(L_{t-1}) with slip (0.10),
    guess (0.22), and learning transition probability p(T) = 0.18.
    """
    p_slip = 0.10
    p_guess = 0.22
    p_transit = 0.18

    conn = get_conn()
    row = conn.execute(
        "SELECT mastery, attempts, correct FROM skill_mastery WHERE user_id = ? AND skill = ?",
        (user_id, skill),
    ).fetchone()
    p_l = float(row["mastery"]) if row else 0.30
    attempts = int(row["attempts"]) if row else 0
    correct_cnt = int(row["correct"]) if row else 0

    if is_correct:
        num = p_l * (1.0 - p_slip)
        den = num + (1.0 - p_l) * p_guess
    else:
        num = p_l * p_slip
        den = num + (1.0 - p_l) * (1.0 - p_guess)

    posterior = num / den if den > 0 else p_l
    updated = posterior + (1.0 - posterior) * p_transit
    updated = round(max(0.05, min(0.99, updated)), 3)

    now = datetime.now().isoformat()
    conn.execute(
        """
        INSERT INTO skill_mastery (user_id, skill, mastery, attempts, correct, updated_at)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(user_id, skill) DO UPDATE SET
            mastery = excluded.mastery,
            attempts = excluded.attempts,
            correct = excluded.correct,
            updated_at = excluded.updated_at
        """,
        (user_id, skill, updated, attempts + 1, correct_cnt + (1 if is_correct else 0), now),
    )
    conn.commit()
    conn.close()
    return updated


def record_quiz_attempt(
    user_id: str, domain: str, total: int, correct: int, details: List[Dict[str, Any]]
) -> Dict[str, Any]:
    score_pct = round((correct / total * 100.0) if total else 0.0, 1)
    now = datetime.now().isoformat()
    conn = get_conn()
    cur = conn.execute(
        """
        INSERT INTO quiz_attempts (user_id, domain, total_questions, correct_answers, score_pct, details_json, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (user_id, domain, total, correct, score_pct, json.dumps(details), now),
    )
    conn.execute(
        "INSERT INTO activity_logs (user_id, action, label, hours, created_at) VALUES (?, 'quiz', ?, 0.6, ?)",
        (user_id, f"Completed {domain} quiz ({score_pct:.0f}%)", now),
    )
    conn.commit()
    attempt_id = cur.lastrowid
    conn.close()
    return {
        "id": attempt_id,
        "domain": domain,
        "total_questions": total,
        "correct_answers": correct,
        "score_pct": score_pct,
        "created_at": now,
    }


def get_quiz_history(user_id: str) -> List[Dict[str, Any]]:
    conn = get_conn()
    rows = conn.execute(
        "SELECT id, domain, total_questions, correct_answers, score_pct, created_at FROM quiz_attempts WHERE user_id = ? ORDER BY created_at DESC LIMIT 12",
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_activity_summary(user_id: str) -> Dict[str, Any]:
    conn = get_conn()
    logs = conn.execute(
        "SELECT action, label, hours, created_at FROM activity_logs WHERE user_id = ? ORDER BY created_at DESC LIMIT 12",
        (user_id,),
    ).fetchall()

    # Build 7-day rolling hours series
    today = datetime.now().date()
    day_buckets = {(today - timedelta(days=i)).isoformat(): 0.0 for i in range(6, -1, -1)}
    all_recent = conn.execute(
        "SELECT hours, created_at FROM activity_logs WHERE user_id = ?",
        (user_id,),
    ).fetchall()
    conn.close()

    for r in all_recent:
        day_key = r["created_at"][:10]
        if day_key in day_buckets:
            day_buckets[day_key] = round(day_buckets[day_key] + float(r["hours"]), 2)

    weekly_series = [
        {"date": k, "label": datetime.fromisoformat(k).strftime("%a"), "hours": v}
        for k, v in day_buckets.items()
    ]
    return {
        "recent_logs": [dict(r) for r in logs],
        "weekly_series": weekly_series,
        "weekly_total_hours": round(sum(x["hours"] for x in weekly_series), 1),
    }


def get_quiz_questions(domain: Optional[str] = None) -> List[Dict[str, Any]]:
    if not domain or domain == "All" or domain == "Adaptive Mix":
        return QUIZ_QUESTIONS
    return [q for q in QUIZ_QUESTIONS if q["domain"] == domain]
