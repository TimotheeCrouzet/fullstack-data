# GearShare et les TPs

Ce dépôt réunit l’application GearShare du groupe et les supports de cours avec leurs projets de TP.

## Structure

```text
.
├── gearshare/   Application du groupe : API, frontend, tests et Docker Compose
├── seances/     Cours et projets de TP du professeur
└── templates/   Modèles de fiches et de plans de feature
```

Les consignes propres à chaque séance restent dans `seances/`. GearShare est le projet cumulatif du groupe ; les copies des TP servent aux exercices du cours.

## Lancer GearShare

À la première configuration, depuis la racine du dépôt :

```bash
cd gearshare
test -f .env || cp .env.example .env
openssl rand -hex 32
```

Copiez la clé affichée par `openssl` dans `JWT_SECRET` de `gearshare/.env`. Gardez cette clé locale ; ne régénérez pas une clé à chaque démarrage.

À chaque démarrage, depuis la racine du dépôt :

```bash
cd gearshare
docker compose up --build -d
docker compose ps
```

Le frontend est disponible sur <http://localhost:8080> et la documentation de l’API sur <http://localhost:8000/docs>. Les migrations et le seed de démonstration sont exécutés automatiquement. Les comptes démo utilisent le mot de passe `GearShareDemo2026!`.

Pour arrêter GearShare, depuis `gearshare/` :

```bash
docker compose down
```

Pour lancer les tests backend depuis `gearshare/`, créez la base de test une fois par volume PostgreSQL, puis lancez pytest :

```bash
docker compose exec db createdb -U gearshare gearshare_test
docker compose run --rm backend pytest
```

## Lancer le projet de TP

Le projet de démonstration de la séance 4 est dans `seances/seance-4-webapp/tp/projet-demo/`. À la première configuration, depuis la racine du dépôt :

```bash
cd seances/seance-4-webapp/tp/projet-demo
test -f .env || cp .env.example .env
openssl rand -hex 32
```

Copiez la clé affichée par `openssl` dans `JWT_SECRET` de ce dossier `.env`. Gardez cette clé locale ; ne la régénérez pas à chaque démarrage.

À chaque démarrage, depuis la racine du dépôt :

```bash
cd seances/seance-4-webapp/tp/projet-demo
docker compose up --build -d
docker compose ps
```

Le frontend répond sur <http://localhost:8080> et l’API sur <http://localhost:8000/docs>. Pour arrêter le TP, exécutez `docker compose down` depuis son dossier.

GearShare et le TP de la séance 4 utilisent les mêmes ports. Arrêtez l’un avant de démarrer l’autre.

## Clés et configuration locale

Chaque personne génère sa propre valeur `JWT_SECRET` pour chacun de ses fichiers `.env`, y compris le professeur. Ne réutilisez pas une clé partagée et ne commitez jamais `.env` : seuls les fichiers `.env.example` sans secret personnel sont suivis par Git.
