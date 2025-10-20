import re

def extract_todo_info(message: str):
    """
    Trích xuất thông tin todo từ câu nói người dùng.
    Ví dụ:
    - "add a new todo with title first and description first td in task alo"
    - "tạo todo tiêu đề đọc sách mô tả buổi tối thuộc task học tập"
    """
    msg = message.lower().strip()

    title = None
    desc = None
    task_title = None

    # EN: title X
    m1 = re.search(r"title\s+([a-zA-ZÀ-ỹ0-9\s]+?)(?:\s+and|\s+description|$)", msg)
    if m1:
        title = m1.group(1).strip()

    # EN: description X
    m2 = re.search(r"description\s+([a-zA-ZÀ-ỹ0-9\s]+?)(?:\s+in|\s+of|\s+task|$)", msg)
    if m2:
        desc = m2.group(1).strip()

    # EN: in task X
    m3 = re.search(r"(?:in|of|thuộc)\s+task\s+([a-zA-ZÀ-ỹ0-9\s]+)$", msg)
    if m3:
        task_title = m3.group(1).strip()

    return {
        "title": title,
        "description": desc,
        "task_title": task_title,
    }

def extract_todo_delete_info(message: str):
    """
    Ví dụ:
    - delete todo first in task aloo
    - remove todo review from task report
    - xóa todo đọc lại trong task học bài
    """
    msg = message.lower().strip()

    # lấy title todo
    # m1 = re.search(r"(?:delete|remove|erase|discard|xóa)\s+(?:todo|subtask)\s+(.*?)\s+(?:in|from|thuộc)\s+(?:task|mission)\s+(.*)", msg)
    m1 = re.search(
        r"(?:delete|remove|erase|discard|xóa)\s+(?:the\s+)?(?:todo|subtask)\s+(?:named|called)?\s*['\"]?([a-zA-ZÀ-ỹ0-9\s]+?)['\"]?\s+(?:in|from|thuộc)\s+(?:task|mission)\s+(?:called|named)?\s*['\"]?([a-zA-ZÀ-ỹ0-9\s]+?)['\"]?$",
        msg
    )
    if m1:
        todo_title = m1.group(1).strip()
        task_title = m1.group(2).strip()
    else:
        todo_title = None
        task_title = None

    return {"todo_title": todo_title, "task_title": task_title}
