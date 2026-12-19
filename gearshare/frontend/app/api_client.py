import os
from decimal import Decimal
from typing import Any

import httpx


class ApiError(Exception):
    def __init__(self, status_code: int, detail: Any) -> None:
        super().__init__(f"{status_code}: {detail}")
        self.status_code = status_code
        self.detail = detail

    def messages(self) -> list[str]:
        if isinstance(self.detail, list):
            messages = []
            for error in self.detail:
                if not isinstance(error, dict):
                    messages.append(str(error))
                    continue
                location = error.get("loc") or []
                field = location[-1] if location else "champ"
                messages.append(f"{field}: {error.get('msg', 'Erreur de validation')}")
            return messages
        return [str(self.detail)]


class ApiClient:
    def __init__(self, base_url: str, timeout: float = 10) -> None:
        self._http = httpx.Client(base_url=base_url, timeout=timeout)

    def _send(
        self, method: str, url: str, *, token: str | None = None, **kwargs: Any
    ) -> Any:
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        try:
            response = self._http.request(method, url, headers=headers, **kwargs)
        except httpx.RequestError as exc:
            raise ApiError(503, "Le service est momentanément indisponible.") from exc
        if response.is_error:
            try:
                detail = response.json().get("detail")
            except ValueError:
                detail = response.text
            raise ApiError(response.status_code, detail)
        return response.json() if response.content else None

    def list_items(
        self,
        limit: int = 20,
        *,
        q: str | None = None,
        disponible: bool | None = None,
        tarif_min: Decimal | None = None,
        tarif_max: Decimal | None = None,
    ) -> list[dict[str, Any]]:
        params = {"limit": limit}
        params.update(
            {
                key: value
                for key, value in {
                    "q": q,
                    "disponible": disponible,
                    "tarif_min": tarif_min,
                    "tarif_max": tarif_max,
                }.items()
                if value is not None
            }
        )
        return self._send("GET", "/items", params=params)

    def get_item(self, item_id: int) -> dict[str, Any]:
        return self._send("GET", f"/items/{item_id}")

    def create_item(
        self, payload: dict[str, Any], *, token: str | None = None
    ) -> dict[str, Any]:
        return self._send("POST", "/items", token=token, json=payload)

    def update_item(
        self, item_id: int, payload: dict[str, Any], *, token: str | None = None
    ) -> dict[str, Any]:
        return self._send("PATCH", f"/items/{item_id}", token=token, json=payload)

    def delete_item(self, item_id: int, *, token: str | None = None) -> None:
        self._send("DELETE", f"/items/{item_id}", token=token)

    def list_reservations(
        self, item_id: int, *, token: str | None = None
    ) -> list[dict[str, Any]]:
        return self._send(
            "GET", "/reservations", token=token, params={"item_id": item_id}
        )

    def create_reservation(
        self, payload: dict[str, Any], *, token: str | None = None
    ) -> dict[str, Any]:
        return self._send("POST", "/reservations", token=token, json=payload)

    def cancel_reservation(
        self, reservation_id: int, *, token: str | None = None
    ) -> dict[str, Any]:
        return self._send(
            "PATCH",
            f"/reservations/{reservation_id}",
            token=token,
            json={"statut": "annulee"},
        )

    def accept_reservation(
        self, reservation_id: int, *, token: str | None = None
    ) -> dict[str, Any]:
        return self._send(
            "POST", f"/reservations/{reservation_id}/accept", token=token
        )

    def reject_reservation(
        self, reservation_id: int, *, token: str | None = None
    ) -> dict[str, Any]:
        return self._send(
            "POST", f"/reservations/{reservation_id}/reject", token=token
        )

    def complete_reservation(
        self, reservation_id: int, *, token: str | None = None
    ) -> dict[str, Any]:
        return self._send(
            "POST", f"/reservations/{reservation_id}/complete", token=token
        )

    def create_avis(
        self, reservation_id: int, payload: dict[str, Any], *, token: str | None = None
    ) -> dict[str, Any]:
        return self._send(
            "POST", f"/reservations/{reservation_id}/avis", token=token, json=payload
        )

    def me(self, *, token: str) -> dict[str, Any]:
        return self._send("GET", "/auth/me", token=token)

    def login(self, email: str, password: str) -> dict[str, Any]:
        return self._send(
            "POST",
            "/auth/login",
            data={"username": email, "password": password},
        )

    def refresh(self, refresh_token: str) -> dict[str, Any]:
        return self._send("POST", "/auth/refresh", json={"refresh_token": refresh_token})

    def logout(self, refresh_token: str) -> None:
        self._send("POST", "/auth/logout", json={"refresh_token": refresh_token})

    def register(
        self, email: str, password: str, display_name: str
    ) -> dict[str, Any]:
        return self._send(
            "POST",
            "/auth/register",
            json={"email": email, "password": password, "display_name": display_name},
        )


api_client = ApiClient(base_url=os.environ["API_BASE_URL"])
