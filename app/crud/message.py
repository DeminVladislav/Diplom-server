from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func
from sqlalchemy.orm import joinedload

from app.models import Message
from app.schemas.message import MessageCreate, MessageUpdate


# Создание сообщения
async def create_message(db: AsyncSession, message: MessageCreate, sender_id: int):
    db_message = Message(
        content=message.content,
        sender_id=sender_id,
        chat_id=message.chat_id
    )
    db.add(db_message)
    await db.commit()
    await db.refresh(db_message)
    result = await db.execute(select(Message).
                              options(joinedload(Message.sender, innerjoin=False).noload('*')).
                              options(joinedload(Message.chat, innerjoin=False).noload('*')).
                              filter(Message.id == db_message.id))
    db_message = result.scalars().first()
    return db_message


# Получение сообщения по ID
async def get_message(db: AsyncSession, message_id: int):
    result = await db.execute(select(Message).
                              options(joinedload(Message.sender, innerjoin=False).noload('*')).
                              options(joinedload(Message.chat, innerjoin=False).noload('*')).
                              filter(Message.id == message_id))
    return result.scalars().first()


# Получение списка сообщений с пагинацией
async def get_messages(db: AsyncSession, chat_id: int):
    result = await db.execute(select(Message).
                              options(joinedload(Message.sender, innerjoin=False).noload('*')).
                              options(joinedload(Message.chat, innerjoin=False).noload('*')).
                              filter(Message.chat_id == chat_id))
    return result.unique().scalars().all()


# Обновление сообщения
async def update_message(db: AsyncSession, message_id: int, message: MessageUpdate):
    db_message = await get_message(db, message_id)
    if db_message:
        if message.content is not None:
            db_message.content = message.content
        if message.is_read is not None:
            db_message.is_read = message.is_read
        await db.commit()
        await db.refresh(db_message)
    return db_message


# Удаление сообщения
async def delete_message(db: AsyncSession, message_id: int):
    db_message = await get_message(db, message_id)
    if db_message:
        await db.delete(db_message)
        await db.commit()
    return db_message

