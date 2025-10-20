from services.firebase_instance import get_firestore_client
from services.task_service import get_tasks_by_project
from collections import defaultdict
import logging

logging.basicConfig(level=logging.INFO)

db = get_firestore_client()

def get_project_members(project_id: str):
    """Lấy danh sách tên tất cả thành viên thuộc 1 project."""
    # 1️⃣ Lấy tất cả task trong project
    tasks = get_tasks_by_project(project_id)
    task_ids = [t.get("taskId") for t in tasks if t.get("taskId")]

    if not task_ids:
        return []

    # 2️⃣ Lấy tất cả assignedMembers có taskId thuộc project này
    assigned_ref = db.collection("assignedMembers").where("taskId", "in", task_ids)
    assigned_docs = [a.to_dict() for a in assigned_ref.stream()]
    member_ids = list({a["memberId"] for a in assigned_docs if "memberId" in a})

    if not member_ids:
        return []

    # 3️⃣ Lấy danh sách users tương ứng
    user_ref = db.collection("users").where("userId", "in", member_ids)
    user_docs = [u.to_dict() for u in user_ref.stream()]

    member_names = [u.get("username", "Unknown") for u in user_docs]
    return member_names

def get_member_task_stats(project_id: str):
    tasks = get_tasks_by_project(project_id)
    assigned_ref = db.collection("assignedMembers").stream()
    assigned = [a.to_dict() for a in assigned_ref]

    # Tạo mapping: memberId → [task list]
    member_tasks = defaultdict(list)
    for a in assigned:
        for t in tasks:
            if t.get("taskId") == a.get("taskId"):
                member_tasks[a["memberId"]].append(t)

    # Lấy thông tin user
    user_ref = db.collection("users").stream()
    users = {u.id: u.to_dict().get("username", "Unknown") for u in user_ref}

    # Gom thông tin
    stats = []
    for m_id, t_list in member_tasks.items():
        completed = len([t for t in t_list if t.get("taskStatus") == "Completed"])
        total = len(t_list)
        stats.append({
            "memberId": m_id,
            "memberName": users.get(m_id, "Unknown"),
            "totalTasks": total,
            "completedTasks": completed,
            "efficiency": round((completed / total * 100), 2) if total else 0
        })
    return stats

def get_tasks_of_member(project_id: str, member_name: str):
    """Lấy danh sách các task được assign cho 1 thành viên cụ thể (theo username)."""
    logging.info("🔥 FUNCTION get_tasks_of_member CALLED!")
    tasks = get_tasks_by_project(project_id)
    if not tasks:
        logging.info("⚠️ No tasks in project")
        return []

    task_ids = [t.get("taskId") for t in tasks if t.get("taskId")]
    logging.info(f"✅ Task IDs in project: {task_ids}")

    assigned_ref = db.collection("assignedMembers").where("taskId", "in", task_ids)
    assigned_docs = [a.to_dict() for a in assigned_ref.stream()]
    logging.info(f"🧩 Assigned members: {assigned_docs}")

    # ⚙️ Dùng u.id làm key vì Firestore doc.id thường chính là userId
    users_ref = db.collection("users").stream()
    users = {u.id: u.to_dict().get("username", "Unknown") for u in users_ref}
    logging.info(f"👥 Users map: {users}")

    # 🔍 Tìm user có username trùng
    target_member = next(
        (uid for uid, name in users.items() if name.lower() == member_name.lower()),
        None
    )
    logging.info(f"🎯 Target member ID: {target_member}")

    if not target_member:
        return f"No member found with the name '{member_name}'."

    # 🧩 Lấy task được assign cho member đó
    member_task_ids = [a["taskId"] for a in assigned_docs if a.get("memberId") == target_member]
    logging.info(f"📋 Member’s task IDs: {member_task_ids}")

    if not member_task_ids:
        return f"No tasks are assigned to {member_name}."

    member_tasks = [t for t in tasks if t.get("taskId") in member_task_ids]
    task_titles = [t.get("taskTitle", "(Unnamed Task)") for t in member_tasks]
    logging.info(f"📝 Member’s task titles: {task_titles}")

    return task_titles

def get_members_of_task(project_id: str, task_title: str):
    """
    Lấy danh sách thành viên được assign cho task có tên cụ thể trong project.
    """
    # 1️⃣ Tìm taskId theo taskTitle
    task_query = (
        db.collection("tasks")
        .where("projectId", "==", project_id)
        .where("taskTitle", "==", task_title)
        .limit(1)
        .get()
    )

    if not task_query:
        return []

    task_id = task_query[0].to_dict().get("taskId")

    # 2️⃣ Lấy danh sách assignedMembers theo taskId
    assigned_query = (
        db.collection("assignedMembers")
        .where("taskId", "==", task_id)
        .stream()
    )

    member_ids = [a.to_dict().get("memberId") for a in assigned_query if a.to_dict().get("memberId")]

    if not member_ids:
        return []

    # 3️⃣ Lấy tên các user tương ứng
    users_query = db.collection("users").where("userId", "in", member_ids).stream()
    member_names = [u.to_dict().get("username", "Unknown") for u in users_query]

    return member_names
