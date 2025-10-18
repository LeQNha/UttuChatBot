from services.firebase_instance import get_firestore_client
from datetime import datetime

db = get_firestore_client()

def get_tasks_by_project(project_id: str):
    tasks_ref = db.collection("tasks").where("projectId", "==", project_id)
    return [t.to_dict() for t in tasks_ref.stream()]

def get_tasks_by_status(project_id: str, status: str):
    tasks_ref = db.collection("tasks").where("projectId", "==", project_id).where("taskStatus", "==", status)
    return [t.to_dict() for t in tasks_ref.stream()]

def get_overdue_tasks(project_id: str, current_date):
    """Trả về các task có trạng thái 'Dued' trong dự án"""
    tasks_ref = (
        db.collection("tasks")
        .where("projectId", "==", project_id)
        .where("taskStatus", "==", "Dued")
    )
    return [t.to_dict() for t in tasks_ref.stream()]

def get_tasks_assigned_to_member(username: str):
    """Lấy danh sách task mà user (theo username) được assign."""
    # 1️⃣ Tìm userId từ username
    user_ref = db.collection("users").where("username", "==", username)
    user_docs = [u.to_dict() for u in user_ref.stream()]
    if not user_docs:
        return []
    user_id = user_docs[0].get("userId")

    # 2️⃣ Lấy các record assignedMembers của user
    assigned_ref = db.collection("assignedMembers").where("memberId", "==", user_id)
    assigned_docs = [a.to_dict() for a in assigned_ref.stream()]
    task_ids = [a.get("taskId") for a in assigned_docs if a.get("taskId")]

    if not task_ids:
        return []

    # 3️⃣ Lấy danh sách task tương ứng
    tasks_ref = db.collection("tasks").where("taskId", "in", task_ids)
    task_docs = [t.to_dict() for t in tasks_ref.stream()]
    return [t.get("taskTitle", "Unknown") for t in task_docs]

def create_task(project_id: str, task_info: dict):
    """Tạo task mới trong Firestore."""
    doc_ref = db.collection("tasks").document()
    task_data = {
        "taskId": doc_ref.id,
        "projectId": project_id,
        "taskTitle": task_info.get("taskTitle", "Untitled Task"),
        "taskDescription": task_info.get("taskDescription", ""),
        "taskStatus": "Open",
        "taskDue": task_info.get("taskDue"),
        "createdAt": datetime.now(),
        "doneAt": None
    }
    doc_ref.set(task_data)
    return task_data