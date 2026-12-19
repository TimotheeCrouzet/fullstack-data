# Fiche feature — confirmation des demandes de réservation

**Statut** : validée dans la conversation du 19 décembre 2026
**Auteurs** : équipe GearShare

## 1. Le problème

Une réservation est actuellement confirmée dès que l’emprunteur la crée. Le prêteur ne peut
donc pas examiner ni refuser une demande avant qu’elle bloque le créneau.

## 2. L’hypothèse et la métrique

> Si le prêteur peut accepter ou refuser les demandes, les échanges de matériel seront plus
> fiables et les conflits de calendrier seront évités.

- **Métrique** : part des demandes qui aboutissent à un prêt accepté.

## 3. Les utilisateurs concernés

- Emprunteur : demander un créneau, suivre la décision et annuler une demande en attente.
- Prêteur : accepter ou refuser une demande concernant son annonce.

## 4. User stories et critères d’acceptation

### US-01 — Demander une réservation

En tant qu’emprunteur, je veux envoyer une demande afin que le prêteur puisse décider.

```text
AC-01.1 Given une annonce disponible et des dates valides
        When l’emprunteur envoie une demande
        Then la demande apparaît en attente

AC-01.2 Given une demande en attente sur un créneau
        When un autre emprunteur demande une période qui la chevauche
        Then sa demande est aussi enregistrée en attente
```

### US-02 — Décider d’une demande

En tant que prêteur, je veux accepter ou refuser une demande afin de gérer le prêt.

```text
AC-02.1 Given une demande en attente sans réservation acceptée chevauchante
        When le propriétaire l’accepte
        Then elle devient active

AC-02.2 Given une demande en attente chevauchant une réservation active
        When le propriétaire tente de l’accepter
        Then l’acceptation est refusée et la demande reste en attente

AC-02.3 Given une demande en attente
        When le propriétaire la refuse
        Then elle devient refusée

AC-02.4 Given une demande en attente
        When une autre personne que le propriétaire tente de décider
        Then l’action est refusée

AC-02.5 Given une demande déjà décidée, annulée ou terminée
        When le propriétaire tente de la décider
        Then l’action est refusée

AC-02.6 Given une demande inexistante ou une personne non connectée
        When elle est acceptée ou refusée
        Then l’action est refusée

AC-02.7 Given une demande en attente ou refusée
        When une autre personne que le prêteur ou l’emprunteur la consulte
        Then elle n’apparaît pas dans la liste et sa consultation est refusée
```

### US-03 — Annuler une demande en attente

En tant qu’emprunteur, je veux annuler ma demande tant qu’elle n’a pas été acceptée.

```text
AC-03.1 Given ma demande en attente
        When je l’annule
        Then elle devient annulée

AC-03.2 Given la demande en attente d’une autre personne
        When je tente de l’annuler
        Then l’action est refusée
```

## 5. Hors périmètre

- Notifications par courriel ou notification dans l’application.
- Modification des dates d’une demande existante.
- Acceptation automatique à la date de début.

## 6. Évaluation technique

### Impacts par couche

| Couche | Impact |
|---|---|
| Base de données | Ajouter les statuts `en_attente` et `refusee`, et faire de `en_attente` la valeur par défaut. |
| Modèle métier | Création en attente ; acceptation/refus réservés au propriétaire ; contrôle des chevauchements à l’acceptation. |
| API | Actions protégées d’acceptation et de refus ; annulation d’une demande en attente par son emprunteur. |
| Frontend | Afficher les statuts et proposer les actions aux personnes concernées. |
| Données existantes | Les réservations déjà `active`, `annulee` ou `terminee` restent inchangées à l’upgrade. |

### Risques

- Deux acceptations concurrentes d’un même matériel doivent être sérialisées avec un verrou de ligne.
- Au downgrade, les demandes `en_attente` et `refusee` sont converties en `annulee` pour rester non bloquantes avec l’ancien schéma.

### Taille estimée

M — migration, transitions métier, API, interface et tests de droits/conflits.

## 7. Options et compromis

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Une demande en attente bloque-t-elle le créneau ? | Oui, dès la création | Non, contrôle au moment de l’acceptation | Non : plusieurs emprunteurs peuvent demander les mêmes dates pendant que le prêteur décide. |
| Comment éviter deux acceptations qui se chevauchent ? | Vérifier les dates sans verrou | Verrouiller l’annonce pendant la vérification | Verrouiller l’annonce pour sérialiser les décisions concurrentes. |
| Qui peut voir une demande non confirmée ? | Toute personne connectée | Le prêteur et l’emprunteur concernés | Les deux parties seulement, pour ne pas révéler les demandes en attente ou refusées. |
| Quels statuts utiliser ? | Ajouter `en_attente` et `refusee` | Remplacer le statut `active` | Ajouter les deux statuts et conserver `active` pour les anciennes réservations et celles acceptées. |

## 8. MVP et itérations suivantes

- **MVP** : création en attente, acceptation/refus par le prêteur, annulation par l’emprunteur,
  vérification atomique des chevauchements et affichage dans le détail de l’annonce.
- **V2** : notifications aux emprunteurs après décision.

## 9. Questions ouvertes

- Aucune pour le périmètre du MVP.
