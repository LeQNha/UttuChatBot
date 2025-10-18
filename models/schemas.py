from pydantic import BaseModel

class ChatRequest(BaseModel):
    project_id: str
    user_id: str
    message: str
    sender_role: str = "Member"
