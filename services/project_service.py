from services.firebase_instance import get_firestore_client
from datetime import datetime, timedelta
from services.task_service import get_tasks_by_project
import statistics
from datetime import datetime, timedelta, timezone

db = get_firestore_client()

def get_project_by_id(project_id: str):
    doc = db.collection("projects").document(project_id).get()
    if doc.exists:
        return doc.to_dict()
    return None

def get_all_projects():
    return [p.to_dict() for p in db.collection("projects").stream()]

def get_team_velocity(project_id: str):
    """Tính velocity trung bình của team: số task hoàn thành mỗi tuần."""
    tasks = get_tasks_by_project(project_id)
    if not tasks:
        return {"velocity": 0, "average_time": 0, "done_this_week": 0}

    # 🕒 Luôn dùng datetime có timezone để tránh lỗi offset-naive vs offset-aware
    now = datetime.now(timezone.utc)
    week_ago = now - timedelta(days=7)
    last_week = now - timedelta(days=14)

    def normalize_time(dt):
        """Đảm bảo mọi datetime đều có timezone UTC."""
        if not dt:
            return None
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt

    done_this_week = []
    done_last_week = []
    durations = []

    for t in tasks:
        status = t.get("taskStatus")
        created_at = normalize_time(t.get("createdAt"))
        done_at = normalize_time(t.get("doneAt"))

        if status == "Completed" and done_at:
            # ✅ Phân loại theo tuần
            if done_at >= week_ago:
                done_this_week.append(t)
            elif last_week <= done_at < week_ago:
                done_last_week.append(t)

            # ✅ Tính thời gian hoàn thành
            if created_at:
                delta = (done_at - created_at).days
                durations.append(delta)

    avg_days = round(statistics.mean(durations), 2) if durations else 0

    return {
        "velocity": len(done_this_week),
        "average_time": avg_days,
        "progress_faster": len(done_this_week) > len(done_last_week),
        "done_this_week": len(done_this_week),
        "done_last_week": len(done_last_week)
    }

