# Fiche feature — gestion de ses annonces

**Statut** : validée dans la conversation du 19 décembre 2026  
**Auteurs** : équipe GearShare

## 1. Le problème

Un propriétaire peut créer une annonce, mais ne dispose pas encore d’un parcours dans
l’interface pour la modifier ou la retirer.

## 2. L’hypothèse et la métrique

> Si les propriétaires peuvent gérer leurs annonces, ils pourront corriger leurs informations
> et éviter de recevoir des demandes pour du matériel qu’ils ne prêtent plus.

- **Métrique** : part des annonces mises à jour ou rendues indisponibles par leur propriétaire.

## 3. Les utilisateurs concernés

- Propriétaire : modifier les informations ou retirer une annonce des nouveaux emprunts.
- Emprunteur : consulter des informations d’annonce à jour.

## 4. User stories et critères d’acceptation

### US-01 — Modifier une annonce

En tant que propriétaire, je veux modifier mon annonce afin de corriger ses informations.

```text
AC-01.1 Given une annonce dont je suis propriétaire
        When je modifie ses champs valides
        Then les changements sont enregistrés

AC-01.2 Given une annonce d’une autre personne
        When je tente de la modifier
        Then l’action est refusée
```

### US-02 — Retirer une annonce

En tant que propriétaire, je veux retirer une annonce afin qu’elle ne soit plus proposée aux
nouveaux emprunts.

```text
AC-02.1 Given une annonce sans réservation
        When je la supprime
        Then elle est supprimée

AC-02.2 Given une annonce avec au moins une réservation
        When je tente de la supprimer
        Then la suppression est refusée et l’historique est conservé
```

## 5. Hors périmètre

- Gestion d’une liste dédiée « Mes annonces ».
- Suppression ou modification de réservations existantes.

## 6. Évaluation technique

### 6.1 Impacts par couche

| Couche | Impact |
|---|---|
| Base de données | Aucun changement de schéma. |
| Modèle métier | Le propriétaire seul peut modifier ou supprimer ; une annonce avec réservations ne peut pas être supprimée. |
| API | Réutilisation des routes `PATCH` et `DELETE` existantes ; suppression protégée par `409` si une réservation existe. |
| Frontend | Formulaire de modification et action de suppression sur la page de détail. |
| Données existantes | Les réservations sont conservées ; une annonce concernée peut être rendue indisponible. |

### 6.2 Risques

- Supprimer une annonce ne doit pas supprimer son historique de réservation.
- La suppression et la création d’une réservation sont sérialisées par verrouillage de l’annonce.

### 6.3 Taille estimée

S — les routes API existent déjà ; la fonctionnalité complète l’interface et protège la suppression.

## 7. Options et compromis

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Supprimer une annonce avec réservations | Supprimer aussi l’historique | Refuser la suppression et permettre de désactiver la disponibilité | Refus : l’historique de prêt doit rester conservé. |

## 8. MVP et itérations suivantes

- **MVP** : modifier une annonce, supprimer une annonce sans réservation, refuser la suppression si un historique existe.
- **V2** : page regroupant les annonces du propriétaire.

## 9. Questions ouvertes

- Aucune pour le périmètre du MVP.
