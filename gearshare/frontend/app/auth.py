import os
from typing import Annotated

from fastapi import Depends, Request, Response

from app.api_client import ApiError, api_client

COOKIE_TOKEN = "access_token"
COOKIE_REFRESH_TOKEN = "refresh_token"
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "true").lower() == "true"


def get_token(request: Request, response: Response) -> str | None:
    token = request.cookies.get(COOKIE_TOKEN)
    refresh_token = request.cookies.get(COOKIE_REFRESH_TOKEN)
    if token:
        try:
            api_client.me(token=token)
            return token
        except ApiError as exc:
            if exc.status_code != 401:
                raise
    if refresh_token:
        tokens = api_client.refresh(refresh_token)
        response.set_cookie(
            COOKIE_TOKEN, tokens["access_token"], max_age=tokens["expires_in"],
            httponly=True, secure=COOKIE_SECURE, samesite="lax"
        )
        response.set_cookie(
            COOKIE_REFRESH_TOKEN, tokens["refresh_token"],
            max_age=tokens["refresh_expires_in"], httponly=True,
            secure=COOKIE_SECURE, samesite="lax"
        )
        return tokens["access_token"]
    return token


Token = Annotated[str | None, Depends(get_token)]
