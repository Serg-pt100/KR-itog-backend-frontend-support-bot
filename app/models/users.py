from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from pydantic import BaseModel, Field, field_validator
from app.models import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    full_name = Column(String(128), nullable=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    sessions = relationship("ChatSession", back_populates="user", cascade="all, delete-orphan")


class UserRegister(BaseModel):
    username: str = Field(min_length=2, max_length=64)
    full_name: str | None = Field(default=None, max_length=128)
    password: str = Field(min_length=4, max_length=64)

    @field_validator("username", "password")
    @classmethod
    def not_empty_or_spaces(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Поле не может состоять только из пробелов")
        return v.strip()


class UserOut(BaseModel):
    id: int
    username: str
    full_name: str | None = None
    is_active: bool = True

    model_config = {"from_attributes": True}
