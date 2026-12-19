from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.auth import COOKIE_REFRESH_TOKEN, COOKIE_SECURE, COOKIE_TOKEN
from app.templating import templates

router = APIRouter()


def chemin_local(cible: str | None) -> str:
    if cible and cible.startswith("/") and not cible.startswith(("//", "/\\")):
        return cible
    return "/items"


@router.get("/connexion", response_class=HTMLResponse)
def connexion_page(
    request: Request, suivant: str | None = None, inscription: str | None = None
) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "auth/connexion.html",
        {"suivant": suivant, "inscription_reussie": inscription == "ok"},
    )


@router.post("/connexion")
def connexion(
    request: Request,
    email: Annotated[str, Form()],
    password: Annotated[str, Form()],
    suivant: Annotated[str | None, Form()] = None,
) -> Response:
    try:
        jeton = api_client.login(email, password)
    except ApiError as exc:
        if exc.status_code != 401:
            raise
        return templates.TemplateResponse(
            request,
            "auth/connexion.html",
            {
                "erreur": "Email ou mot de passe incorrect.",
                "saisie": {"email": email},
                "suivant": suivant,
            },
            status_code=401,
        )

    response = RedirectResponse(chemin_local(suivant), status_code=303)
    response.set_cookie(
        COOKIE_TOKEN,
        jeton["access_token"],
        max_age=jeton["expires_in"],
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
    )
    response.set_cookie(
        COOKIE_REFRESH_TOKEN, jeton["refresh_token"],
        max_age=jeton["refresh_expires_in"], httponly=True,
        secure=COOKIE_SECURE, samesite="lax"
    )
    return response


@router.post("/deconnexion")
def deconnexion(request: Request) -> RedirectResponse:
    refresh_token = request.cookies.get(COOKIE_REFRESH_TOKEN)
    if refresh_token:
        try:
            api_client.logout(refresh_token)
        except ApiError:
            pass
    response = RedirectResponse("/items", status_code=303)
    response.delete_cookie(COOKIE_TOKEN)
    response.delete_cookie(COOKIE_REFRESH_TOKEN)
    return response


@router.get("/inscription", response_class=HTMLResponse)
def inscription_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "auth/inscription.html",
        {"saisie": {"email": "", "display_name": ""}},
    )


@router.post("/inscription")
def inscription(
    request: Request,
    email: Annotated[str, Form()],
    password: Annotated[str, Form()],
    display_name: Annotated[str, Form()],
) -> Response:
    try:
        api_client.register(email, password, display_name)
    except ApiError as exc:
        if exc.status_code not in {409, 422}:
            raise
        message = (
            "Un compte existe déjà avec cet email."
            if exc.status_code == 409
            else "Vérifiez les informations saisies."
        )
        return templates.TemplateResponse(
            request,
            "auth/inscription.html",
            {
                "erreur": message,
                "errors": exc.messages() if exc.status_code == 422 else [],
                "saisie": {"email": email, "display_name": display_name},
            },
            status_code=exc.status_code,
        )
    return RedirectResponse("/connexion?inscription=ok", status_code=303)
