from pydantic import BaseModel, EmailStr, Field, ConfigDict, model_validator
from typing import Optional, Self


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=72)


class UserData(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None


class UserCreate(UserLogin, UserData):
    password_repeat: str = Field(..., min_length=8, max_length=72)

    @model_validator(mode='after')
    def check_passwords_match(self) -> Self:
        if self.password != self.password_repeat:
            raise ValueError("Пароли не совпадают")
        return self


class UserOut(UserData):
    id: int
    email: EmailStr
    is_active: bool


class UserUpdate(UserData):
    model_config = ConfigDict(from_attributes=True)
