# Review de `reservations`

| Point de contrôle | OK / KO | Ce que j'ai corrigé |
|---|---|---|
| Les codes de statut correspondent à la spec (201, 404, 409) | OK | — |
| `response_model` présent sur les 4 routes | OK | — |
| La validation `date_fin > date_debut` est bien dans le schéma Pydantic | OK | — |
| Le router n'accède pas au stockage de `items` | OK | — |
| Pas d'`async def` sans `await` | OK | — |
| Aucune dépendance ajoutée dans `requirements.txt` (ou justifiée) | OK | — |
| Les routes littérales sont déclarées avant les routes paramétrées | OK | La route `/annuler` est déclarée avant `/{reservation_id}`. |
| Le code renvoie une réponse cohérente pour `POST /reservations/999/annuler` | OK | La route renvoie `404` avec un détail explicite. |

## Vérification

La validation croisée lève une `ValueError` dans `ReservationCreate`, donc FastAPI renvoie `422`.
L'annulation d'une réservation déjà annulée renvoie `409`.
