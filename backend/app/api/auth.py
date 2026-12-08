from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from backend.app.core.security import (
    Token,
    TokenUser,
    authenticate_user,
    create_access_token,
    get_current_user,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/token", response_model=Token)
def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]) -> Token:
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
    token, expires_in = create_access_token(user["username"], user["roles"], user.get("department_id"))
    return Token(access_token=token, expires_in=expires_in, roles=user["roles"])


@router.get("/me", response_model=TokenUser)
def me(user: Annotated[TokenUser, Depends(get_current_user)]) -> TokenUser:
    return user


@router.post("/logout")
def logout() -> dict[str, str]:
    # Stateless JWT: client discards token. Endpoint exists for UX/audit symmetry.
    return {"status": "logged_out"}
