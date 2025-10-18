{
 "cells": [
  {
   "cell_type": "code",
   "execution_count": null,
   "id": "d8ff3ef1-418e-4f7f-ae1f-ba1db3adffb5",
   "metadata": {},
   "outputs": [],
   "source": [
    "# chatbot_api.py\n",
    "from fastapi import FastAPI, Request\n",
    "from pydantic import BaseModel\n",
    "\n",
    "app = FastAPI()\n",
    "\n",
    "class ChatRequest(BaseModel):\n",
    "    project_id: str\n",
    "    user_id: str\n",
    "    message: str\n",
    "\n",
    "@app.post(\"/chatbot/reply\")\n",
    "async def chatbot_reply(req: ChatRequest):\n",
    "    user_message = req.message.strip().lower()\n",
    "\n",
    "    # (Bạn có thể thay bằng model AI, hoặc logic riêng)\n",
    "    if \"hello\" in user_message:\n",
    "        reply = \"Hello, what can i help you?\"\n",
    "    else:\n",
    "        reply = f\"I have receive your message: {req.message}\"\n",
    "\n",
    "    return {\"reply\": reply}\n"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3 (ipykernel)",
   "language": "python",
   "name": "python3"
  },
  "language_info": {
   "codemirror_mode": {
    "name": "ipython",
    "version": 3
   },
   "file_extension": ".py",
   "mimetype": "text/x-python",
   "name": "python",
   "nbconvert_exporter": "python",
   "pygments_lexer": "ipython3",
   "version": "3.12.2"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 5
}
