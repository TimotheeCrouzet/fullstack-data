# Fiche feature — recherche et filtres du catalogue

**Statut** : validée dans la conversation du 19 décembre 2026  
**Auteurs** : équipe GearShare

## 1. Le problème

Quand le catalogue contient plusieurs annonces, les emprunteurs doivent les parcourir une à une
pour retrouver un objet ou vérifier s’il est disponible et dans leur budget.

## 2. L’hypothèse et la métrique

> Si les emprunteurs peuvent chercher par mot-clé et filtrer le catalogue, ils trouveront plus
> rapidement un objet qui correspond à leur besoin.

- **Métrique** : part des visites du catalogue qui utilisent une recherche ou un filtre.

## 3. Les utilisateurs concernés

- Emprunteur : trouver un objet par son titre ou sa description, sa disponibilité et son tarif.
- Propriétaire : rendre ses annonces visibles dans les résultats qui correspondent aux critères.

## 4. User stories et critères d’acceptation

### US-01 — Rechercher un objet

En tant qu’emprunteur, je veux rechercher un mot-clé afin de trouver les annonces pertinentes.

```text
AC-01.1 Given des annonces dont le titre ou la description contient le terme
        When je lance une recherche
        Then seules les annonces correspondantes s’affichent sans distinction de casse
```

### US-02 — Filtrer les annonces

En tant qu’emprunteur, je veux filtrer par disponibilité et par tarif afin de trouver un objet
qui me convient.

```text
AC-02.1 Given des annonces disponibles et indisponibles
        When je choisis un état de disponibilité
        Then seuls les objets de cet état s’affichent

AC-02.2 Given des annonces à des tarifs différents
        When je saisis un tarif minimum et/ou maximum
        Then seules les annonces dans la fourchette s’affichent

AC-02.3 Given une fourchette dont le minimum dépasse le maximum
        When je lance la recherche
        Then une erreur de validation est affichée
```

## 5. Hors périmètre

- Filtrer par catégorie : les annonces n’ont pas encore de champ catégorie.
- Tri, pagination et recherche géographique.

## 6. Évaluation technique

### 6.1 Impacts par couche

| Couche | Impact |
|---|---|
| Base de données | Aucun changement de schéma. |
| Modèle métier | Aucun changement de règle métier. |
| API | Recherche étendue au titre et à la description ; filtres de tarif minimum et maximum ; validation de la fourchette. |
| Frontend | Formulaire GET avec recherche, disponibilité et tarifs ; état conservé dans l’URL. |
| Données existantes | Aucun impact. |

### 6.2 Risques

- Les critères doivent être transmis à l’API sans transformer `indisponible` en valeur absente.
- Une fourchette inversée doit être refusée plutôt que silencieusement ignorée.

### 6.3 Taille estimée

S — les filtres de disponibilité et de titre existaient déjà dans l’API ; pas de migration.

## 7. Options et compromis

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Où rechercher le terme ? | Titre seul | Titre et description | Les deux, pour retrouver un objet décrit avec d’autres mots. |
| Comment exprimer les filtres ? | État de disponibilité et fourchette de tarif | Catégories nécessitant un nouveau champ | Disponibilité et prix pour cette version, sans migration. |

## 8. MVP et itérations suivantes

- **MVP** : recherche titre/description, filtre de disponibilité, tarif minimum/maximum, réinitialisation.
- **V2** : catégories, tri et pagination.

## 9. Questions ouvertes

- Aucune pour le périmètre du MVP.
