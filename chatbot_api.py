from fastapi import FastAPI
from datetime import datetime
from models.schemas import ChatRequest
from core.task_extractor import extract_task_info
from core.intent_parser import parse_intent, extract_member_name, extract_member_stats_type
from core.response_builder import build_response, build_member_stats_response
from services.project_service import (
    get_project_by_id, 
    get_team_velocity
)
from services.member_service import (
    get_project_members, 
    get_member_task_stats,
    get_tasks_of_member
)
from services.task_service import (
    get_tasks_by_project,
    get_tasks_by_status,
    get_overdue_tasks,
    get_tasks_assigned_to_member,
    create_task
)

import logging

logging.basicConfig(level=logging.INFO)

app = FastAPI()

@app.post("/chatbot/reply")
async def chatbot_reply(req: ChatRequest):
    user_message = req.message.strip()
    parsed = parse_intent(user_message)
    intent = parsed["intent"]

    # 🧩 Các intent hành động (chỉ Leader mới được phép)
    action_intents = {"CREATE_TASK", "UPDATE_TASK", "DELETE_TASK"}

    # ❌ Nếu không phải Leader mà muốn thực hiện action → chặn
    if intent in action_intents and req.sender_role.lower() != "leader":
        return {"reply": "❌ Only the project leader can perform this action."}

    # Mapping intent → Firestore function
    if intent == "GET_PROJECT_PROGRESS":
        # 🔧 Tính tiến độ thủ công
        all_tasks = get_tasks_by_project(req.project_id)
        completed_tasks = [t for t in all_tasks if t.get("taskStatus") == "Completed"]

        total = len(all_tasks)
        done = len(completed_tasks)
        progress = round((done / total * 100), 2) if total > 0 else 0

        data = {"progress": progress, "done": done, "total": total}
    elif intent == "GET_TASK_DONE":
        data = get_tasks_by_status(req.project_id, "Completed")
    elif intent == "GET_TASK_OVERDUE":
        data = get_overdue_tasks(req.project_id, datetime.now().isoformat())
    elif intent == "GET_TASK_COUNT":
        data = get_tasks_by_project(req.project_id)
    elif intent == "GET_PROJECT_MEMBERS":
        names = get_project_members(req.project_id)
        data = {"members": names}
    elif intent == "GET_TASK_BY_MEMBER":
        # 🧠 Lấy tên người trong câu (tạm bằng cách tách từ)
        # words = user_message.lower().split()
        # possible_name = next((w for w in words if w not in ["what", "tasks", "is", "are", "assigned", "to"]), None)
        # data = get_tasks_assigned_to_member(possible_name) if possible_name else []
        member_name = extract_member_name(user_message)
        if not member_name:
            return {"reply": "Please specify which member you mean 🤔"}
        data = get_tasks_assigned_to_member(member_name)
    elif intent == "GET_MEMBER_STATS":
        subtype = extract_member_stats_type(user_message)
        stats = get_member_task_stats(req.project_id)
        if isinstance(subtype, tuple):
            subtype, member_name = subtype
        else:
            member_name = None
        reply = build_member_stats_response(stats, subtype, member_name)
        return {"reply": reply}
    elif intent == "GET_MEMBER_TASKS":
        # lấy tên member từ câu hỏi
        member_name = extract_member_name(user_message)
        logging.info("___member_name: {member_name}")
        data = get_tasks_of_member(req.project_id, member_name)
    elif intent == "GET_TEAM_VELOCITY":
        data = get_team_velocity(req.project_id)
    elif intent == "CREATE_TASK":
        task_info = extract_task_info(user_message)
        new_task = create_task(req.project_id, task_info)
        title = new_task["taskTitle"]
        due = new_task["taskDue"].strftime("%H:%M %d/%m/%Y") if new_task.get("taskDue") else "no specific due date"
        return {"reply": f"✅ Task '{title}' has been created successfully, due at {due}."}
    else:
        data = None

    reply = build_response(intent, data)
    return {"reply": reply}
