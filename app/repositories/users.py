from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.users import User, UserRegister
from app.core.security import get_password_hash, verify_password


async def create_user(session: AsyncSession, user_in: UserRegister) -> User:
    new_user = User(
        username=user_in.username,
        full_name=user_in.full_name,
        hashed_password=get_password_hash(user_in.password),
    )
    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)
    return new_user


async def get_user_by_username(session: AsyncSession, username: str) -> User | None:
    statement = select(User).where(User.username == username)
    result = await session.execute(statement)
    return result.scalar_one_or_none()


async def authenticate(session: AsyncSession, username: str, password: str) -> User | None:
    user_db = await get_user_by_username(session=session, username=username)
    if not user_db:
        return None
    if not verify_password(password, user_db.hashed_password):
        return None
    return user_db
