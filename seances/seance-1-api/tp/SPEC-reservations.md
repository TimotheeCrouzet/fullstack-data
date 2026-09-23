# Ressource : reservations

Fichiers : `projet-demo/app/schemas/reservation.py`, `projet-demo/app/routers/reservations.py`  
Stockage : dictionnaire en mémoire dans le router, comme `items`

## Schémas

- `ReservationCreate` : `item_id` (entier >= 1), `date_debut` (date), `date_fin` (date)
- `ReservationRead` : `id`, `item_id`, `date_debut`, `date_fin`, `statut` (`active` ou `annulee`)

## Routes

Préfixe : `/reservations` — tag : `reservations`

- `POST ""` → `201`, `ReservationRead`. `422` si `date_fin <= date_debut`.
- `GET ""` → `200`, `list[ReservationRead]`. Query : `item_id` optionnel, `limit` (défaut `20`, maximum `100`).
- `GET "/{reservation_id}"` → `200`, `ReservationRead`. `404` si absente.
- `POST "/{reservation_id}/annuler"` → `200`, `ReservationRead` avec le statut `annulee`. `404` si absente, `409` si déjà annulée.

## Contraintes

- Aucun accès au stockage des `items`.
- `response_model` sur toutes les routes.
- La validation `date_fin > date_debut` est faite dans Pydantic, pas dans le router.
