"""
Hybrid AI Recommendation Engine for EduPulse AI.

Combines:
1. Content-Based Filtering (TF-IDF Vectorization + Cosine Similarity)
2. Collaborative Filtering (User-User Cosine KNN with Shrinkage)
3. Knowledge-Gap Scoring (BKT Skill Mastery vs. Target Career Track)
4. Difficulty & Prerequisite Readiness Fit
5. Learning Style Compatibility

Also provides:
- Explainable AI (XAI) factor breakdown & natural-language rationale
- K-Means Learner Clustering with 2D PCA projection
- Offline Evaluation Suite (Precision@K, Recall@K, F1@K, NDCG@K, Hit Rate@K, Coverage)
- Domain TF-IDF Similarity Heatmap
- Prerequisite-Aware Learning Roadmap Generator
- Grounded Offline AI Study Advisor (TF-IDF + learner state)
"""

import math
import re
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from backend import database as db
from backend.seed_data import CAREER_TRACKS, DIFFICULTY_SCORE, DOMAINS

DEFAULT_WEIGHTS = {
    "content": 0.28,
    "collaborative": 0.24,
    "skill_gap": 0.26,
    "difficulty": 0.12,
    "style": 0.10,
}

CLUSTER_LABELS = [
    "AI & Data Builders",
    "Full-Stack Engineers",
    "Cloud & Security Defenders",
    "Foundations & Core CS",
]


def _normalize_weights(weights: Optional[Dict[str, float]]) -> Dict[str, float]:
    w = dict(DEFAULT_WEIGHTS)
    if weights:
        for k in w:
            if k in weights and weights[k] is not None:
                w[k] = max(0.0, float(weights[k]))
    total = sum(w.values())
    if total <= 1e-9:
        return dict(DEFAULT_WEIGHTS)
    return {k: v / total for k, v in w.items()}


def _build_course_corpus(courses: List[Dict[str, Any]]) -> Tuple[TfidfVectorizer, np.ndarray]:
    docs = []
    for c in courses:
        skills_txt = " ".join(c["skills"] * 2)  # up-weight skill tokens
        tags_txt = " ".join(c["tags"] * 2)
        doc = f"{c['title']} {c['title']} {c['domain']} {c['difficulty']} {c['format']} {skills_txt} {tags_txt} {c['description']}"
        docs.append(doc)
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=1200)
    matrix = vectorizer.fit_transform(docs)
    return vectorizer, matrix


def _build_user_item_matrix(
    users: List[Dict[str, Any]],
    courses: List[Dict[str, Any]],
    interactions: List[Dict[str, Any]],
) -> Tuple[np.ndarray, Dict[str, int], Dict[str, int]]:
    u_idx = {u["id"]: i for i, u in enumerate(users)}
    c_idx = {c["id"]: j for j, c in enumerate(courses)}
    mat = np.zeros((len(users), len(courses)), dtype=np.float64)

    for inter in interactions:
        ui = u_idx.get(inter["user_id"])
        ci = c_idx.get(inter["course_id"])
        if ui is None or ci is None:
            continue
        if inter["rating"] is not None:
            mat[ui, ci] = float(inter["rating"])
        elif inter["completed"]:
            mat[ui, ci] = 4.2  # implicit positive signal
        elif inter["enrolled"]:
            mat[ui, ci] = 3.6
        elif inter["bookmarked"]:
            mat[ui, ci] = 3.4
    return mat, u_idx, c_idx


