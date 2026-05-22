from pydantic import BaseModel
from typing import Dict, Any, Optional


class Message(BaseModel):
    sender: str
    receiver: str
    task_id: str
    msg_type: str
    content: Dict[str, Any]
    timestamp: Optional[str] = None