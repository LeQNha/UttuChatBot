from services.firebase_instance import get_firestore_client
from datetime import datetime

db = get_firestore_client()

def add_todo_to_task(project_id, task_id, title, description):
    try:
        todos_ref = (
           db
            .collection("tasks")
            .document(task_id)
            .collection("todos")
        )

        todo_doc = todos_ref.document()
        todo_data = {
            "todoId": todo_doc.id,
            "todoTitle": title,
            "todoDescription": description,
            "todoStatus": False,
            "createdAt": datetime.now(),
        }
        todo_doc.set(todo_data)
        return True, f"✅ Added new todo '{title}' to task successfully."
    except Exception as e:
        return False, f"❌ Failed to add todo: {str(e)}"
    
def delete_todo_from_task(project_id, task_title, todo_title):
    try:
        tasks_ref = db.collection("tasks")
        task_query = tasks_ref.where("taskTitle", "==", task_title).limit(1).get()

        if not task_query:
            return False, f"❌ Task '{task_title}' not found."

        task_doc = task_query[0]
        todos_ref = tasks_ref.document(task_doc.id).collection("todos")
        todo_query = todos_ref.where("todoTitle", "==", todo_title).limit(1).get()

        if not todo_query:
            return False, f"❌ Todo '{todo_title}' not found in task '{task_title}'."

        todos_ref.document(todo_query[0].id).delete()
        return True, f"✅ Todo '{todo_title}' has been deleted from task '{task_title}'."
    except Exception as e:
        return False, f"❌ Failed to delete todo: {str(e)}"