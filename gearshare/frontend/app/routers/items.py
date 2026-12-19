from fastapi import APIRouter, Form, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.auth import Token
from app.templating import templates

router = APIRouter()


@router.get("/items", response_class=HTMLResponse)
def list_items_page(request: Request) -> HTMLResponse:
    items = api_client.list_items()
    return templates.TemplateResponse(request, "items/list.html", {"items": items})


@router.get("/items/new", response_class=HTMLResponse)
def new_item_page(request: Request) -> HTMLResponse:
    values = {"titre": "", "description": "", "tarif_jour": "", "disponible": False}
    return templates.TemplateResponse(request, "items/form.html", {"values": values})


@router.post("/items")
def create_item(
    request: Request,
    token: Token,
    titre: str = Form(),
    description: str = Form(default=""),
    tarif_jour: float = Form(),
    disponible: bool = Form(default=False),
) -> Response:
    values = {
        "titre": titre,
        "description": description,
        "tarif_jour": tarif_jour,
        "disponible": disponible,
    }
    try:
        item = api_client.create_item(
            {
                "titre": titre,
                "description": description or None,
                "tarif_jour": tarif_jour,
                "disponible": disponible,
            },
            token=token,
        )
    except ApiError as exc:
        if exc.status_code != 422:
            raise
        return templates.TemplateResponse(
            request,
            "items/form.html",
            {"values": values, "errors": exc.messages()},
            status_code=422,
        )
    return RedirectResponse(f"/items/{item['id']}", status_code=303)


@router.get("/items/{item_id}", response_class=HTMLResponse)
def item_detail_page(
    request: Request,
    item_id: int,
    token: Token,
    notice: str | None = Query(default=None),
) -> HTMLResponse:
    item = api_client.get_item(item_id)
    reservations = api_client.list_reservations(item_id, token=token)
    current_user = api_client.me(token=token)
    notices = {
        "created": "Demande envoyée au prêteur.",
        "accepted": "Demande acceptée.",
        "rejected": "Demande refusée.",
        "approval-conflict": "Ce créneau chevauche une autre réservation active.",
        "already-decided": "Cette demande a déjà été traitée.",
        "cancelled": "Réservation annulée.",
        "already-cancelled": "Cette réservation est déjà annulée.",
        "not-active": "Seule une réservation acceptée peut être clôturée.",
        "completed": "Prêt clôturé.",
        "review-created": "Votre avis a été enregistré.",
        "review-exists": "Un avis a déjà été déposé pour ce prêt.",
        "review-invalid": (
            "La note doit être un entier de 1 à 5 et le commentaire ne peut "
            "dépasser 1000 caractères."
        ),
    }
    return templates.TemplateResponse(
        request,
        "items/detail.html",
        {
            "item": item,
            "reservations": reservations,
            "current_user_id": current_user["id"],
            "notice": notices.get(notice),
        },
    )