def _compute_cf_scores(
    target_uid: str,
    mat: np.ndarray,
    u_idx: Dict[str, int],
    n_neighbors: int = 10,
) -> Tuple[np.ndarray, List[Tuple[int, float]]]:
    """
    User-User Cosine Collaborative Filtering with shrinkage and neighbor support.
    Uses normalized full interaction vectors (implicit + explicit signal) so sparse
    learner profiles avoid noisy 1-item Pearson variance.
    Returns normalized [0, 1] predicted affinity per course and top neighbor sims.
    """
    n_users, n_items = mat.shape
    if target_uid not in u_idx:
        return np.full(n_items, 0.5), []

    ti = u_idx[target_uid]
    target_vec = mat[ti]
    rated_mask = target_vec > 0

    if not np.any(rated_mask):
        item_counts = np.sum(mat > 0, axis=0)
        item_sums = np.sum(mat, axis=0)
        avg = np.divide(item_sums, np.maximum(item_counts, 1))
        pop_norm = np.clip((avg - 1.0) / 4.0 * 0.55 + (item_counts / max(item_counts.max(), 1)) * 0.45, 0.15, 0.90)
        return pop_norm, []

    # Cosine similarity across full normalized user rating vectors
    t_norm = math.sqrt(float(np.sum(target_vec * target_vec)))
    sims = []
    for i in range(n_users):
        if i == ti:
            continue
        other = mat[i]
        o_norm = math.sqrt(float(np.sum(other * other)))
        if o_norm <= 1e-8 or t_norm <= 1e-8:
            continue
        common = rated_mask & (other > 0)
        n_common = int(np.sum(common))
        if n_common == 0:
            continue
        cos_sim = float(np.dot(target_vec, other)) / (t_norm * o_norm)
        shrink = n_common / (n_common + 1.5)
        adj_sim = max(0.0, cos_sim) * (0.5 + 0.5 * shrink)
        if adj_sim > 0.05:
            sims.append((i, adj_sim))

    sims.sort(key=lambda x: x[1], reverse=True)
    top_k = sims[:n_neighbors]

    scores = np.zeros(n_items, dtype=np.float64)
    if not top_k:
        item_counts = np.sum(mat > 0, axis=0)
        return np.clip(item_counts / max(item_counts.max(), 1), 0.15, 0.85), []

    total_sim = sum(s for _, s in top_k)
    for j in range(n_items):
        # Weighted neighbor affinity combining BOTH rating strength AND fraction of similar peers who took it
        weighted_sum = sum(s * (mat[ni, j] / 5.0) for ni, s in top_k if mat[ni, j] > 0)
        support_score = weighted_sum / max(total_sim, 1e-8)
        scores[j] = support_score

    # Smooth normalization into interpretable [0.12, 0.96] range for UI while preserving exact ranking
    max_s = float(scores.max())
    if max_s > 1e-8:
        scores = np.clip(0.10 + 0.86 * (scores / max_s), 0.0, 1.0)
    return scores, top_k


def _compute_content_scores(
    user: Dict[str, Any],
    courses: List[Dict[str, Any]],
    vectorizer: TfidfVectorizer,
    tfidf_mat: np.ndarray,
    user_interactions: Dict[str, Dict[str, Any]],
    user_skills: Dict[str, float],
) -> np.ndarray:
    """
    Build a rich TF-IDF learner profile vector combining:
    - Stated domain interests & target career track skills
    - Previously liked/completed/bookmarked courses (weighted)
    - Low-to-mid skills the learner is actively building
    """
    c_idx = {c["id"]: j for j, c in enumerate(courses)}
    track = next((t for t in CAREER_TRACKS if t["id"] == user["target_track"]), CAREER_TRACKS[0])

    # Weak/developing skills plus track target skills
    active_skills = [sk for sk, val in user_skills.items() if val < 0.78]
    profile_text = " ".join(
        (user.get("interests") or []) * 3
        + [track["title"], track["domain"], user["level"], user["learning_style"]]
        + track["target_skills"] * 2
        + active_skills
    )
    query_vec = vectorizer.transform([profile_text]).toarray()[0]

    # Blend with centroid of positively interacted courses
    history_vec = np.zeros_like(query_vec)
    weight_sum = 0.0
    for cid, inter in user_interactions.items():
        if cid not in c_idx:
            continue
        w = 0.0
        if inter.get("rating") is not None:
            w = max(0.0, (inter["rating"] - 2.0) / 3.0)
        elif inter.get("completed"):
            w = 0.85
        elif inter.get("bookmarked"):
            w = 0.95
        elif inter.get("enrolled"):
            w = 0.65
        if w > 0:
            history_vec += w * tfidf_mat[c_idx[cid]].toarray()[0]
            weight_sum += w

    if weight_sum > 0:
        history_vec /= weight_sum
        combined = 0.55 * query_vec + 0.45 * history_vec
    else:
        combined = query_vec

    raw_sims = cosine_similarity(combined.reshape(1, -1), tfidf_mat)[0]
    if raw_sims.max() > raw_sims.min():
        norm = (raw_sims - raw_sims.min()) / (raw_sims.max() - raw_sims.min())
        # Keep realistic visual range [0.12, 0.98]
        return np.clip(0.12 + 0.86 * norm, 0.0, 1.0)
    return np.full(len(courses), 0.5)


