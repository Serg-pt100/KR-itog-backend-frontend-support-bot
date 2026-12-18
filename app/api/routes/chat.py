from fastapi import APIRouter, HTTPException, Path, status
from app.api.deps import SessionDep, CurrentUser
from app.models.chat import SessionOut, MessageCreate, MessageOut, ChatExchangeOut
from app.repositories.chat import (
    create_chat_session,
    get_chat_session,
    add_message,
    get_session_messages,
)
from app.services.bot import generate_bot_reply

router = APIRouter(prefix="/chat", tags=["Чат-бот поддержки"])


@router.post("/session", response_model=SessionOut, status_code=status.HTTP_201_CREATED)
async def create_session(session: SessionDep, current_user: CurrentUser) -> SessionOut:
    return await create_chat_session(session=session, user_id=current_user.id)


@router.post("/message", response_model=ChatExchangeOut)
async def send_message(
    session: SessionDep, current_user: CurrentUser, payload: MessageCreate
) -> ChatExchangeOut:
    chat_session = await get_chat_session(session=session, session_id=payload.session_id)
    if not chat_session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Сессия диалога не найдена",
        )
    if chat_session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет доступа к чужой сессии диалога",
        )

    user_msg = await add_message(
        session=session,
        session_id=chat_session.id,
        sender="user",
        text=payload.text,
    )
    bot_text = generate_bot_reply(payload.text)
    bot_msg = await add_message(
        session=session,
        session_id=chat_session.id,
        sender="bot",
        text=bot_text,
    )
    return ChatExchangeOut(user_message=user_msg, bot_message=bot_msg)


@router.get("/history/{session_id}", response_model=list[MessageOut])
async def get_history(
    session: SessionDep,
    current_user: CurrentUser,
    session_id: int = Path(gt=0, description="Идентификатор сессии"),
) -> list[MessageOut]:
    chat_session = await get_chat_session(session=session, session_id=session_id)
    if not chat_session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Сессия диалога не найдена",
        )
    if chat_session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет доступа к истории чужой сессии",
        )
    return await get_session_messages(session=session, session_id=session_id)
