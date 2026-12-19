# Plan d’implémentation — recherche et filtres du catalogue

**Fiche** : [fiche.md](fiche.md)  
**Statut** : livré

## 1. Rappel du périmètre

- US-01 : recherche dans le titre et la description.
- US-02 : filtrage disponibilité et prix.
- Hors plan : catégories, tri, pagination.

## 2. Décisions retenues

- Réutiliser les paramètres existants `q` et `disponible`.
- Ajouter `tarif_min` et `tarif_max` à l’API, au client frontend et au formulaire.
- Utiliser un formulaire GET pour rendre les filtres partageables et conservés dans l’URL.
- Ne pas ajouter de champ catégorie en l’absence de besoin de données défini.

## 3. Étapes

### Étape 1 — Étendre les filtres API

- Rechercher dans titre et description.
- Filtrer les tarifs et rejeter une fourchette inversée.
- Tests :
  - `test_ac_item_search_01_recherche_dans_description`
  - `test_ac_item_search_02_filtre_une_fourchette_de_tarifs`
  - `test_ac_item_search_03_fourchette_invalide_renvoie_422`

### Étape 2 — Exposer les filtres dans le catalogue

- Transmettre les filtres du formulaire à l’API.
- Conserver les valeurs et afficher un état vide adapté ; permettre la réinitialisation.
- Vérification : smoke test frontend avec API simulée.

## 4. Traçabilité critères → tests

| Critère | Test | Étape |
|---|---|---|
| AC-01.1 | `test_ac_item_search_01_recherche_dans_description` | 1 |
| AC-02.1 | `test_lister_filtre_par_recherche_et_disponibilite` | 1 |
| AC-02.2 | `test_ac_item_search_02_filtre_une_fourchette_de_tarifs` | 1 |
| AC-02.3 | `test_ac_item_search_03_fourchette_invalide_renvoie_422` | 1 |

## 5. Migration et retour arrière

- Aucune migration : les champs de recherche et de tarif existent déjà.
- Pour annuler, retirer les paramètres de prix et le formulaire ; l’API garde ses filtres existants.

## 6. Recette manuelle

1. Ouvrir la liste des objets.
2. Rechercher un terme présent dans le titre puis dans la description.
3. Choisir « Disponibles », puis « Indisponibles » et vérifier les résultats.
4. Saisir une fourchette qui inclut puis exclut certains tarifs.
5. Inverser les bornes et vérifier le message de validation.
6. Cliquer sur « Réinitialiser » et vérifier que toutes les annonces réapparaissent.