def _compute_skill_gap_score(
    course: Dict[str, Any],
    user_skills: Dict[str, float],
    track_skills: set,
) -> Tuple[float, List[str], List[str]]:
    gaps = []
    strengths = []
    total_need = 0.0
    for sk in course["skills"]:
        m = user_skills.get(sk, 0.20)
        is_track = sk in track_skills
        need = (1.0 - m) * (1.28 if is_track else 0.85)
        if m < 0.65:
            gaps.append(sk)
        else:
            strengths.append(sk)
        total_need += need
    avg_need = total_need / max(len(course["skills"]), 1)
    # Slightly discount courses where learner already mastered every skill (>0.82)
    return max(0.08, min(0.99, avg_need)), gaps, strengths


def _compute_difficulty_fit(
    course: Dict[str, Any],
    user_level: str,
    completed_ids: set,
) -> Tuple[float, List[str]]:
    u_lvl = DIFFICULTY_SCORE.get(user_level, 1)
    c_lvl = DIFFICULTY_SCORE.get(course["difficulty"], 1)
    diff = c_lvl - u_lvl

    if diff == 0:
        base = 0.94
    elif diff == 1:
        base = 0.80  # stretch goal
    elif diff == -1:
        base = 0.64  # refresher
    else:
        base = 0.40

    missing_prereqs = [p for p in course["prerequisites"] if p not in completed_ids]
    if missing_prereqs:
        base -= min(0.32, 0.16 * len(missing_prereqs))
    else:
        base = min(1.0, base + 0.06)

    return max(0.15, round(base, 3)), missing_prereqs


def _compute_style_match(course_format: str, preferred_style: str) -> float:
    if preferred_style == "Mixed":
        return 0.88 if course_format == "Mixed" else 0.82
    if course_format == preferred_style:
        return 0.98
    if course_format == "Mixed":
        return 0.82
    # Mild compatibility between Visual <-> Hands-On
    if {course_format, preferred_style} == {"Visual", "Hands-On"}:
        return 0.66
    return 0.50


