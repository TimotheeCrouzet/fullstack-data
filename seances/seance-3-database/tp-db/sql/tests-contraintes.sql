-- Chaque instruction ci-dessous doit échouer pour la contrainte indiquée.

-- Note hors limites : reviews_note_check.
INSERT INTO reviews (reservation_id, note, commentaire)
VALUES (1, 6, 'Note invalide');

-- Deux avis pour la même réservation : reviews_reservation_unique.
INSERT INTO reviews (reservation_id, note, commentaire)
VALUES (1, 5, 'Premier avis');

INSERT INTO reviews (reservation_id, note, commentaire)
VALUES (1, 4, 'Deuxième avis');

-- Deux tags portant le même libellé : tags_libelle_unique.
INSERT INTO tags (libelle) VALUES ('velo');
INSERT INTO tags (libelle) VALUES ('velo');

-- Avis sur une réservation inexistante : reviews_reservation_fkey.
INSERT INTO reviews (reservation_id, note, commentaire)
VALUES (999999, 5, 'Réservation inexistante');
