# Plan d’implémentation — gestion de ses annonces

**Fiche** : [fiche.md](fiche.md)  
**Statut** : livré

## 1. Rappel du périmètre

- US-01 : modification par le propriétaire.
- US-02 : retrait sûr d’une annonce.
- Hors plan : page « Mes annonces ».

## 2. Décisions retenues

- Réutiliser les endpoints `PATCH /items/{item_id}` et `DELETE /items/{item_id}` déjà présents.
- Conserver les réservations en refusant la suppression dès qu’un historique existe.
- Verrouiller l’annonce pendant sa suppression et lors d’une nouvelle réservation pour éviter une course concurrente.
- En cas d’historique, le propriétaire peut rendre l’annonce indisponible depuis le formulaire.

## 3. Étapes

### Étape 1 — Protéger l’historique

- Ajouter la vérification d’existence d’une réservation avant suppression.
- Sérialiser suppression et création de réservation avec un verrou sur l’annonce.
- Test : `test_ac_item_management_01_suppression_refusee_si_historique`.

### Étape 2 — Ajouter le parcours d’édition et de retrait

- Ajouter les méthodes `PATCH` et `DELETE` au client frontend.
- Ajouter le formulaire d’édition et les contrôles du propriétaire sur la page de détail.
- Afficher un message explicite si une annonce avec historique ne peut pas être supprimée.

## 4. Traçabilité critères → tests

| Critère | Test | Étape |
|---|---|---|
| AC-01.1 | Test manuel du formulaire frontend | 2 |
| AC-01.2 | `test_autre_utilisateur_ne_peut_pas_modifier_ou_supprimer_item` | 2 |
| AC-02.1 | `test_proprietaire_peut_modifier_ou_supprimer_item` | 1 |
| AC-02.2 | `test_ac_item_management_01_suppression_refusee_si_historique` | 1 |

## 5. Migration et retour arrière

- Aucune migration : aucun changement de schéma.
- Pour annuler la fonctionnalité, retirer le parcours frontend et le contrôle de suppression.

## 6. Recette manuelle

1. Se connecter avec le propriétaire d’une annonce et ouvrir son détail.
2. Modifier le titre ou le tarif et vérifier que les changements apparaissent.
3. Rendre indisponible une annonce avec réservations et vérifier que l’emprunt est désactivé.
4. Tenter de supprimer cette annonce et vérifier que l’historique est conservé avec un message explicite.
5. Supprimer une annonce sans réservation et vérifier le retour à la liste.
6. Se connecter avec un autre compte et vérifier que l’API refuse les modifications et suppressions.