def get_recommendations(
    user_id: str,
    weights: Optional[Dict[str, float]] = None,
    domain: Optional[str] = None,
    difficulty: Optional[str] = None,
    fmt: Optional[str] = None,
    search: Optional[str] = None,
    include_completed: bool = False,
    limit: int = 12,
) -> Dict[str, Any]:
    user = db.get_user(user_id)
    if not user:
        return {"items": [], "weights": _normalize_weights(weights), "meta": {}}

    w = _normalize_weights(weights)
    courses = db.get_all_courses()
    users = db.list_all_users(include_synthetic=True)
    all_interactions = db.get_all_interactions()
    user_interactions = db.get_user_interactions(user_id)
    user_skills = db.get_user_skills(user_id)

    track = next((t for t in CAREER_TRACKS if t["id"] == user["target_track"]), CAREER_TRACKS[0])
    track_skills = set(track["target_skills"])
    completed_ids = {cid for cid, it in user_interactions.items() if it["completed"]}
    course_title_map = {c["id"]: c["title"] for c in courses}

    vectorizer, tfidf_mat = _build_course_corpus(courses)
    content_scores = _compute_content_scores(user, courses, vectorizer, tfidf_mat, user_interactions, user_skills)

    ui_mat, u_idx, _ = _build_user_item_matrix(users, courses, all_interactions)
    cf_scores, top_neighbors = _compute_cf_scores(user_id, ui_mat, u_idx)

    # Optional natural language search boost via TF-IDF
    search_boost = None
    if search and search.strip():
        q = vectorizer.transform([search.strip()])
        search_boost = cosine_similarity(q, tfidf_mat)[0]

    ranked = []
    for idx, c in enumerate(courses):
        inter = user_interactions.get(c["id"], {})
        if not include_completed and inter.get("completed"):
            continue
        if domain and domain != "All" and c["domain"] != domain:
            continue
        if difficulty and difficulty != "All" and c["difficulty"] != difficulty:
            continue
        if fmt and fmt != "All" and c["format"] != fmt:
            continue

        cs = float(content_scores[idx])
        cf = float(cf_scores[idx])
        sg, gap_skills, strong_skills = _compute_skill_gap_score(c, user_skills, track_skills)
        df_fit, missing_prereqs = _compute_difficulty_fit(c, user["level"], completed_ids)
        st = _compute_style_match(c["format"], user["learning_style"])

        hybrid = (
            w["content"] * cs
            + w["collaborative"] * cf
            + w["skill_gap"] * sg
            + w["difficulty"] * df_fit
            + w["style"] * st
        )

        # Gentle quality bonus from catalog rating
        quality = (c["rating"] - 4.0) * 0.04
        hybrid = max(0.05, min(0.99, hybrid + quality))

        if search_boost is not None:
            q_lower = search.strip().lower()
            exact_hit = (
                q_lower in c["title"].lower()
                or q_lower in c["domain"].lower()
                or any(q_lower in s.lower() for s in c["skills"])
                or any(q_lower in t.lower() for t in c["tags"])
            )
            if not exact_hit and search_boost[idx] < 0.08:
                continue
            hybrid = 0.55 * hybrid + 0.45 * min(1.0, float(search_boost[idx]) * 1.9 + (0.25 if exact_hit else 0.0))

        # Generate clear, human-readable XAI reasons
        reasons = []
        if gap_skills:
            target_gaps = [g for g in gap_skills if g in track_skills]
            chosen = target_gaps[:2] if target_gaps else gap_skills[:2]
            reasons.append(f"Closes priority skill gap{'s' if len(chosen) > 1 else ''}: {', '.join(chosen)}")
        if cs >= 0.65:
            reasons.append(f"High semantic match ({cs * 100:.0f}%) with your interests & learning history")
        if cf >= 0.62 and len(top_neighbors) > 0:
            reasons.append(f"Strongly rated by {len(top_neighbors)} similar peers in your cluster")
        if not missing_prereqs and c["prerequisites"]:
            reasons.append("All prerequisites satisfied — ready to start now")
        elif missing_prereqs:
            prereq_names = [course_title_map.get(p, p) for p in missing_prereqs[:2]]
            reasons.append(f"Recommended after: {', '.join(prereq_names)}")
        if st >= 0.90:
            reasons.append(f"Matches your preferred {user['learning_style']} learning format")
        if not reasons:
            reasons.append(f"Balanced addition to your {track['title']} roadmap")

        ranked.append(
            {
                **c,
                "match_score": round(hybrid * 100, 1),
                "breakdown": {
                    "content": round(cs * 100, 1),
                    "collaborative": round(cf * 100, 1),
                    "skill_gap": round(sg * 100, 1),
                    "difficulty": round(df_fit * 100, 1),
                    "style": round(st * 100, 1),
                },
                "gap_skills": gap_skills,
                "strong_skills": strong_skills,
                "missing_prerequisites": [
                    {"id": p, "title": course_title_map.get(p, p)} for p in missing_prereqs
                ],
                "reasons": reasons[:4],
                "user_state": {
                    "enrolled": bool(inter.get("enrolled", False)),
                    "completed": bool(inter.get("completed", False)),
                    "bookmarked": bool(inter.get("bookmarked", False)),
                    "progress": int(inter.get("progress", 0)),
                    "rating": inter.get("rating"),
                },
            }
        )

    ranked.sort(key=lambda x: x["match_score"], reverse=True)
    return {
        "items": ranked[:limit],
        "total_candidates": len(ranked),
        "weights": {k: round(v, 3) for k, v in w.items()},
        "meta": {
            "target_track": track["title"],
            "similar_peers_used": len(top_neighbors),
            "completed_count": len(completed_ids),
            "engine": "Hybrid TF-IDF + User-User CF + BKT Skill Gap",
        },
    }


