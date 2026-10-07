# Projet démo — TP séance 2

Ce dossier est le point de départ du [TP de la séance 2](../README.md). Il contient l'API en
mémoire **telle que je l'attendais à la fin du TP de la séance 1** : le CRUD complet sur `items`,
la ressource `reservations` telle que spécifiée en séance 1, le découpage en routers et la
validation croisée des dates dans le schéma Pydantic.

Vous travaillez normalement sur **votre** API de la séance 1. Ce projet sert de secours si votre
rendu n'est pas terminé ou n'est pas conforme, et de référence pour comparer : si un test du TP 2
échoue chez vous et passe ici, la différence est dans votre code, pas dans le test.

Les tests du TP sont dans `tests/` : fixtures partagées, CRUD `items`, réservations, erreurs HTTP
et validation des schémas. L'API reprend le code de référence de la séance 1, avec ses compteurs
globaux `_next_id`.

## Arborescence

```text
projet-demo/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── items.py
│   │   └── reservations.py
│   └── schemas/
│       ├── __init__.py
│       ├── item.py
│       └── reservation.py
├── Dockerfile
├── docker-compose.yml
├── pytest.ini
├── requirements.txt
└── tests/
    ├── conftest.py
    ├── test_health.py
    ├── test_items.py
    ├── test_reservations.py
    └── test_schemas.py
```

## Démarrer

Depuis ce dossier :

```bash
docker compose up --build
```

L'API répond sur [http://localhost:8000/health](http://localhost:8000/health) et sa documentation
interactive est disponible sur [http://localhost:8000/docs](http://localhost:8000/docs), avec les
deux ressources `items` et `reservations`.

Le montage de volume et `--reload` sont réservés au développement : le code est rechargé à chaque
sauvegarde sans reconstruction de l'image. Les tests se lancent avec :

```bash
docker compose run --rm api pytest
```
