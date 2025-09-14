from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import datetime
from .user import User
from .message import Message


class ChatBase(BaseModel):
    pass


class ChatCreate(ChatBase):
    participant_ids: List[int]


class ChatUpdate(ChatBase):
    participant_ids: Optional[List[int]] = None


class ChatParticipant(BaseModel):
    user: User
    model_config = ConfigDict(from_attributes=True)


class Chat(ChatBase):
    id: int
    created_at: datetime
    participants: List[ChatParticipant] = []
    messages: List[Message] = []
    model_config = ConfigDict(from_attributes=True)


Chat.model_rebuild()
