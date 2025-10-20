import re

INTENT_KEYWORDS = {
    "GET_PROJECT_PROGRESS": [
        # r"\b(tiến[\s\-]?độ)\b",
        # r"\b(progress|status|how.*project.*doing)\b"
        r"\b(tiến[\s\-]?độ)\b(?!.*(tuần|week|velocity|so sánh|compare))",
        r"\b(progress|status|how.*project.*doing)\b(?!.*(last|week|compare))"
    ],
    "GET_TASK_DONE": [
        r"\b(đã\s*(hoàn\s*thành)|done|completed)\b",
        r"\btasks?\s+(done|xong|hoàn\s*thành)\b"
    ],
    "GET_TASK_OVERDUE": [
        r"\b(trễ|hết\s*hạn|overdue|muộn|late)\b"
    ],
    "GET_TASK_COUNT": [
        r"\b(tổng|bao\s*nhiêu|how\s*many)\b.*\btasks?\b"
    ],
    "GET_TASK_PENDING": [
        r"\b(chưa\s*xong|pending|in\s*progress|đang\s*làm)\b"
    ],
    "GET_PROJECT_MEMBERS": [
        # Tiếng Việt
    r"\b(thành\s*viên\s*(nào)?\s*(trong|của)?\s*(dự\s*án|project)?|ai\s+tham\s+gia\s*(dự\s*án)?)\b",
    
    # Tiếng Anh
        r"\b(who\s+(are|is)\s+(the\s+)?members?)\b",          # who are the members
        r"\b(list|show|give)\s+(me\s+)?(the\s+)?members?\b",  # list members, show members
        r"\b(all\s+members?)\b",  
    ],
    "GET_TASK_BY_MEMBER": [
        r"\bwhat\s+tasks?\s+(\w+)\s+(is|are)?\s*assigned\s+to\b",  # what tasks Minh assigned to
        r"\btasks?\s+(of|for|to)\s+\w+\b",                        # tasks of Minh
        r"\btasks?\s+\w+\s+assigned\s+to\b",                      # tasks Minh assigned to
        r"\b(what|which)\s+tasks?\s+(is|are)\s+\w+\b",            # what tasks are Minh
    ],
    "GET_MEMBER_STATS": [
        r"\b(most\s+tasks?)\b",
        r"\b(completed\s+the\s+most)\b",
        r"\b(overloaded)\b",
        r"\b(without\s+(a\s+)?task)\b",
        r"\b(no\s+task)\b",
        r"\b(performance)\b",
        r"\b(average.*completed)\b",
        r"\b(efficient|productivity)\b",
        r"\b(tasks?\s+(of|for|to)\s+\w+)\b",
        r"\b(who\s+has\s+the\s+most\s+tasks?)\b",
        r"\b(which\s+member\s+is\s+overloaded)\b",
        r"\b(anyone\s+without\s+(a\s+)?task)\b",
        r"\b(performance\s+of\s+each\s+member)\b",
        r"\b(member\s+performance)\b",
        r"\b(most\s+productive|efficient)\b",
        r"\b(total\s+tasks?\s+(of|for)\s+\w+)\b",
        r"\b(tasks?\s+(that|which)\s+\w+\s+(is|are)\s+(doing|assigned))\b",
    ],
    "GET_MEMBER_TASKS": [
        r"\bwhat\s+tasks\s+(is|are)\s+(\w+)\s+(assigned|responsible)\s+for\b",
        r"\bwhich\s+tasks\s+(is|are)\s+(\w+)\s+(doing|working\s+on)\b"  
    ],
    "GET_TEAM_VELOCITY": [
        r"\bvelocity\b",
        r"\baverage\s+(time|duration|days?)\b",
        r"\bhow\s+long\s+(does|do)\s+(it|a\s+task)\s+take\b",
        r"\bcompletion\s+speed\b",
        r"\bprogress\s+(this\s+week|compared\s+to\s+last\s+week)\b",
        r"\bhow\s+many\s+tasks\s+(this\s+week|last\s+week)\b",
        r"\b(velocity|tốc[\s\-]?độ)\b",
        r"\b(compare.*(progress|speed|velocity).*(week|last|trước))\b",
        r"\b(so sánh.*(tuần|week))\b",
        r"\b(how.*(fast|quick|speed).*(team|project))\b",
        r"\b(hiệu[\s\-]?suất|performance|efficiency)\b"
    ],
    "GET_ALL_TASKS": [
        # Tiếng Anh
        r"\b(all\s+tasks?)\b",
        r"\b(list|show|give)\s+(me\s+)?(all\s+)?tasks?\b",
        r"\b(what\s+(are|is)\s+(the\s+)?tasks?)\b",
        r"\b(tasks?\s+(in|of)\s+(project|this\s+project))\b",

        # Tiếng Việt
        r"\b(tất\s*cả|toàn\s*bộ)\s+(task|công\s*việc)\b",
        r"\bliệt\s*kê\s+(tất\s*cả\s*)?(task|công\s*việc)\b",
        r"\bcác\s+(task|công\s*việc)\s*(trong|của)?\s*(dự\s*án|project)?\b",
    ],
    "GET_TASK_DETAIL": [
        # English
        r"\b(tell\s+me\s+about\s+task)\b",
        r"\b(show\s+(me\s+)?(details|information)\s+(of|about)\s+task)\b",
        r"\b(what\s+is\s+task\s+\w+\s+about)\b",
        r"\b(describe\s+task)\b",
        r"\b(task\s+\w+\s+(details|description))\b",

        # Vietnamese
        r"\b(cho\s+tôi\s+biết|nói\s+về|mô\s+tả)\s+(task|công\s+việc)\b",
        r"\b(thông\s+tin\s+(về|của)\s+(task|công\s+việc))\b",
    ],
    "GET_TASK_INCOMPLETE": [
        r"\b(incomplete\s+tasks?)\b",
        r"\b(tasks?\s+not\s+(done|completed))\b",
        r"\b(pending\s+tasks?)\b",
        r"\b(tasks?\s+chưa\s+(xong|hoàn\s+thành))\b",
    ],
    # "CREATE_TASK": [
    #     r"\b(create|add|make|new)\s+(task|mission|todo)\b",
    #     r"\btạo\s+(một\s+)?(task|công\s+việc)\b",
    # ],
    "CREATE_TASK": [
        # chỉ match "task" hoặc "mission" — KHÔNG match "todo"
        r"\b(create|add|make|new)\s+(task|mission)\b(?!\s*(todo|subtask))",
        r"\btạo\s+(một\s+)?(task|công\s+việc)\b(?!\s*(nhỏ|con|todo))",
    ],
    # "DELETE_TASK": [
    #     r"\b(delete|remove|erase|discard)\s+(task|todo|mission)\b",
    #     r"\bxóa\s+(task|công\s+việc)\b",
    # ],
    "DELETE_TASK": [
        # chỉ match khi KHÔNG có "todo" hoặc "subtask" sau đó
        r"\b(delete|remove|erase|discard)\s+(task|mission)\b(?!\s*(todo|subtask))",
        r"\bxóa\s+(task|công\s*việc)\b(?!\s*(nhỏ|con|todo))",
    ],
    # "UPDATE_TASK_TITLE": [
    #     r"\b(update|change|modify|edit)\s+(task|todo|mission)\b",
    #     r"\bcập\s*nhật\s+(task|công\s*việc)\b",
    # ],
    "UPDATE_TASK_TITLE": [
        # chỉ match khi có "title" hoặc "name"
        r"\b(update|change|modify|edit)\s+(task|todo|mission)\s+.*\b(title|name)\b",
        r"\bcập\s*nhật\s+(task|công\s*việc)\s+.*\b(tiêu\s*đề|tên)\b",
    ],
    "UPDATE_TASK_DESCRIPTION": [
        # match khi có "description" hoặc "desc"
        r"\b(update|change|modify|edit)\s+(task|todo|mission)\s+.*\b(description|desc)\b",
        r"\bcập\s*nhật\s+(task|công\s*việc)\s+.*\b(mô\s*tả|description)\b",
    ],
    "ADD_TODO": [
        r"\b(add|create|make|new)\s+(todo|subtask)\b",
        r"\btạo\s+(một\s+)?(todo|việc\s+nhỏ|việc\s+con)\b",
    ],
    "DELETE_TODO": [
        r"\b(delete|remove|discard|erase)\s+(todo|subtask)\b",
        r"\bxóa\s+(todo|việc\s+nhỏ|việc\s+con)\b",
    ],
}

def match_by_regex(message: str):
    msg = message.lower()
    for intent, patterns in INTENT_KEYWORDS.items():
        for pattern in patterns:
            if re.search(pattern, msg):
                return intent
    return None
