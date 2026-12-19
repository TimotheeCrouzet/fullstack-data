# Plan d’implémentation — confirmation des demandes de réservation

**Fiche** : [fiche.md](fiche.md)
**Statut** : livré

## 1. Périmètre

US-01, US-02 et US-03 de la fiche. Les notifications restent hors périmètre.

## 2. Décisions techniques

- Ajouter une migration Alembic réversible sans modifier les anciennes migrations.
- Conserver les anciennes réservations `active` et utiliser `active` pour une demande acceptée.
- Verrouiller la ligne de l’annonce avec `SELECT ... FOR UPDATE` avant le contrôle des chevauchements, puis marquer la demande active dans la même transaction.
- Verrouiller aussi la réservation pendant les transitions et ne montrer une demande en attente ou refusée qu’à ses deux parties.
- En cas de downgrade, convertir les nouvelles valeurs `en_attente` et `refusee` en `annulee` avant de restaurer l’ancienne contrainte.
- Garder logique métier et autorisations dans `ReservationService`.

## 3. Fichiers et étapes

### Étape 1 — Schéma et migration

- **Fichiers** : `backend/app/models/reservation.py`, `backend/app/schemas/reservation.py`, nouvelle migration, `backend/tests/conftest.py`.
- **Changements** : nouveaux statuts et valeur par défaut `en_attente` ; préserver explicitement les réservations actives des fixtures.
- **Vérification** : migration upgrade/downgrade sur PostgreSQL de test.

### Étape 2 — Transitions métier et API

- **Fichiers** : `backend/app/repositories/reservation.py`, `backend/app/services/reservation.py`, `backend/app/routers/reservations.py`, `backend/tests/test_reservations.py`.
- **Changements** : accepter/refuser uniquement une demande en attente par le propriétaire ; verrouiller l’annonce puis revérifier sa disponibilité et les réservations actives ; autoriser l’emprunteur à annuler sa demande en attente.
- **Tests** : création en attente, acceptation/refus, droits, demande absente, transition interdite, demande chevauchante qui reste en attente après refus d’acceptation.

### Étape 3 — Parcours frontend

- **Fichiers** : `frontend/app/api_client.py`, `frontend/app/routers/reservations.py`, `frontend/app/routers/items.py`, `frontend/app/templates/items/detail.html`, `frontend/app/static/style.css`.
- **Changements** : affichage des nouveaux statuts, boutons d’acceptation/refus pour le propriétaire, annulation pour l’emprunteur, messages de résultat.
- **Vérification** : recette manuelle du parcours prêteur/emprunteur.

## 4. Traçabilité critères → tests

| Critère | Test |
|---|---|
| AC-01.1 | `test_creation_reservation_utilise_emprunteur_du_jeton` |
| AC-01.2, AC-02.2 | `test_demande_en_attente_chevauchante_est_creee_mais_ne_peut_pas_etre_acceptee` |
| AC-02.1 | `test_ac_04_1_proprietaire_peut_accepter_une_demande_sans_chevauchement` |
| AC-02.3 | `test_ac_04_2_proprietaire_peut_refuser_une_demande` |
| AC-02.4 | `test_ac_04_3_seul_le_proprietaire_peut_decider` |
| AC-02.5 | `test_ac_04_5_demande_traitee_ne_peut_pas_etre_traitee_a_nouveau` |
| AC-02.6 | `test_ac_04_6_demande_inexistante_ne_peut_pas_etre_acceptee` |
| AC-02.7 | `test_demande_non_confirmee_invisible_aux_autres_utilisateurs` |
| AC-03.1 | `test_ac_04_4_emprunteur_peut_annuler_sa_demande_en_attente` |
| AC-03.2 | `test_seul_emprunteur_peut_annuler_une_demande_en_attente` |
| Concurrence | `test_acceptations_concurrentes_ne_peuvent_pas_chevaucher` |

## 5. Migration et retour arrière

L’upgrade conserve toutes les lignes existantes et change uniquement la contrainte de statut et
la valeur par défaut. Le downgrade convertit les demandes en attente et refusées en annulées,
modifie la contrainte et restaure le défaut `active`. Les anciennes migrations ne sont pas
modifiées.

## 6. Recette manuelle

1. Se connecter comme emprunteur et demander un créneau ; vérifier le statut « En attente ».
2. Se connecter comme prêteur ; accepter la demande et vérifier le statut « Acceptée ».
3. Créer une demande chevauchante ; l’accepter et vérifier le conflit, puis constater qu’elle reste en attente.
4. Refuser une autre demande et vérifier le statut « Refusée ».
5. Se connecter comme emprunteur et annuler sa propre demande en attente.
6. Vérifier qu’un autre utilisateur connecté ne voit ni la demande ni son statut.
