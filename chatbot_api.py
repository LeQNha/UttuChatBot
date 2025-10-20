from fastapi import FastAPI
from datetime import datetime
from models.schemas import ChatRequest
from core.task_extractor import (
    extract_task_info,
    extract_task_title_for_detail,
    extract_task_title_for_delete,
    extract_task_update_info,
    extract_task_description_update_info,
    extract_task_title_for_members
)
from core.todo_extractor import (
    extract_todo_info,
    extract_todo_delete_info
)
from core.intent_parser import parse_intent, extract_member_name, extract_member_stats_type
from core.response_builder import build_response, build_member_stats_response
from services.project_service import (
    get_project_by_id, 
    get_team_velocity
)
from services.member_service import (
    get_project_members, 
    get_member_task_stats,
    get_tasks_of_member,
     get_members_of_task
)
from services.task_service import (
    get_tasks_by_project,
    get_tasks_by_status,
    get_overdue_tasks,
    get_tasks_assigned_to_member,
    create_task,
    delete_task_by_title,
    update_task_title,
    update_task_description,
    get_incomplete_tasks
)
from services.todo_service import ( 
    add_todo_to_task,
    delete_todo_from_task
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
    action_intents = {"CREATE_TASK", "UPDATE_TASK_TITLE", "DELETE_TASK", "UPDATE_TASK_DESCRIPTION", "ADD_TODO", "DELETE_TODO"}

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
    elif intent == "GET_ALL_TASKS":
        data = get_tasks_by_project(req.project_id)
    elif intent == "GET_TASK_DETAIL":
        task_title = extract_task_title_for_detail(user_message)

        if not task_title:
            return {"reply": "Please specify the task name you want details for 🧐"}

        tasks = get_tasks_by_project(req.project_id)
        task = next((t for t in tasks if t.get("taskTitle", "").lower() == task_title.lower()), None)

        if not task:
            return {"reply": f"❌ Task '{task_title}' not found in this project."}

        data = {
            "taskTitle": task.get("taskTitle", "Unknown"),
            "taskDescription": task.get("taskDescription", "No description provided"),
            "taskStatus": task.get("taskStatus", "Unknown")
        }
    elif intent == "GET_TASK_INCOMPLETE":
        tasks = get_incomplete_tasks(req.project_id)
        if not tasks:
            return {"reply": "🎉 All tasks are completed!"}

        # Xây chuỗi phản hồi
        reply_lines = ["🕐 Incomplete tasks:"]
        for t in tasks:
            reply_lines.append(f"• {t['taskTitle']} (status: {t['taskStatus']})")

        return {"reply": "\n".join(reply_lines)}
    elif intent == "GET_TASK_MEMBERS":
            # lấy tên task từ câu hỏi
        task_title = extract_task_title_for_members(user_message)

        if not task_title:
            return {"reply": "Please specify the task name you want to know members for 🧐"}

        members = get_members_of_task(req.project_id, task_title)

        if not members:
            return {"reply": f"No members found assigned to task '{task_title}' 😕"}

        data = {"taskTitle": task_title, "members": members}
    elif intent == "CREATE_TASK":
        task_info = extract_task_info(user_message)
        new_task = create_task(req.project_id, task_info)
        title = new_task["taskTitle"]
        due = new_task["taskDue"].strftime("%H:%M %d/%m/%Y") if new_task.get("taskDue") else "no specific due date"
        return {"reply": f"✅ Task '{title}' has been created successfully, due at {due}."}
    elif intent == "DELETE_TASK":
        title = extract_task_title_for_delete(user_message)
        if not title:
            return {"reply": "Please specify which task you want to delete 🧐"}
        
        success, msg = delete_task_by_title(req.project_id, title)
        return {"reply": msg}
    elif intent == "UPDATE_TASK_TITLE":
        info = extract_task_update_info(user_message)
        old_title = info["old_title"]
        new_title = info["new_title"]

        if not old_title or not new_title:
            return {"reply": "Please specify both the task name and the new title 🧐"}

        success, msg = update_task_title(req.project_id, old_title, new_title)
        return {"reply": msg}
    elif intent == "UPDATE_TASK_DESCRIPTION":
        info = extract_task_description_update_info(user_message)
        old_title = info["old_title"]
        new_desc = info["new_description"]

        if not old_title or not new_desc:
            return {"reply": "Please specify both the task name and the new description 🧐"}

        success, msg = update_task_description(req.project_id, old_title, new_desc)
        return {"reply": msg}
    elif intent == "ADD_TODO":
        todo_info = extract_todo_info(user_message)

        title = todo_info["title"]
        desc = todo_info["description"]
        task_title = todo_info["task_title"]

        if not all([title, desc, task_title]):
            return {"reply": "Please provide todo title, description, and task name 🧐"}

        # 🔎 Tìm task ID theo title (bạn đã có service get_tasks_by_project)
        tasks = get_tasks_by_project(req.project_id)
        target_task = next((t for t in tasks if t.get("taskTitle", "").lower() == task_title.lower()), None)

        if not target_task:
            return {"reply": f"❌ Task '{task_title}' not found."}

        success, msg = add_todo_to_task(req.project_id, target_task["taskId"], title, desc)

        return {"reply": msg}
    elif intent == "DELETE_TODO":
        todo_info = extract_todo_delete_info(user_message)

        todo_title = todo_info["todo_title"]
        task_title = todo_info["task_title"]

        if not todo_title or not task_title:
            return {"reply": "Please specify which todo and which task you want to delete 🧐"}

        success, msg = delete_todo_from_task(req.project_id, task_title, todo_title)
        return {"reply": msg}
    else:
        data = None

    reply = build_response(intent, data)
    return {"reply": reply}
