import os
from typing import Annotated

from fastapi import Depends, Request

COOKIE_TOKEN = "access_token"
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "true").lower() == "true"


def get_token(request: Request) -> str | None:
    return request.cookies.get(COOKIE_TOKEN)


Token = Annotated[str | None, Depends(get_token)]
