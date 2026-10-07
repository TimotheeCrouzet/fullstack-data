# Revue du schéma v2

| Point de contrôle | Statut | Ce qui est garanti ou corrigé |
|---|---|---|
| Chaque table a une clé primaire | OK | Toutes les tables ont une clé primaire nommée. |
| Les clés étrangères sont déclarées | OK | `reviews`, `item_tags` et les tables existantes utilisent `REFERENCES`. |
| Les `ON DELETE` sont explicites | OK | Les avis, tags liés et items liés sont supprimés avec leur parent ; `borrower_id` conserve le comportement par défaut demandé. |
| Un seul avis par réservation | OK | `reviews_reservation_unique`. |
| Note entre 1 et 5 | OK | `reviews_note_check`. |
| Clé primaire composite item/tag | OK | `item_tags_pkey (item_id, tag_id)`. |
| Libellé de tag unique | OK | `tags_libelle_unique`. |
| Contraintes nommées | OK | Les contraintes ajoutées ont toutes un nom explicite. |
| Index sur les clés étrangères | OK | Index ajoutés sur `items.owner_id`, `reservations.item_id`, `reservations.borrower_id` et `item_tags.tag_id`. Les contraintes `UNIQUE` et la clé primaire couvrent `reviews.reservation_id` et `item_tags.item_id`. |
| Réservations actives non chevauchantes | OK | Contrainte d’exclusion GiST `reservations_active_no_overlap`. |
| Types adaptés | OK | `NUMERIC` pour les montants et `TIMESTAMPTZ` pour les horodatages. |

La règle « un avis n'est possible qu'après une réservation terminée » dépend du statut d'une autre
ligne. Elle n'est pas garantie par un simple `CHECK` ; elle devra être contrôlée par l'application
ou par un trigger métier en séance suivante.
