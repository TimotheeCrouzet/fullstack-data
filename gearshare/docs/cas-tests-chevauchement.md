# Cas de test — chevauchement des réservations

Les intervalles sont considérés comme semi-ouverts : le jour de fin n'est pas inclus. L'item testé est disponible et possède une réservation active existante du **10 au 15 décembre 2026**. Les codes ont été obtenus en rejouant chaque demande contre l'API.

| Cas | Créneau existant | Créneau demandé | Attendu | Obtenu |
|---|---|---|---:|---:|
| Avant | 10–15 déc. | 1–5 déc. | 201 | 201 |
| Après | 10–15 déc. | 20–22 déc. | 201 | 201 |
| Chevauchement partiel au début | 10–15 déc. | 8–11 déc. | 409 | 409 |
| Chevauchement partiel à la fin | 10–15 déc. | 14–18 déc. | 409 | 409 |
| La demande englobe l'existant | 10–15 déc. | 8–18 déc. | 409 | 409 |
| Jointif | 10–15 déc. | 15–20 déc. | 201 | 201 |

La requête considère un conflit si `date_debut_existante < date_fin_demandee` et `date_fin_existante > date_debut_demandee`, en plus de filtrer les réservations actives du même item. Deux créneaux qui se touchent sans partager de journée ne sont donc pas en conflit.