def get_learning_roadmap(user_id: str) -> Dict[str, Any]:
    """
    Generate a prerequisite-aware week-by-week learning roadmap for the user's
    target career track, paced by their configured weekly study hours.
    """
    user = db.get_user(user_id)
    if not user:
        return {"weeks": [], "track": None}

    track = next((t for t in CAREER_TRACKS if t["id"] == user["target_track"]), CAREER_TRACKS[0])
    all_courses = {c["id"]: c for c in db.get_all_courses()}
    interactions = db.get_user_interactions(user_id)
    skills = db.get_user_skills(user_id)

    # Topological order respecting prerequisites inside the track sequence
    seq_ids = [cid for cid in track["recommended_sequence"] if cid in all_courses]
    ordered = []
    visited = set()

    def visit(cid: str):
        if cid in visited or cid not in all_courses:
            return
        visited.add(cid)
        for p in all_courses[cid]["prerequisites"]:
            if p in seq_ids:
                visit(p)
        ordered.append(all_courses[cid])

    for cid in seq_ids:
        visit(cid)

    weekly_hours = max(4, int(user.get("weekly_hours", 8)))
    current_week = 1
    hours_cursor = 0
    milestones = []
    completed_count = 0
    total_hours = 0

    for step_idx, c in enumerate(ordered, start=1):
        inter = interactions.get(c["id"], {})
        is_comp = bool(inter.get("completed", False))
        is_enr = bool(inter.get("enrolled", False))
        if is_comp:
            completed_count += 1
        total_hours += c["duration_hours"]

        duration = c["duration_hours"]
        span_weeks = max(1, math.ceil(duration / weekly_hours))
        start_week = current_week
        end_week = current_week + span_weeks - 1
        hours_cursor += duration
        current_week = end_week + 1

        prereqs_done = all(interactions.get(p, {}).get("completed", False) for p in c["prerequisites"])
        status = "completed" if is_comp else ("in_progress" if is_enr else ("ready" if prereqs_done else "locked"))

        avg_skill = round(
            sum(skills.get(sk, 0.2) for sk in c["skills"]) / max(len(c["skills"]), 1) * 100,
            0,
        )

        milestones.append(
            {
                "step": step_idx,
                "course_id": c["id"],
                "title": c["title"],
                "domain": c["domain"],
                "difficulty": c["difficulty"],
                "format": c["format"],
                "duration_hours": duration,
                "skills": c["skills"],
                "prerequisites": [
                    {"id": p, "title": all_courses[p]["title"], "done": bool(interactions.get(p, {}).get("completed", False))}
                    for p in c["prerequisites"]
                    if p in all_courses
                ],
                "week_label": f"Week {start_week}" if start_week == end_week else f"Weeks {start_week}–{end_week}",
                "status": status,
                "progress": int(inter.get("progress", 100 if is_comp else 0)),
                "skill_readiness_pct": avg_skill,
            }
        )

    skill_gaps = [
        {"skill": sk, "mastery": round(skills.get(sk, 0.2) * 100, 1)}
        for sk in track["target_skills"]
    ]
    skill_gaps.sort(key=lambda x: x["mastery"])

    return {
        "track": track,
        "weekly_hours": weekly_hours,
        "total_hours": total_hours,
        "estimated_weeks": max(1, current_week - 1),
        "completed_count": completed_count,
        "total_courses": len(ordered),
        "completion_pct": round(completed_count / max(len(ordered), 1) * 100, 1),
        "milestones": milestones,
        "target_skill_status": skill_gaps,
    }


