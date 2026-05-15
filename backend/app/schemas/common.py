from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str = Field(min_length=6, max_length=64)
    full_name: str | None = None
    bio: str | None = None

    @field_validator("password")
    @classmethod
    def validate_password_bcrypt_limit(cls, value: str) -> str:
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Password is too long for bcrypt (max 72 bytes)")
        return value


class UserUpdate(BaseModel):
    full_name: str | None = None
    bio: str | None = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: EmailStr
    full_name: str | None
    bio: str | None
    profile_image_url: str | None = None
    created_at: datetime


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

    @field_validator("password")
    @classmethod
    def validate_login_password_bcrypt_limit(cls, value: str) -> str:
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Password is too long for bcrypt (max 72 bytes)")
        return value


class PostCreate(BaseModel):
    content: str
    image_base64: str | None = None
    image_mime_type: str | None = None


class PostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    author_id: int
    author_username: str
    author_profile_image_url: str | None = None
    content: str
    image_url: str | None = None
    created_at: datetime
    likes_count: int = 0


class CommentCreate(BaseModel):
    content: str


class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    post_id: int
    author_id: int
    author_username: str
    content: str
    created_at: datetime


class ProfilePhotoUpdate(BaseModel):
    image_base64: str
    image_mime_type: str


class FollowOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    full_name: str | None


class NotificationOut(BaseModel):
    id: str
    user_id: int
    actor_id: int
    actor_username: str | None = None
    type: str
    post_id: int | None = None
    created_at: datetime
