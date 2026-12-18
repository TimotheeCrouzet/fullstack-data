# Plan d’implémentation — avis sur les prêts terminés

**Fiche** : [fiche.md](fiche.md)  
**Statut** : validé

## 1. Rappel du périmètre

- User stories couvertes par ce plan : US-01, US-02, US-03.
- Hors plan : modification/suppression d’avis, notation de l’emprunteur, modération, tri par note.

## 2. Décisions retenues

- Le prêteur clôture explicitement une réservation `active` ; seul le propriétaire de l’annonce peut le faire.
- Un seul avis par réservation, créé par son emprunteur après clôture ; avis non modifiable.
- Une note entière de 1 à 5 et un commentaire facultatif (maximum 1000 caractères).
- La table `avis` a une contrainte `UNIQUE` nommée sur `reservation_id`, une contrainte `CHECK` nommée sur la note et une clé étrangère avec suppression en cascade.
- La création de la table et le `downgrade` sont dans une migration nouvelle ; aucune migration existante n’est modifiée.
- La moyenne et le nombre sont des champs calculés dans la lecture de l’annonce, sans stockage.
- Les autorisations et règles métier sont dans les services ; `401` anonyme, `403` rôle incorrect, `404` réservation absente, `409` état/doublon, `422` données invalides.

## 3. Étapes

### Étape 1 — Clôturer une réservation par le prêteur

- **Objectif** : ajouter la transition `active` → `terminee`, réservée au propriétaire de l’annonce.
- **Fichiers touchés** : `backend/app/services/reservation.py`, `backend/app/routers/reservations.py`, `backend/tests/test_reservations.py`.
- **Changements** : service de clôture avec vérification d’existence, propriété et statut ; route protégée ; garder l’annulation existante.
- **Tests à écrire** : `test_ac_01_1...` clôture ; `test_ac_01_2...` anonyme ; `test_ac_01_3...` non-propriétaire ; `test_ac_01_4...` absente ; `test_ac_01_5...` statut non actif.
- **Critères d’acceptation couverts** : AC-01.1 à AC-01.5.
- **Vérification** : `docker compose run --rm backend pytest -k 'test_ac_01_'`.

### Étape 2 — Ajouter la table des avis et sa migration

- **Objectif** : persister un avis par réservation avec les invariants garantis par PostgreSQL.
- **Fichiers touchés** : `backend/app/models/avis.py`, `backend/app/models/__init__.py`, nouvelle migration `backend/alembic/versions/*_avis.py`, `backend/tests/test_avis.py`.
- **Changements** : table `avis`, FK vers `reservations`, `UNIQUE (reservation_id)` nommée, `CHECK (note BETWEEN 1 AND 5)` nommé, `downgrade` qui supprime la table ; aucun changement aux données existantes.
- **Tests à écrire** : assertions de contraintes et création/suppression de schéma pour la migration.
- **Critères d’acceptation couverts** : support de persistance d’AC-02.1, AC-02.5 et AC-02.6.
- **Vérification** : `docker compose run --rm backend pytest -k avis`.

### Étape 3 — Créer un avis selon les règles métier

- **Objectif** : ajouter schémas, repository et service pour créer un avis uniquement par l’emprunteur d’un prêt terminé.
- **Fichiers touchés** : `backend/app/schemas/avis.py`, `backend/app/repositories/avis.py`, `backend/app/services/avis.py`, `backend/app/models/avis.py`, `backend/tests/test_avis.py`.
- **Changements** : validation Pydantic note/commentaire ; recherche réservation et avis existant ; règles d’existence, d’état, d’auteur et d’unicité dans le service.
- **Tests à écrire** : `test_ac_02_1...`, `test_ac_02_3...`, `test_ac_02_4...`, `test_ac_02_5...`, `test_ac_02_6...`, `test_ac_02_7...`.
- **Critères d’acceptation couverts** : AC-02.1, AC-02.3 à AC-02.7.
- **Vérification** : `docker compose run --rm backend pytest -k 'test_ac_02_'`.

### Étape 4 — Exposer la création d’avis

- **Objectif** : exposer le service par une route protégée utilisant l’identité du jeton.
- **Fichiers touchés** : `backend/app/routers/avis.py`, `backend/app/main.py`, `backend/tests/test_avis.py`.
- **Changements** : route `POST /reservations/{reservation_id}/avis`, réponse `201`, authentification via `CurrentUser` ; aucun identifiant d’auteur dans le corps.
- **Tests à écrire** : `test_ac_02_2...` anonyme et tests HTTP associés aux critères métier.
- **Critères d’acceptation couverts** : AC-02.1 à AC-02.7 (API intégrée).
- **Vérification** : `docker compose run --rm backend pytest -k 'test_ac_02_'`.

