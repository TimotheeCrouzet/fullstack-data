-- 1. Items disponibles à moins de 10 euros par jour.
SELECT id, titre, tarif_jour
FROM items
WHERE disponible = TRUE AND tarif_jour < 10
ORDER BY tarif_jour ASC;
-- Résultat : Perceuse (5.00), Vélo de ville (8.50)

-- 2. Recherche insensible à la casse.
SELECT id, titre
FROM items
WHERE titre ILIKE '%velo%';
-- Résultat : aucune ligne : « Vélo » contient un é accentué, pas « velo ».

-- 3. Chaque item avec le nom de son propriétaire.
SELECT items.id, items.titre, users.display_name AS proprietaire
FROM items
JOIN users ON users.id = items.owner_id
ORDER BY items.id;
-- Résultat : Vélo/Alice, Perceuse/Alice, Tente 2 places/Bob, Appareil photo/Bob

-- 4. Nombre de réservations par item, y compris ceux jamais réservés.
SELECT items.id, items.titre, COUNT(reservations.id) AS nombre_reservations
FROM items
LEFT JOIN reservations ON reservations.item_id = items.id
GROUP BY items.id, items.titre
ORDER BY items.id;
-- Résultat : Vélo 1, Perceuse 0, Tente 2 places 1, Appareil photo 1

-- 5. Statistiques des utilisateurs ayant publié au moins un item.
SELECT users.display_name,
       COUNT(items.id) AS nombre_items,
       AVG(items.tarif_jour) AS tarif_moyen
FROM users
JOIN items ON items.owner_id = users.id
GROUP BY users.id, users.display_name
HAVING COUNT(items.id) > 0
ORDER BY users.id;
-- Résultat : Alice 2 items / 6.75, Bob 2 items / 16.00

-- 6. Réservations actives après le 1er septembre 2026.
SELECT reservations.id, items.titre, users.display_name AS emprunteur,
       reservations.date_debut, reservations.date_fin
FROM reservations
JOIN items ON items.id = reservations.item_id
JOIN users ON users.id = reservations.borrower_id
WHERE reservations.statut = 'active'
  AND reservations.date_debut > DATE '2026-09-01'
ORDER BY reservations.date_debut;
-- Résultat : Tente/Alice (10-12 septembre), Appareil photo/Chloé (15-20 septembre)

-- 7. Les 2 items les plus chers, en sautant le premier.
SELECT id, titre, tarif_jour
FROM items
ORDER BY tarif_jour DESC
OFFSET 1 LIMIT 2;
-- Résultat : Tente 2 places (12.00), Vélo de ville (8.50)

-- 8. Chiffre d'affaires potentiel des réservations actives.
SELECT reservations.id, items.titre,
       (reservations.date_fin - reservations.date_debut) * items.tarif_jour AS chiffre_affaires_potentiel
FROM reservations
JOIN items ON items.id = reservations.item_id
WHERE reservations.statut = 'active'
ORDER BY reservations.id;
-- Résultat : Tente 24.00, Appareil photo 100.00
