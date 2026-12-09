import os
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

    def _send(self, method: str, url: str, **kwargs: Any) -> Any:
        try:
            response = self._http.request(method, url, **kwargs)
        except httpx.RequestError as exc:
            raise ApiError(503, "Le service est momentanément indisponible.") from exc
        if response.is_error:
            try:
                detail = response.json().get("detail")
            except ValueError:
                detail = response.text
            raise ApiError(response.status_code, detail)
        return response.json() if response.content else None

    def list_items(self, limit: int = 20) -> list[dict[str, Any]]:
        return self._send("GET", "/items", params={"limit": limit})

    def get_item(self, item_id: int) -> dict[str, Any]:
        return self._send("GET", f"/items/{item_id}")

    def create_item(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._send("POST", "/items", json=payload)

    def list_reservations(self, item_id: int) -> list[dict[str, Any]]:
        return self._send("GET", "/reservations", params={"item_id": item_id})

    def create_reservation(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._send("POST", "/reservations", json=payload)

    def cancel_reservation(self, reservation_id: int) -> dict[str, Any]:
        return self._send(
            "PATCH", f"/reservations/{reservation_id}", json={"statut": "annulee"}
        )


api_client = ApiClient(base_url=os.environ["API_BASE_URL"])
