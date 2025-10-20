import re
from datetime import datetime

def _try_parse_datetime(date_str: str, time_str: str | None):
    """Try several date formats. Return datetime or None."""
    if not date_str:
        return None
    # Normalize separators
    date_norm = date_str.replace("/", "-")
    time_norm = time_str or "00:00"
    # try formats
    fmts = ["%Y-%m-%d %H:%M", "%d-%m-%Y %H:%M", "%Y-%m-%d %H:%M:%S", "%d-%m-%Y %H:%M:%S"]
    for fmt in fmts:
        try:
            return datetime.strptime(f"{date_norm} {time_norm}", fmt)
        except ValueError:
            continue
    return None

def extract_task_info(message: str):
    """
    Extracts taskTitle, taskDescription, taskDue from natural language commands.
    Examples it should handle:
      - "create a new task with title hmmm description siuu due at 10:00 on 20-10-2025"
      - "create task called Buy milk description 2 liters due 2025-10-20 at 09:00"
    """
    text = message.strip()

    # Title: capture after "title" / "called" / "named" (non-greedy), stop at next keyword description/due/deadline or end
    title_pat = re.compile(
        r"(?:\btitle\b|\bcalled\b|\bnamed\b)\s+(.+?)(?=\s+(?:\bdescription\b|\bdue\b|\bdeadline\b|$))",
        flags=re.IGNORECASE | re.DOTALL
    )
    title_match = title_pat.search(text)
    if title_match:
        title = title_match.group(1).strip()
    else:
        # fallback: if user wrote "create a new task with ..." but no explicit title keyword,
        # we can try to grab after "task" + "with" up to description/due
        fallback_pat = re.compile(r"\btask\b(?:\s+with\b)?\s+(.+?)(?=\s+(?:\bdescription\b|\bdue\b|\bdeadline\b|$))", flags=re.IGNORECASE | re.DOTALL)
        fallback_match = fallback_pat.search(text)
        title = fallback_match.group(1).strip() if fallback_match else "Untitled Task"

    # Description: capture after "description" / "about" / "with description"
    desc_pat = re.compile(
        r"(?:\bdescription\b|\babout\b|\bwith description\b)\s+(.+?)(?=\s+(?:\bdue\b|\bdeadline\b|$))",
        flags=re.IGNORECASE | re.DOTALL
    )
    desc_match = desc_pat.search(text)
    description = desc_match.group(1).strip() if desc_match else ""

    # Due: accept time (HH:MM) optional and date in either YYYY-MM-DD or DD-MM-YYYY (slashes accepted)
    due_pat = re.compile(
        r"(?:\bdue\b|\bdeadline\b)\s*(?:at\s*)?(?:(\d{1,2}:\d{2}))?\s*(?:on\s*)?(\d{4}[-/]\d{2}[-/]\d{2}|\d{2}[-/]\d{2}[-/]\d{4})",
        flags=re.IGNORECASE
    )
    due_match = due_pat.search(text)
    due_date = None
    if due_match:
        time_part = due_match.group(1)  # may be None
        date_part = due_match.group(2)
        due_date = _try_parse_datetime(date_part, time_part)

    # Final normalization: keep the title and description as user typed (no forced Title-casing)
    return {
        "taskTitle": title if title else "Untitled Task",
        "taskDescription": description,
        "taskDue": due_date,
    }

def extract_task_title_for_detail(message: str):
    """
    Trích xuất tên task từ các câu hỏi về chi tiết, ví dụ:
      - tell me about task aloo
      - show details of task buy milk
      - thông tin task học bài
      - chi tiết công việc báo cáo tuần
    Trả về: 'aloo' hoặc 'buy milk' ...
    """
    msg = message.lower().strip()

    # 🎯 Các pattern phổ biến
    patterns = [
        # English
        r"(?:tell|show|give)\s+(?:me\s+)?(?:about|details\s+of)\s+(?:task|mission)\s+(.+)",
        r"(?:what\s+is|what's)\s+(?:the\s+)?(?:task|mission)\s+(.+)",
        r"(?:info|information)\s+(?:about\s+)?(?:task|mission)\s+(.+)",

        # Vietnamese
        r"(?:thông\s*tin|chi\s*tiết)\s+(?:về\s+)?(?:task|công\s*việc)\s+(.+)",
        r"(?:cho\s+tôi\s+biết|hiển\s+thị|xem)\s+(?:thông\s*tin\s+)?(?:task|công\s*việc)\s+(.+)",
        r"(?:task|công\s*việc)\s+(.+)",  # fallback: “task alo”
    ]

    for pat in patterns:
        match = re.search(pat, msg, re.IGNORECASE)
        if match:
            title = match.group(1).strip().strip("'\"")
            # loại bỏ các từ dư cuối như 'please' hoặc dấu câu
            title = re.sub(r"[?.!]+$", "", title)
            return title

    return None

