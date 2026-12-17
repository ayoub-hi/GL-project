import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Role, User
from app.security import read_token

bearer = HTTPBearer(auto_error=False)


def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    error = HTTPException(401, "Please log in again")
    if credentials is None:
        raise error
    try:
        user_id = read_token(credentials.credentials)
    except (jwt.InvalidTokenError, ValueError):
        raise error from None
    user = db.get(User, user_id)
    if user is None:
        raise error
    return user


def require_roles(*roles: Role):
    def check(user: User = Depends(current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(403, "You are not allowed to do this")
        return user

    return check


staff = require_roles(Role.SECRETARY, Role.DOCTOR)
