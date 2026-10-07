# Mesures d'index

Les mesures sont à remplir après exécution de `EXPLAIN ANALYZE` sur la base contenant les 200 000
items de test. Les temps dépendent de la machine et du cache PostgreSQL ; on compare le plan et
le rapport entre les deux mesures, pas une valeur absolue.

## Préparation

```sql
INSERT INTO items (owner_id, titre, description, tarif_jour)
SELECT 1, 'Item de test ' || n, NULL, (1 + random() * 50)::numeric(8, 2)
FROM generate_series(1, 200000) AS n;

ANALYZE items;
```

Mesure exacte :

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM items WHERE titre = 'Item de test 123456';
```

## Recherche exacte sur `titre`

Avant l'index :

```text
Plan : Seq Scan
Temps : 24.467 ms
```

Après `CREATE INDEX items_titre_idx ON items (titre);` :

```text
Plan : Index Scan using items_titre_idx
Temps : 4.489 ms
Facteur d'accélération : environ 5,45x
```

Puis relancer `ANALYZE items;` et la requête `EXPLAIN` ci-dessus.

Un index B-tree accélère la recherche exacte car les titres sont triés dans l'index.

## `LIKE '%123456'`

```text
Plan : Seq Scan
Temps : 40.846 ms
```

Le joker au début empêche généralement PostgreSQL d'utiliser efficacement un index B-tree sur le
début de la chaîne.

## Filtre sur `disponible`

Après création de l’index :

```text
disponible = TRUE  : Seq Scan, 19.026 ms
disponible = FALSE : Index Scan, 0.155 ms
```

Commande :

```sql
CREATE INDEX items_disponible_idx ON items (disponible);
ANALYZE items;
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM items WHERE disponible = TRUE;
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM items WHERE disponible = FALSE;
```

Pour `TRUE`, presque toutes les lignes correspondent : PostgreSQL préfère parcourir directement la
table. Pour `FALSE`, aucune ligne ne correspond : l'index évite le parcours des 200 004 lignes.
