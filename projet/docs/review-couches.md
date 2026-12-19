# Review de la verticale `reservations`

| Point de contrôle | OK / KO | Ce que j'ai corrigé |
|---|---|---|
| Aucun SQL ni requête SQLAlchemy dans le router | OK | Le router appelle uniquement le service. |
| Aucune `HTTPException` dans le service | OK | Le service lève `NotFoundError` ou `ConflictError`. |
| Aucun `commit()` dans le repository | OK | Le commit reste dans la dépendance de session. |
| `response_model` sur les 4 routes | OK | Création, liste, détail et modification/annulation ont un schéma. |
| Schéma de lecture depuis SQLAlchemy, sans champ interne | OK | `ReservationRead` utilise `from_attributes=True` et n'expose que les champs de réservation. |
| Chevauchement couvre les cinq cas, y compris l'englobant | OK | Condition à deux comparaisons, vérifiée dans `cas-tests-chevauchement.md`. |
| Pas de f-string dans une requête SQL | OK | Les filtres sont construits avec les expressions SQLAlchemy et des paramètres. |
| Pas de N+1 sur `GET /reservations` | OK | La réponse ne sérialise pas la relation `item`, donc elle ne déclenche pas de chargement paresseux. |
| Migration relue, `downgrade()` testé | OK | Aucun changement aux modèles depuis la migration initiale ; `alembic check` ne détecte aucune opération. Le downgrade de la migration initiale et de l'exercice de renommage a été exécuté. |
| Aucune dépendance ajoutée sans justification | OK | Aucune dépendance supplémentaire. |
