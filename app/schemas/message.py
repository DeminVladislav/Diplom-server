from pydantic import BaseModel, ConfigDict
from datetime import datetime
from .user import User


class MessageBase(BaseModel):
    content: str


class MessageCreate(MessageBase):
    chat_id: int


class MessageUpdate(MessageBase):
    content: str | None = None
    is_read: bool | None = None


class Message(MessageBase):
    id: int
    sender: User
    sent_at: datetime
    is_read: bool

    model_config = ConfigDict(from_attributes=True)


Message.model_rebuild()
