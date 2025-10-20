def build_response(intent: str, data):
    if intent == "GET_PROJECT_PROGRESS":
        progress = data.get("progress", 0)
        return f"The current progress of the project is {progress}% ({data.get('done')}/{data.get('total')} tasks completed)."
    
    if intent == "GET_TASK_DONE":
        if not data:
            return "No task has been completed yet"
        names = [t.get("taskTitle", "Unknown") for t in data]
        return f"The completed tasks are: {', '.join(names)}."

    if intent == "GET_TASK_OVERDUE":
        if not data:
            return "No tasks are overdue 🎉"
        names = [t.get("taskTitle", "Unknown") for t in data]
        return f"There are {len(data)} task overdue: {', '.join(names)}."

    if intent == "GET_TASK_COUNT":
        return f"The total number of tasks in the project is {len(data)}."
    
    if intent == "GET_PROJECT_MEMBERS":
        members = data.get("members", [])
        if not members:
            return "This project has no members assigned yet."
        return f"The project members are: {', '.join(members)}."

    if intent == "GET_TASK_BY_MEMBER":
        if not data:
            return "No tasks are assigned to that member."
        return f"The tasks assigned are: {', '.join(data)}."
    
    if intent == "GET_MEMBER_TASKS":
        if isinstance(data, str):
            return data  # trả về thông báo lỗi (ví dụ “No member found…”)
        if not data:
            return "No tasks are assigned to that member."
        return f"The member is responsible for: {', '.join(data)}."
    
    if intent == "GET_ALL_TASKS":
        if not data:
            return "This project has no tasks yet."
        names = [t.get("taskTitle", "Untitled") for t in data]
        return "Here are all tasks in this project:\n" + "\n".join(f"- {name}" for name in names)
    
    if intent == "GET_TASK_DETAIL":
        if not data:
            return "I couldn’t find that task 🧐"
        title = data.get("taskTitle", "Unknown")
        desc = data.get("taskDescription", "No description provided")
        status = data.get("taskStatus", "Unknown")
        return f"Task **{title}**:\n📝 Description: {desc}\n📊 Status: {status}"

    elif intent == "GET_TEAM_VELOCITY":
        # data được trả về từ get_team_velocity(project_id)
        velocity = data.get("velocity", 0)
        avg_time = data.get("average_time", 0)
        done_this_week = data.get("done_this_week", 0)
        done_last_week = data.get("done_last_week", 0)
        progress_faster = data.get("progress_faster", False)

        # 🗣️ Tạo phần mô tả so sánh tiến độ
        compare_text = ""
        if done_last_week > 0:
            diff = done_this_week - done_last_week
            if diff > 0:
                compare_text = f"{diff} more than last week"
            elif diff < 0:
                compare_text = f"{abs(diff)} fewer than last week"
            else:
                compare_text = "the same as last week"
        else:
            compare_text = "an increase compared to last week" if done_this_week > 0 else "no change compared to last week"

        # 🧠 Tạo câu phản hồi tự nhiên
        if velocity == 0 and avg_time == 0:
            return "There isn't enough data to calculate the team's velocity yet."
        elif velocity == 0:
            return f"This week, no tasks were completed. The average completion time so far is around {avg_time} days."
        elif avg_time == 0:
            return f"This week, the team completed {velocity} tasks — {compare_text}."
        else:
            speed_text = "faster" if progress_faster else "slower" if done_this_week < done_last_week else "the same pace"
            return (
                f"This week, the team completed {velocity} tasks — {compare_text}. "
                f"The average completion time is about {avg_time} days per task, "
                f"which is {speed_text} than last week."
            )

    return "Sorry, I don't understand your request. 🤔."

def build_member_stats_response(stats, subtype, member_name=None):
    if not stats:
        return "No member data available."

    if subtype == "MOST_TASKS":
        top = max(stats, key=lambda x: x["totalTasks"])
        return f"{top['memberName']} has the most tasks ({top['totalTasks']} assigned)."

    if subtype == "MOST_COMPLETED":
        top = max(stats, key=lambda x: x["completedTasks"])
        return f"{top['memberName']} completed the most tasks ({top['completedTasks']} done)."

    if subtype == "OVERLOADED":
        overloaded = [s for s in stats if s["totalTasks"] >= 5]  # ví dụ >5 task
        if not overloaded:
            return "No one seems overloaded right now."
        names = [s["memberName"] for s in overloaded]
        return f"The following members are overloaded: {', '.join(names)}."

    if subtype == "NO_TASK":
        no_task = [s["memberName"] for s in stats if s["totalTasks"] == 0]
        if not no_task:
            return "All members have assigned tasks."
        return f"Members without tasks: {', '.join(no_task)}."

    if subtype == "PERFORMANCE":
        lines = [f"{s['memberName']}: {s['efficiency']}%" for s in stats]
        return "Member performance:\n" + "\n".join(lines)

    if subtype == "AVERAGE":
        avg = sum([s["completedTasks"] for s in stats]) / len(stats)
        return f"On average, each member has completed {avg:.1f} tasks."

    if subtype == "MOST_EFFICIENT":
        top = max(stats, key=lambda x: x["efficiency"])
        return f"{top['memberName']} is the most efficient with {top['efficiency']}% completion rate."

    if subtype == "SPECIFIC_MEMBER" and member_name:
        m = next((s for s in stats if s["memberName"].lower() == member_name.lower()), None)
        if not m:
            return f"I couldn’t find member {member_name}."
        task_titles = [t.get("taskTitle", "Untitled") for t in m.get("tasks", [])]
        return f"{member_name} is responsible for {m['totalTasks']} tasks: {', '.join(task_titles)}."

    return "Sorry, I couldn't calculate the stats."
