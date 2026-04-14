from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, status

from backend.models.schemas import UserResponse
from backend.services.airtable_service import AirtableService
from backend.services.auth_service import decode_access_token


router = APIRouter()
airtable = AirtableService()


def get_current_user(authorization: Annotated[str | None, Header()] = None) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing token")
    token = authorization.split(" ", 1)[1]
    subject = decode_access_token(token)
    if not subject:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return subject


@router.get("/verify-user", response_model=UserResponse)
def verify_user(user_email: str = Depends(get_current_user)) -> UserResponse:
    user = airtable.get_user(user_email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    fields = user["fields"]
    return UserResponse(
        email=fields["email"],
        phone=fields["phone"],
        is_premium=bool(fields.get("is_premium", False)),
        premium_expires_at=fields.get("premium_expires_at"),
    )