def extract_task_title_for_delete(message: str):
    """
    Tìm tên task cần xóa trong câu, ví dụ:
    'delete task alo' → alo
    'remove task called buy milk' → buy milk
    """
    msg = message.lower().strip()
    
    # bắt theo các pattern phổ biến
    match = re.search(r"(?:delete|remove|erase|discard)\s+(?:task|todo|mission)\s+(?:called|named)?\s*['\"]?([\w\s\-]+)['\"]?", msg)
    if match:
        return match.group(1).strip()
    return None

def extract_task_update_info(message: str):
    """
    Trích xuất tên task và title mới từ câu lệnh như:
      - update task alo title to alooo
      - change task called buy milk title to purchase milk
    Trả về {"old_title": ..., "new_title": ...}
    """
    msg = message.lower().strip()

    # 🎯 Tìm task gốc — dừng trước "title", "name", hoặc "to"
    match = re.search(
        r"(?:update|change|modify|edit)\s+(?:task|todo|mission)\s+(?:called|named)?\s*([\w\s\-]+?)(?:\s+(?:title|name)\b|$)",
        msg
    )
    old_title = match.group(1).strip() if match else None

    # ✏️ Tìm title mới
    new_title_match = re.search(
        r"(?:title|name)\s+(?:to|as)\s+['\"]?([\w\s\-]+)['\"]?",
        msg
    )
    new_title = new_title_match.group(1).strip() if new_title_match else None

    return {"old_title": old_title, "new_title": new_title}

def extract_task_description_update_info(message: str):
    """
    Trích xuất tên task và description mới từ câu lệnh như:
      - change task alo description to huhu
      - update task called buy milk description to remember to buy 2 liters
    Trả về {"old_title": ..., "new_description": ...}
    """
    msg = message.lower().strip()

    # 🏷️ Bắt tên task — dừng trước từ khóa 'description'
    match = re.search(
        r"(?:update|change|modify|edit)\s+(?:task|todo|mission)\s+(?:called|named)?\s*([\w\s\-]+?)(?:\s+(?:description|details)\b|$)",
        msg
    )
    old_title = match.group(1).strip() if match else None

    # 📄 Bắt description mới
    desc_match = re.search(
        r"(?:description|details)\s+(?:to|as)\s+['\"]?(.+?)['\"]?$",
        msg
    )
    new_description = desc_match.group(1).strip() if desc_match else None

    return {"old_title": old_title, "new_description": new_description}

def extract_task_title_for_members(text: str) -> str:
    """
    Trích xuất tên task từ câu hỏi về thành viên phụ trách task.
    Ví dụ:
        "who responsible for task siuu" → "siuu"
        "ai đang làm task báo cáo" → "báo cáo"
        "show members in task hmmm" → "hmmm"
    """
    text = text.lower().strip()

    # Các mẫu tiếng Anh
    patterns = [
        r"task\s+([a-zA-Z0-9_ -]+)",             # task siuu
        r"for\s+task\s+([a-zA-Z0-9_ -]+)",       # for task siuu
        r"in\s+task\s+([a-zA-Z0-9_ -]+)",        # in task siuu
        r"on\s+task\s+([a-zA-Z0-9_ -]+)",        # on task siuu
    ]

    # Các mẫu tiếng Việt
    vi_patterns = [
        r"task\s+([a-zA-Z0-9_à-ỹÀ-Ỹ ]+)",        # task báo cáo
        r"công\s*việc\s+([a-zA-Z0-9_à-ỹÀ-Ỹ ]+)", # công việc báo cáo
    ]

    for p in patterns + vi_patterns:
        match = re.search(p, text)
        if match:
            return match.group(1).strip()

    return ""
