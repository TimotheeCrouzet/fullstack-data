from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.auth import Token
from app.templating import templates

router = APIRouter()


@router.post("/items/{item_id}/reservations", response_class=HTMLResponse)
def create_reservation(
    request: Request,
    item_id: int,
    token: Token,
    date_debut: str = Form(),
    date_fin: str = Form(),
) -> Response:
    try:
        api_client.create_reservation(
            {
                "item_id": item_id,
                "date_debut": date_debut,
                "date_fin": date_fin,
            },
            token=token,
        )
    except ApiError as exc:
        if exc.status_code not in {409, 422}:
            raise
        item = api_client.get_item(item_id)
        reservations = api_client.list_reservations(item_id, token=token)
        current_user = api_client.me(token=token)
        return templates.TemplateResponse(
            request,
            "items/detail.html",
            {
                "item": item,
                "reservations": reservations,
                "current_user_id": current_user["id"],
                "errors": exc.messages(),
                "values": {"date_debut": date_debut, "date_fin": date_fin},
            },
            status_code=exc.status_code,
        )
    return RedirectResponse(f"/items/{item_id}?notice=created", status_code=303)


@router.post("/reservations/{reservation_id}")
def cancel_reservation(
    reservation_id: int, token: Token, item_id: int = Form()
) -> RedirectResponse:
    try:
        api_client.cancel_reservation(reservation_id, token=token)
    except ApiError as exc:
        if exc.status_code != 409:
            raise
        return RedirectResponse(
            f"/items/{item_id}?notice=already-cancelled", status_code=303
        )
    return RedirectResponse(f"/items/{item_id}?notice=cancelled", status_code=303)


@router.post("/reservations/{reservation_id}/accept")
def accept_reservation(
    reservation_id: int, token: Token, item_id: int = Form()
) -> RedirectResponse:
    try:
        api_client.accept_reservation(reservation_id, token=token)
    except ApiError as exc:
        if exc.status_code == 409:
            return RedirectResponse(
                f"/items/{item_id}?notice=approval-conflict", status_code=303
            )
        raise
    return RedirectResponse(f"/items/{item_id}?notice=accepted", status_code=303)


@router.post("/reservations/{reservation_id}/reject")
def reject_reservation(
    reservation_id: int, token: Token, item_id: int = Form()
) -> RedirectResponse:
    try:
        api_client.reject_reservation(reservation_id, token=token)
    except ApiError as exc:
        if exc.status_code == 409:
            return RedirectResponse(
                f"/items/{item_id}?notice=already-decided", status_code=303
            )
        raise
    return RedirectResponse(f"/items/{item_id}?notice=rejected", status_code=303)


@router.post("/reservations/{reservation_id}/complete")
def complete_reservation(
    reservation_id: int, token: Token, item_id: int = Form()
) -> RedirectResponse:
    try:
        api_client.complete_reservation(reservation_id, token=token)
    except ApiError as exc:
        if exc.status_code != 409:
            raise
        return RedirectResponse(
            f"/items/{item_id}?notice=not-active", status_code=303
        )
    return RedirectResponse(f"/items/{item_id}?notice=completed", status_code=303)


@router.post("/reservations/{reservation_id}/avis")
def create_avis(
    reservation_id: int,
    token: Token,
    item_id: int = Form(),
    note: int = Form(),
    commentaire: str = Form(default=""),
) -> RedirectResponse:
    try:
        api_client.create_avis(
            reservation_id,
            {"note": note, "commentaire": commentaire or None},
            token=token,
        )
    except ApiError as exc:
        if exc.status_code == 409:
            return RedirectResponse(
                f"/items/{item_id}?notice=review-exists", status_code=303
            )
        if exc.status_code == 422:
            return RedirectResponse(
                f"/items/{item_id}?notice=review-invalid", status_code=303
            )
        raise
    return RedirectResponse(f"/items/{item_id}?notice=review-created", status_code=303)