### Étape 5 — Calculer la réputation à la lecture de l’annonce

- **Objectif** : exposer sur chaque annonce la moyenne des notes et le nombre d’avis calculés à la lecture.
- **Fichiers touchés** : `backend/app/repositories/item.py`, `backend/app/schemas/item.py`, `backend/app/services/item.py`, `backend/tests/test_avis.py`.
- **Changements** : agrégation moyenne et compte sans persistance des résultats ; valeurs définies à `null` et `0` pour une annonce sans avis.
- **Tests à écrire** : `test_ac_03_1...` moyenne et nombre ; `test_ac_03_2...` annonce sans avis.
- **Critères d’acceptation couverts** : AC-03.1 et AC-03.2.
- **Vérification** : `docker compose run --rm backend pytest -k 'test_ac_03_'`.

### Étape 6 — Ajouter le parcours d’avis au frontend

- **Objectif** : permettre la clôture par le prêteur, le dépôt d’un avis par l’emprunteur et afficher la réputation sur le détail d’annonce.
- **Fichiers touchés** : `frontend/app/api_client.py`, `frontend/app/routers/items.py`, `frontend/app/routers/reservations.py`, `frontend/app/templates/items/detail.html`.
- **Changements** : formulaires contextualisés selon l’utilisateur/statut ; affichage de la moyenne et du nombre ; messages lisibles en cas de refus et après création/clôture.
- **Tests à écrire** : recette manuelle du parcours complet dans le navigateur ; l’API est couverte par AC-01 et AC-02.
- **Critères d’acceptation couverts** : AC-01.1, AC-02.1, AC-02.5, AC-03.1, AC-03.2.
- **Vérification** : jouer la recette de la section 6 dans le navigateur.

## 4. Traçabilité critères → tests

| Critère | Test | Étape |
|---|---|---|
| AC-01.1 | `test_ac_01_1_preteur_cloture_reservation_active` | 1 |
| AC-01.2 | `test_ac_01_2_anonyme_ne_peut_pas_cloturer` | 1 |
| AC-01.3 | `test_ac_01_3_autre_utilisateur_ne_peut_pas_cloturer` | 1 |
| AC-01.4 | `test_ac_01_4_reservation_absente_ne_peut_pas_etre_cloturee` | 1 |
| AC-01.5 | `test_ac_01_5_seule_reservation_active_peut_etre_cloturee` | 1 |
| AC-02.1 | `test_ac_02_1_emprunteur_ajoute_avis_pret_termine` | 3, 4 |
| AC-02.2 | `test_ac_02_2_anonyme_ne_peut_pas_laisser_avis` | 4 |
| AC-02.3 | `test_ac_02_3_seul_emprunteur_peut_laisser_avis` | 3, 4 |
| AC-02.4 | `test_ac_02_4_avis_refuse_si_pret_non_termine` | 3, 4 |
| AC-02.5 | `test_ac_02_5_un_seul_avis_par_reservation` | 2, 3, 4 |
| AC-02.6 | `test_ac_02_6_note_invalide_refusee` | 2, 3, 4 |
| AC-02.7 | `test_ac_02_7_reservation_absente_refusee` | 3, 4 |
| AC-03.1 | `test_ac_03_1_annonce_affiche_moyenne_et_nombre_avis` | 5, 6 |
| AC-03.2 | `test_ac_03_2_annonce_sans_avis_affiche_zero` | 5, 6 |

## 5. Migration et retour arrière

La migration ajoute uniquement la table `avis`, avec contrainte unique nommée `uq_avis_reservation_id`, contrainte de note nommée `ck_avis_note_entre_1_et_5` et clé étrangère vers `reservations`. Elle n’altère aucune ligne existante. Le `downgrade` supprime `avis` ; les avis saisis depuis cette migration seront perdus si l’on revient en arrière. Les migrations précédentes restent intactes.

## 6. Recette manuelle

1. Connecté comme prêteur, ouvrir une annonce avec une réservation active et cliquer « Clôturer le prêt » ; constater qu’elle passe à `terminee`.
2. Se connecter comme emprunteur de cette réservation, rouvrir l’annonce et saisir une note (1 à 5) et un commentaire facultatif.
3. Envoyer l’avis ; constater la confirmation et la moyenne/le nombre sur l’annonce.
4. Tenter de déposer un second avis pour la même réservation ; constater le refus et l’absence de second formulaire utilisable.
5. Se connecter comme un autre utilisateur ; vérifier qu’il ne peut ni clôturer ni noter le prêt.
