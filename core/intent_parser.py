import os
import pickle
from core.keyword_rules import match_by_regex
import re

MODEL_PATH = os.path.join(os.path.dirname(__file__), "core", "intent_model.pkl")

def extract_member_stats_type(message: str):
    msg = message.lower()

    if "most tasks" in msg:
        return "MOST_TASKS"
    if "completed the most" in msg or "most completed" in msg:
        return "MOST_COMPLETED"
    if "overloaded" in msg:
        return "OVERLOADED"
    if "without a task" in msg or "no task" in msg:
        return "NO_TASK"
    if "performance" in msg:
        return "PERFORMANCE"
    if "average" in msg:
        return "AVERAGE"
    if "efficient" in msg or "productivity" in msg:
        return "MOST_EFFICIENT"

    # Nếu có tên cụ thể trong câu hỏi
    m = re.search(r"(?:how many tasks does|what tasks is)\s+([a-zA-ZÀ-ỹ]+)", msg)
    if m:
        return "SPECIFIC_MEMBER", m.group(1).capitalize()

    return "GENERAL"

def extract_member_name(message: str) -> str | None:
    """
    Cố gắng bắt tên thành viên trong câu hỏi.
    Ví dụ: 'What tasks Minh assigned to' → 'minh'
    """
    msg = message.lower().strip()

    # Các regex mẫu: task of <name>, assigned to <name>, tasks <name>, ...
    patterns = [
        r"(?:of|for|to)\s+([a-zA-ZÀ-ỹ]+)",          # task of Huy / assigned to Linh
        r"tasks?\s+([a-zA-ZÀ-ỹ]+)",                  # tasks Minh
        r"của\s+([a-zA-ZÀ-ỹ]+)",                    # task của Minh
    ]

    for pattern in patterns:
        m = re.search(pattern, msg)
        if m:
            return m.group(1).lower()

    return None

def parse_intent(message: str):
    """Phân tích intent theo 3 lớp: regex → keyword → ML"""

    # 1️⃣ Rule-based (regex / keyword)
    rule_intent = match_by_regex(message)
    if rule_intent:
        return {"intent": rule_intent, "confidence": 0.9, "source": "regex"}

    # 2️⃣ ML-based fallback
    if os.path.exists(MODEL_PATH):
        with open(MODEL_PATH, "rb") as f:
            vectorizer, clf = pickle.load(f)
        X = vectorizer.transform([message])
        pred = clf.predict(X)[0]
        proba = clf.predict_proba(X).max()
        if proba > 0.6:
            return {"intent": pred, "confidence": proba, "source": "ml"}

    # 3️⃣ Không hiểu
    return {"intent": "UNKNOWN", "confidence": 0.0, "source": "none"}
