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
    "CREATE_TASK": [
        r"\b(create|add|make|new)\s+(task|mission|todo)\b",
        r"\btạo\s+(một\s+)?(task|công\s+việc)\b",
    ],
}

def match_by_regex(message: str):
    msg = message.lower()
    for intent, patterns in INTENT_KEYWORDS.items():
        for pattern in patterns:
            if re.search(pattern, msg):
                return intent
    return None