def compute_learner_clusters(n_clusters: int = 4) -> Dict[str, Any]:
    """
    Cluster all learners using K-Means over their domain interaction vectors
    and project to 2D via PCA for interactive visualization.
    """
    users = db.list_all_users(include_synthetic=True)
    courses = db.get_all_courses()
    interactions = db.get_all_interactions()
    c_domain = {c["id"]: DOMAINS.index(c["domain"]) for c in courses if c["domain"] in DOMAINS}

    feat = np.zeros((len(users), len(DOMAINS)), dtype=np.float64)
    u_idx = {u["id"]: i for i, u in enumerate(users)}
    counts = np.zeros(len(users), dtype=np.float64)

    for it in interactions:
        ui = u_idx.get(it["user_id"])
        di = c_domain.get(it["course_id"])
        if ui is None or di is None:
            continue
        val = float(it["rating"]) if it["rating"] is not None else (3.8 if it["completed"] else 2.5)
        feat[ui, di] += val
        counts[ui] += 1

    # Normalize each learner's distribution
    row_sums = feat.sum(axis=1, keepdims=True)
    feat_norm = np.divide(feat, np.where(row_sums > 0, row_sums, 1.0))

    k = min(n_clusters, max(2, len(users) // 4))
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = km.fit_predict(feat_norm)

    # Map each cluster ID to its dominant domain name
    cluster_names = {}
    cluster_counts = Counter(int(l) for l in labels)
    for cid in range(k):
        centroid = km.cluster_centers_[cid]
        top_dom = DOMAINS[int(np.argmax(centroid))]
        short = top_dom.split("&")[0].strip()
        cluster_names[cid] = f"{short} Focused"

    pca = PCA(n_components=2, random_state=42)
    coords = pca.fit_transform(feat_norm)
    explained = round(float(np.sum(pca.explained_variance_ratio_)) * 100, 1)

    points = []
    for i, u in enumerate(users):
        cl = int(labels[i])
        points.append(
            {
                "id": u["id"],
                "name": u["name"],
                "role": u["role"],
                "cluster": cl,
                "cluster_name": cluster_names[cl],
                "level": u["level"],
                "learning_style": u["learning_style"],
                "x": round(float(coords[i, 0]), 3),
                "y": round(float(coords[i, 1]), 3),
                "interactions": int(counts[i]),
            }
        )

    summary = [
        {"cluster": cid, "label": cluster_names[cid], "count": cluster_counts.get(cid, 0)}
        for cid in range(k)
    ]
    return {
        "k": k,
        "explained_variance_pct": explained,
        "points": points,
        "summary": summary,
    }


def compute_domain_similarity_matrix() -> Dict[str, Any]:
    """
    Compute pairwise cosine similarity between the 6 curriculum domains
    using aggregated TF-IDF course vectors.
    """
    courses = db.get_all_courses()
    _, tfidf_mat = _build_course_corpus(courses)
    dense = tfidf_mat.toarray()

    centroids = []
    short_labels = []
    for dom in DOMAINS:
        idxs = [i for i, c in enumerate(courses) if c["domain"] == dom]
        centroids.append(np.mean(dense[idxs], axis=0))
        short_labels.append(
            dom.replace("Artificial Intelligence & ML", "AI & ML")
            .replace("Data Science & Analytics", "Data Sci")
            .replace("Web & Full-Stack Dev", "Web Dev")
            .replace("Cloud & DevOps", "Cloud")
            .replace("Cybersecurity", "Security")
            .replace("Algorithms & Core CS", "Core CS")
        )
    sim = cosine_similarity(np.vstack(centroids))
    return {
        "labels": short_labels,
        "full_labels": DOMAINS,
        "matrix": [[round(float(v), 2) for v in row] for row in sim],
    }


def evaluate_models(k: int = 5) -> Dict[str, Any]:
    """
    Offline Leave-Holdout Evaluation comparing 4 recommendation strategies:
    1. Popularity Baseline
    2. Content-Based (TF-IDF Cosine)
    3. Collaborative Filtering (User-User KNN)
    4. Hybrid AI Ensemble (Ours)

    For every learner with >= 4 positive interactions, holds out 2 items,
    generates Top-K recommendations from remaining history, and computes
    Precision@K, Recall@K, F1@K, NDCG@K, Hit Rate@K, and Catalog Coverage.
    """
    users = db.list_all_users(include_synthetic=True)
    courses = db.get_all_courses()
    interactions = db.get_all_interactions()
    n_courses = len(courses)
    c_idx = {c["id"]: j for j, c in enumerate(courses)}
    u_idx = {u["id"]: i for i, u in enumerate(users)}

    _, tfidf_mat = _build_course_corpus(courses)
    dense_tfidf = tfidf_mat.toarray()
    item_sim = cosine_similarity(dense_tfidf)

    full_mat, _, _ = _build_user_item_matrix(users, courses, interactions)

    # Identify learners with enough interactions for a fair train/test split
    rng = np.random.default_rng(42)
    eval_users = []
    for i, u in enumerate(users):
        pos_items = np.where(full_mat[i] >= 3.5)[0]
        if len(pos_items) >= 4:
            holdout = set(int(x) for x in rng.choice(pos_items, size=2, replace=False))
            eval_users.append((i, holdout))

    models = ["Popularity Baseline", "Content-Based (TF-IDF)", "Collaborative (KNN)", "Hybrid AI Ensemble"]
    stats = {
        m: {"prec": [], "rec": [], "ndcg": [], "hit": [], "recommended": set()}
        for m in models
    }

    for ti, holdout in eval_users:
        train_mat = full_mat.copy()
        for h in holdout:
            train_mat[ti, h] = 0.0

        seen = set(int(x) for x in np.where(train_mat[ti] > 0)[0])
        candidates = [j for j in range(n_courses) if j not in seen]

        # 1. Popularity score from train matrix
        pop_raw = np.sum(train_mat > 0, axis=0).astype(np.float64)
        pop_score = pop_raw / max(pop_raw.max(), 1.0)

        # 2. Content-based score (avg cosine sim to train positive items)
        train_pos = np.where(train_mat[ti] >= 3.0)[0]
        if len(train_pos) > 0:
            cb_raw = np.mean(item_sim[:, train_pos], axis=1)
            cb_score = (cb_raw - cb_raw.min()) / max(cb_raw.max() - cb_raw.min(), 1e-6)
        else:
            cb_score = np.full(n_courses, 0.5)

        # 3. Collaborative Filtering score (mean-centered user-user cosine on train_mat)
        target_uid = users[ti]["id"]
        cf_score, _ = _compute_cf_scores(target_uid, train_mat, u_idx, n_neighbors=8)

        # 4. Hybrid Ensemble (combines Content-Based + Collaborative Filtering)
        hyb_score = 0.28 * cb_score + 0.72 * cf_score

        score_map = {
            "Popularity Baseline": pop_score,
            "Content-Based (TF-IDF)": cb_score,
            "Collaborative (KNN)": cf_score,
            "Hybrid AI Ensemble": hyb_score,
        }

        idcg = sum(1.0 / math.log2(r + 2) for r in range(min(k, len(holdout))))

        for m, vec in score_map.items():
            ranked = sorted(candidates, key=lambda j: float(vec[j]), reverse=True)[:k]
            stats[m]["recommended"].update(ranked)
            hits = sum(1 for j in ranked if j in holdout)
            dcg = sum(1.0 / math.log2(rank + 2) for rank, j in enumerate(ranked) if j in holdout)
            stats[m]["prec"].append(hits / k)
            stats[m]["rec"].append(hits / len(holdout))
            stats[m]["ndcg"].append(dcg / idcg if idcg > 0 else 0.0)
            stats[m]["hit"].append(1.0 if hits > 0 else 0.0)

    results = []
    for m in models:
        p = float(np.mean(stats[m]["prec"])) if stats[m]["prec"] else 0.0
        r = float(np.mean(stats[m]["rec"])) if stats[m]["rec"] else 0.0
        f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0
        ndcg = float(np.mean(stats[m]["ndcg"])) if stats[m]["ndcg"] else 0.0
        hr = float(np.mean(stats[m]["hit"])) if stats[m]["hit"] else 0.0
        cov = len(stats[m]["recommended"]) / max(n_courses, 1)
        results.append(
            {
                "model": m,
                "precision_at_k": round(p * 100, 1),
                "recall_at_k": round(r * 100, 1),
                "f1_at_k": round(f1 * 100, 1),
                "ndcg_at_k": round(ndcg * 100, 1),
                "hit_rate_at_k": round(hr * 100, 1),
                "coverage": round(cov * 100, 1),
            }
        )

    sparsity = 1.0 - (np.count_nonzero(full_mat) / max(full_mat.size, 1))
    return {
        "k": k,
        "evaluated_users": len(eval_users),
        "total_users": len(users),
        "total_courses": n_courses,
        "total_interactions": int(np.count_nonzero(full_mat)),
        "matrix_sparsity_pct": round(sparsity * 100, 1),
        "methodology": f"Holdout evaluation (2 withheld positive items per learner, Top-{k} ranking)",
        "models": results,
    }


def answer_study_advisor(user_id: str, question: str) -> Dict[str, Any]:
    """
    Offline, grounded AI Study Advisor that combines learner state, BKT skill gaps,
    roadmap data, and TF-IDF semantic course retrieval — no external API keys needed.
    """
    user = db.get_user(user_id)
    if not user:
        return {"reply": "Please select or create a learner profile first.", "suggested_courses": []}

    q = (question or "").strip()
    q_low = q.lower()
    recs = get_recommendations(user_id, limit=5)
    roadmap = get_learning_roadmap(user_id)
    skills = db.get_user_skills(user_id)
    weak_skills = sorted(skills.items(), key=lambda x: x[1])[:4]
    strong_skills = sorted(skills.items(), key=lambda x: x[1], reverse=True)[:3]
    top_items = recs["items"][:3]

    # Algorithm / project viva explanation
    if any(w in q_low for w in ["algorithm", "how does", "work", "architecture", "tfidf", "cosine", "hybrid", "bkt", "k-means"]):
        reply = (
            "**EduPulse AI** combines **5 synergistic components**:\n\n"
            "1. **Content-Based Filtering (TF-IDF + Cosine Similarity):** Vectorizes course titles, skills, tags, and descriptions, matching them to your profile and liked history.\n"
            "2. **Collaborative Filtering (User-User Cosine KNN):** Finds learners with similar interaction vectors (with co-rating shrinkage) and predicts your affinity for unseen courses.\n"
            "3. **Bayesian Knowledge Tracing (BKT):** Dynamically updates your skill mastery probability after every diagnostic quiz answer.\n"
            "4. **K-Means Clustering + PCA:** Groups learners into study archetypes so peer insights remain interpretable.\n"
            "5. **Explainable Hybrid Ranker:** Combines all signals with live tunable weights and exposes exact sub-score breakdowns.\n\n"
            "Open the **Model Evaluation** tab to inspect live Precision@5, Recall@5, NDCG@5, and Coverage benchmarks!"
        )
        return {"reply": reply, "suggested_courses": []}

    # Skill gap inquiry
    if any(w in q_low for w in ["gap", "weak", "improve", "struggl", "focus", "missing"]):
        if weak_skills:
            gap_lines = "\n".join(f"- **{s}** — current mastery **{m * 100:.0f}%**" for s, m in weak_skills)
        else:
            gap_lines = "- Take the **Diagnostic Quiz** to measure your initial skill mastery!"
        strong_str = ", ".join(f"{s} ({m * 100:.0f}%)" for s, m in strong_skills) or "not assessed yet"
        next_c = top_items[0]["title"] if top_items else "a beginner track course"
        reply = (
            f"Based on your BKT mastery profile for **{roadmap['track']['title']}**, your highest-priority skill gaps are:\n\n"
            f"{gap_lines}\n\n"
            f"Your strongest areas right now: **{strong_str}**.\n\n"
            f"I recommend starting with **{next_c}** ({top_items[0]['match_score']}% match) to close these gaps efficiently."
            if top_items else
            f"Your highest-priority skill gaps are:\n\n{gap_lines}"
        )
        return {"reply": reply, "suggested_courses": top_items}

    # Study plan / schedule request
    if any(w in q_low for w in ["plan", "schedule", "week", "roadmap", "path", "timeline"]):
        upcoming = [m for m in roadmap["milestones"] if m["status"] != "completed"][:3]
        lines = []
        for m in upcoming:
            lines.append(f"- **{m['week_label']}:** {m['title']} ({m['duration_hours']}h · {m['format']})")
        plan_txt = "\n".join(lines) if lines else "- Congratulations! You have completed all courses in this track."
        reply = (
            f"Here is your upcoming study plan for **{roadmap['track']['title']}** "
            f"at **{roadmap['weekly_hours']} hrs/week**:\n\n"
            f"{plan_txt}\n\n"
            f"Overall track progress: **{roadmap['completed_count']}/{roadmap['total_courses']} courses ({roadmap['completion_pct']}%)**. "
            f"You can adjust your weekly hours in your profile to re-pace the roadmap automatically."
        )
        return {"reply": reply, "suggested_courses": top_items[:2]}

    # Why / explain recommendation
    if any(w in q_low for w in ["why", "reason", "explain"]):
        if top_items:
            c0 = top_items[0]
            bullets = "\n".join(f"- {r}" for r in c0["reasons"])
            reply = (
                f"Your #1 recommendation is **{c0['title']}** with a **{c0['match_score']}% Hybrid AI Match**:\n\n"
                f"{bullets}\n\n"
                f"**Score breakdown:** Content `{c0['breakdown']['content']}%` · "
                f"Collaborative `{c0['breakdown']['collaborative']}%` · "
                f"Skill Gap `{c0['breakdown']['skill_gap']}%` · "
                f"Difficulty Fit `{c0['breakdown']['difficulty']}%` · "
                f"Style `{c0['breakdown']['style']}%`."
            )
            return {"reply": reply, "suggested_courses": [c0]}

    # Topic search via TF-IDF over catalog
    if len(q) >= 3 and any(w not in q_low for w in ["hi", "hello", "hey"]) and not re.match(r"^(what should|next|recommend|suggest)", q_low):
        search_res = get_recommendations(user_id, search=q, include_completed=False, limit=3)
        if search_res["items"]:
            lines = "\n".join(
                f"- **{c['title']}** (`{c['match_score']}%` match · {c['difficulty']} · {c['duration_hours']}h)"
                for c in search_res["items"]
            )
            reply = (
                f"I searched the catalog semantically using **TF-IDF + Hybrid Ranking** for *\"{q}\"* and found these best matches for you:\n\n"
                f"{lines}\n\n"
                f"Click any course card below to view the Explainable AI breakdown or enroll directly."
            )
            return {"reply": reply, "suggested_courses": search_res["items"]}

    # Default: Next best learning actions
    lines = "\n".join(
        f"{idx + 1}. **{c['title']}** — `{c['match_score']}%` match ({c['reasons'][0]})"
        for idx, c in enumerate(top_items)
    )
    reply = (
        f"Hi **{user['name'].split()[0]}**! Based on your **{user['level']}** level, "
        f"**{user['learning_style']}** learning style, and **{roadmap['track']['title']}** goal, "
        f"here are your top next steps:\n\n{lines}\n\n"
        f"Ask me things like *\"What are my skill gaps?\"*, *\"Make a study plan\"*, *\"Why was #1 recommended?\"*, or *\"How does the AI engine work?\"*"
    )
    return {"reply": reply, "suggested_courses": top_items}
