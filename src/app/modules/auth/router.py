from fastapi import APIRouter, HTTPException, Response, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.exc import IntegrityError
from sqlmodel import select

from app.api.deps import CurrentUser, SessionDep
from app.core.config import settings
from app.core.security import clear_login_cookie, issue_login_cookie
from app.models import User
from app.modules.users.schemas import UserRead

router = APIRouter(prefix="/auth", tags=["auth"])


class DevLoginRequest(BaseModel):
    email: EmailStr
    name: str | None = None


class LoginResponse(BaseModel):
    user: UserRead


@router.post("/dev-login", response_model=LoginResponse)
def dev_login(payload: DevLoginRequest, response: Response, session: SessionDep) -> LoginResponse:
    if not settings.AUTH_ENABLE_DEV_LOGIN or settings.ENVIRONMENT.lower() == "production":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Development login is disabled",
        )

    email = payload.email.lower()
    user = session.exec(select(User).where(User.email == email)).first()
    if user is None:
        user = User(email=email, name=payload.name)
        session.add(user)
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            user = session.exec(select(User).where(User.email == email)).one()
        else:
            session.refresh(user)
    elif payload.name and payload.name != user.name:
        user.name = payload.name
        session.add(user)
        session.commit()
        session.refresh(user)

    issue_login_cookie(response, user.id)
    return LoginResponse(user=UserRead.model_validate(user))


@router.get("/session", response_model=UserRead)
def read_session(current_user: CurrentUser) -> User:
    return current_user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response) -> None:
    clear_login_cookie(response)
