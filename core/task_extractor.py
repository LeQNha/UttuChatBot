import re
from datetime import datetime

def extract_task_info(message: str):
    """
    Trích xuất thông tin task từ câu lệnh tự nhiên kiểu:
    'create a new task with title study description learn english due at 13:00 on 2025-10-20'
    """
    msg = message.lower()

    # 🏷️ Title — dừng khi gặp description hoặc due
    title_match = re.search(r"(?:title|called|named)\s+(.+?)(?:\s+(?:description|due)\b|$)", msg)
    title = title_match.group(1).strip().title() if title_match else "Untitled Task"

    # 📄 Description — dừng khi gặp due hoặc hết câu
    desc_match = re.search(r"(?:description|about|with description)\s+(.+?)(?:\s+due\b|$)", msg)
    description = desc_match.group(1).strip().capitalize() if desc_match else ""

    # ⏰ Due date/time
    due_match = re.search(
        r"(?:due|deadline)\s+(?:at\s+)?(\d{1,2}:\d{2})?\s*(?:on\s*)?(\d{4}[-/]\d{2}[-/]\d{2})",
        msg
    )

    due_date = None
    if due_match:
        time_part = due_match.group(1) or "00:00"
        date_part = due_match.group(2)
        due_date = datetime.strptime(f"{date_part} {time_part}", "%Y-%m-%d %H:%M")

    return {
        "taskTitle": title,
        "taskDescription": description,
        "taskDue": due_date,
    }
