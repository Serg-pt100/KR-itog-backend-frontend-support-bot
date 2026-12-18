from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.chat import ChatSession, Message


async def create_chat_session(session: AsyncSession, user_id: int) -> ChatSession:
    chat_session = ChatSession(user_id=user_id)
    session.add(chat_session)
    await session.commit()
    await session.refresh(chat_session)
    return chat_session


async def get_chat_session(session: AsyncSession, session_id: int) -> ChatSession | None:
    return await session.get(ChatSession, session_id)


async def add_message(
    session: AsyncSession, session_id: int, sender: str, text: str
) -> Message:
    msg = Message(session_id=session_id, sender=sender, text=text)
    session.add(msg)
    await session.commit()
    await session.refresh(msg)
    return msg


async def get_session_messages(session: AsyncSession, session_id: int) -> list[Message]:
    statement = (
        select(Message)
        .where(Message.session_id == session_id)
        .order_by(Message.created_at.asc(), Message.id.asc())
    )
    result = await session.execute(statement)
    return list(result.scalars().all())
