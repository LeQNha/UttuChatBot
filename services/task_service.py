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

def get_all_tasks(project_id):
    """
    Lấy danh sách tất cả task của 1 project
    """
    tasks_ref = db.collection("projects").document(project_id).collection("tasks")
    docs = tasks_ref.stream()

    tasks = []
    for doc in docs:
        task = doc.to_dict()
        if task:
            task["id"] = doc.id
            tasks.append(task)
    return tasks

def get_incomplete_tasks(project_id: str):
    """
    Lấy danh sách task có trạng thái KHÁC 'Completed'
    """
    tasks_ref = db.collection("tasks").where("projectId", "==", project_id)
    tasks = tasks_ref.stream()

    incomplete = []
    for t in tasks:
        data = t.to_dict()
        status = data.get("taskStatus", "").lower()
        if status != "completed":  # loại các task đã hoàn thành
            incomplete.append({
                "taskTitle": data.get("taskTitle", ""),
                "taskDescription": data.get("taskDescription", ""),
                "taskStatus": data.get("taskStatus", "")
            })
    
    return incomplete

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

def delete_task_by_title(project_id: str, title: str):
    """
    Xóa task theo tên trong 1 project cụ thể.
    """
    query = (
        db.collection("tasks")
        .where("projectId", "==", project_id)
        .where("taskTitle", "==", title)
        .limit(1)
        .get()
    )
    if not query:
        return False, f"No task named '{title}' found in this project."
    
    doc = query[0]
    doc.reference.delete()
    return True, f"Task '{title}' has been deleted successfully."

def update_task_title(project_id: str, old_title: str, new_title: str):
    """
    Cập nhật taskTitle trong project.
    """
    query = (
        db.collection("tasks")
        .where("projectId", "==", project_id)
        .where("taskTitle", "==", old_title)
        .limit(1)
        .get()
    )
    if not query:
        return False, f"No task named '{old_title}' found in this project."

    doc = query[0]
    doc.reference.update({"taskTitle": new_title})
    return True, f"✅ Task title updated from '{old_title}' to '{new_title}'."

def update_task_description(project_id: str, old_title: str, new_description: str, on_result=None):
    """
    Cập nhật description của task trong project có project_id dựa theo title.

    Args:
        project_id (str): ID của project chứa task.
        old_title (str): Title cũ của task.
        new_description (str): Mô tả mới cần cập nhật.
        on_result (callable): Callback (success: bool, message: str)
    """
    try:
        tasks_ref = db.collection("tasks")
        query = tasks_ref.where("projectId", "==", project_id).where("taskTitle", "==", old_title).limit(1).get()

        if not query:
            msg = f"No task named '{old_title}' found in project '{project_id}'."
            if on_result:
                on_result(False, msg)
            return

        task_doc = query[0].reference
        task_doc.update({"taskDescription": new_description})

        msg = f"Task '{old_title}' description updated to: {new_description}"
        if on_result:
            on_result(True, msg)
        return True, msg

    except Exception as e:
        msg = f"Error updating description: {str(e)}"
        if on_result:
            on_result(False, msg)
        return False, msg