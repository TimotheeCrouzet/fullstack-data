# Fiche feature — avis sur les prêts terminés

**Statut** : validée  
**Auteurs** : équipe GearShare  
**Date** : 2026-12-18

## 1. Le problème

Les emprunteurs hésitent à emprunter du matériel à une personne inconnue et les prêteurs ne peuvent pas montrer leur fiabilité après un prêt. Le signal de départ est l’enquête GearShare : six utilisateurs sur dix disent hésiter à emprunter du matériel à quelqu’un qu’ils ne connaissent pas ; plusieurs prêteurs regrettent de ne pas pouvoir se faire une réputation.

## 2. L’hypothèse et la métrique

> Si les emprunteurs peuvent consulter les retours sur les prêts terminés, ils réserveront davantage auprès de prêteurs inconnus.

- **Métrique** : taux de réservation des annonces consultées, comparé avant et après l’affichage des avis.

## 3. Les utilisateurs concernés

- Emprunteur : évaluer un prêt terminé et consulter la fiabilité du prêteur.
- Prêteur : clôturer un prêt rendu et construire sa réputation.
- Futur emprunteur : consulter la moyenne et le nombre d’avis d’une annonce.

## 4. User stories et critères d’acceptation

### US-01 — Clôturer un prêt

En tant que prêteur, je veux clôturer explicitement un prêt rendu afin de confirmer qu’il est terminé.

```text
AC-01.1 Given une réservation active du matériel dont je suis propriétaire
        When je confirme la fin du prêt
        Then la réservation est marquée comme terminée

AC-01.2 Given une réservation active
        When une personne non connectée tente de la clôturer
        Then l’action est refusée

AC-01.3 Given une réservation active d’un matériel appartenant à une autre personne
        When je tente de la clôturer
        Then l’action est refusée

AC-01.4 Given une réservation inexistante
        When je tente de la clôturer
        Then l’action est refusée car aucun prêt ne correspond

AC-01.5 Given une réservation déjà annulée ou terminée
        When je tente de la clôturer
        Then l’action est refusée car seul un prêt actif peut être clôturé
```

### US-02 — Laisser un avis

En tant qu’emprunteur, je veux laisser une note et un commentaire facultatif sur un prêt terminé afin d’informer les futurs emprunteurs.

```text
AC-02.1 Given une réservation terminée dont je suis l’emprunteur et sans avis
        When je laisse une note entière de 1 à 5 et un commentaire facultatif
        Then mon avis est enregistré et rattaché à cette réservation

AC-02.2 Given une réservation terminée
        When une personne non connectée tente de laisser un avis
        Then l’action est refusée

AC-02.3 Given une réservation terminée
        When une personne autre que l’emprunteur tente de laisser un avis
        Then l’action est refusée

AC-02.4 Given une réservation qui n’est pas terminée
        When l’emprunteur tente de laisser un avis
        Then l’action est refusée

AC-02.5 Given une réservation terminée déjà évaluée
        When l’emprunteur tente de laisser un second avis
        Then l’action est refusée

AC-02.6 Given une réservation terminée sans avis
        When l’emprunteur soumet une note hors de 1 à 5 ou non entière
        Then l’action est refusée

AC-02.7 Given une réservation inexistante
        When une personne tente de laisser un avis
        Then l’action est refusée car aucun prêt ne correspond
```

### US-03 — Voir la réputation d’une annonce

En tant que futur emprunteur, je veux voir la moyenne et le nombre d’avis sur une annonce afin d’évaluer la fiabilité du prêteur.

```text
AC-03.1 Given une annonce ayant reçu des avis
        When je consulte l’annonce
        Then sa note moyenne et son nombre d’avis sont affichés

AC-03.2 Given une annonce sans avis
        When je consulte l’annonce
        Then la moyenne et le nombre d’avis indiquent qu’aucun avis n’a encore été reçu
```

## 5. Hors périmètre

- Modifier ou supprimer un avis après son dépôt.
- Noter l’emprunteur par le prêteur.
- Signaler, masquer ou modérer les avis.
- Trier ou filtrer les annonces selon leur note.

## 6. Évaluation technique

### 6.1. Impacts par couche

| Couche | Impact |
|---|---|
| Base de données (tables, contraintes, migration) | Nouvelle table `avis`, clé étrangère vers la réservation, unicité par réservation, note entière entre 1 et 5 ; migration Alembic réversible. |
| Modèle métier (règles, où elles sont vérifiées) | La clôture est autorisée au propriétaire du matériel pour une réservation active ; seul l’emprunteur d’une réservation terminée peut créer son avis. |
| API (routes, codes de statut) | Action de clôture ; création d’avis `201`, refus `401`, `403`, `404`, `409`, `422` ; réputation incluse dans l’annonce. |
| Autorisation (qui a le droit de quoi) | Jeton requis pour clôturer et déposer un avis ; identité dérivée du jeton ; propriétaire pour clôturer, emprunteur pour noter. |
| Frontend (écrans, formulaires) | Clôture depuis le détail d’annonce côté prêteur, formulaire côté emprunteur après clôture, moyenne et nombre sur l’annonce. |
| Prérequis absents de l’existant | Aucune route ne permet actuellement de clôturer une réservation ; cette étape est nécessaire avant les avis. |

### 6.2. Risques

- Sécurité : contrôler les rôles côté service et ne jamais accepter l’identité du corps de requête.
- Données existantes : table ajoutée sans altérer les réservations existantes ; suppression en cascade cohérente avec une réservation supprimée.
- Performance : calcul de moyenne et nombre à la lecture ; adapté au volume du MVP.

### 6.3. Taille estimée

M — une transition métier manquante, une table et migration, API, agrégation et formulaires frontend.

## 7. Options et compromis

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Comment un prêt devient-il terminé ? | Le prêteur le clôture explicitement | Clôture automatique à la date de fin | Option A : explicite et testable ; cohérent avec le retour effectif du matériel. |
| Comment afficher la réputation ? | Calculer moyenne et compte à la lecture | Stocker ces valeurs sur l’annonce | Option A : volume faible et pas de données dérivées à maintenir. |
| Un avis est-il modifiable ? | Non | Oui | Non pour le MVP : évite l’historique, les droits et les abus de modification. |
| Qui peut laisser un avis ? | L’emprunteur note le prêt | Les deux parties se notent | Emprunteur seulement pour le MVP : périmètre et autorisations simples. |

## 8. MVP et itérations suivantes

- **MVP** : US-01, US-02 et US-03 ; clôture explicite par le prêteur, un avis non modifiable par réservation terminée, note entière 1 à 5, commentaire facultatif, moyenne et nombre calculés à la lecture et affichés sur l’annonce.
- **V2** : notation de l’emprunteur, modification d’un avis, tri des annonces par note.
- **Plus tard / backlog** : signalement et modération.

## 9. Questions ouvertes

- Aucune. Les décisions produit du MVP sont finalisées et la fiche est validée.
