from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, Form, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.auth import Token
from app.templating import templates

router = APIRouter()


@router.get("/items", response_class=HTMLResponse)
def list_items_page(
    request: Request,
    q: str | None = Query(default=None, max_length=120),
    disponible: Literal["all", "true", "false"] = Query(default="all"),
    tarif_min: Decimal | None = Query(default=None, gt=0),
    tarif_max: Decimal | None = Query(default=None, gt=0),
) -> HTMLResponse:
    q = q.strip() if q and q.strip() else None
    filters = {
        "q": q,
        "disponible": None if disponible == "all" else disponible == "true",
        "tarif_min": tarif_min,
        "tarif_max": tarif_max,
    }
    filter_error = None
    if tarif_min is not None and tarif_max is not None and tarif_min > tarif_max:
        items = []
        filter_error = "Le tarif minimum doit être inférieur ou égal au tarif maximum."
    else:
        items = api_client.list_items(**filters)
    return templates.TemplateResponse(
        request,
        "items/list.html",
        {
            "items": items,
            "q": q or "",
            "disponible": disponible,
            "tarif_min": tarif_min or "",
            "tarif_max": tarif_max or "",
            "has_filters": any(value is not None for value in filters.values()),
            "filter_error": filter_error,
        },
    )


@router.get("/items/new", response_class=HTMLResponse)
def new_item_page(request: Request) -> HTMLResponse:
    values = {"titre": "", "description": "", "tarif_jour": "", "disponible": False}
    return templates.TemplateResponse(
        request, "items/form.html", {"values": values, "item_id": None}
    )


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


@router.get("/items/{item_id}/modifier", response_class=HTMLResponse)
def edit_item_page(request: Request, item_id: int, token: Token) -> HTMLResponse:
    item = api_client.get_item(item_id)
    current_user = api_client.me(token=token)
    if item["owner_id"] != current_user["id"]:
        raise ApiError(403, "Seul le propriétaire peut modifier cette annonce.")
    return templates.TemplateResponse(
        request,
        "items/form.html",
        {
            "values": item,
            "item_id": item_id,
        },
    )


@router.post("/items/{item_id}/modifier")
def update_item(
    request: Request,
    item_id: int,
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
        api_client.update_item(
            item_id,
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
            {"values": values, "item_id": item_id, "errors": exc.messages()},
            status_code=422,
        )
    return RedirectResponse(f"/items/{item_id}?notice=updated", status_code=303)


@router.post("/items/{item_id}/supprimer")
def delete_item(item_id: int, token: Token) -> Response:
    try:
        api_client.delete_item(item_id, token=token)
    except ApiError as exc:
        if exc.status_code != 409:
            raise
        return RedirectResponse(
            f"/items/{item_id}?notice=delete-blocked", status_code=303
        )
    return RedirectResponse("/items", status_code=303)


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
        "updated": "Annonce mise à jour.",
        "delete-blocked": (
            "Cette annonce a des réservations et ne peut pas être supprimée. "
            "Vous pouvez la rendre indisponible pour les nouveaux emprunts."
        ),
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
