from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from app.api.deps import SessionDep, CurrentUser
from app.models.users import UserRegister, UserOut
from app.models.tokens import Token
from app.repositories.users import create_user, get_user_by_username, authenticate
from app.core.security import create_access_token

router = APIRouter(prefix="/auth", tags=["Аутентификация"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(session: SessionDep, user_in: UserRegister) -> UserOut:
    existing = await get_user_by_username(session=session, username=user_in.username)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пользователь с таким логином уже существует",
        )
    user = await create_user(session=session, user_in=user_in)
    return user


@router.post("/login", response_model=Token)
async def login(
    session: SessionDep, form_data: OAuth2PasswordRequestForm = Depends()
) -> Token:
    user = await authenticate(
        session=session, username=form_data.username, password=form_data.password
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(subject=user.username)
    return Token(access_token=access_token)


@router.get("/me", response_model=UserOut)
async def read_current_user(current_user: CurrentUser) -> UserOut:
    return current_user
