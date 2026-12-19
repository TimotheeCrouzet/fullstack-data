# GearShare et les TPs

Ce dépôt contient le projet GearShare et les cours ainsi que les projets de TP associés.

```text
.
├── gearshare/   Projet de groupe : API, frontend, base PostgreSQL, tests et documentation
└── seances/     Cours et projets de TP, organisés par séance
```

GearShare est le projet cumulatif du groupe. Les dossiers de `seances/` correspondent aux
exercices du cours et restent séparés du projet.

## Démarrer GearShare depuis un nouveau clone

### Prérequis

- Git
- Docker Desktop installé et démarré, avec Docker Compose fourni par Docker Desktop

Python, PostgreSQL, Node.js et OpenSSL n’ont pas besoin d’être installés sur l’ordinateur :
Docker construit et lance les conteneurs nécessaires.

Vérifiez que Git et Docker répondent :

```bash
git --version
docker --version
docker compose version
```

### 1. Cloner le dépôt

Les commandes suivantes placent le dépôt dans `~/Documents/fullstack/`, comme dans l’organisation
utilisée pendant le cours :

```bash
cd ~/Documents
mkdir -p fullstack
cd fullstack
git clone https://github.com/TimotheeCrouzet/fullstack-data.git fullstack-data-application-2026
cd fullstack-data-application-2026
```

Si le dépôt est déjà cloné, ne relancez pas `git clone`. Allez directement dans le dossier du
projet :

```bash
cd ~/Documents/fullstack/fullstack-data-application-2026/gearshare
```

### 2. Créer la configuration locale

Depuis la racine du dépôt cloné :

```bash
cd gearshare
test -f .env || cp .env.example .env
```

La seconde commande copie `.env.example` vers `.env` uniquement si `.env` n’existe pas déjà. Le
fichier `.env` reste local et n’est pas commité.

Pour ce lancement local de démonstration, la valeur `JWT_SECRET` fournie dans `.env.example`
fonctionne telle quelle. C’est une valeur publique de développement, uniquement destinée à cet
exercice ; elle ne doit pas servir à déployer l’application sur Internet. Il n’est donc pas
nécessaire d’installer OpenSSL ni de générer une clé pour lancer le projet en local.

### 3. Construire et démarrer l’application

Toujours depuis `gearshare/` :

```bash
docker compose up --build -d
```

- `up` crée et démarre les services décrits dans `docker-compose.yml`.
- `--build` construit les images Docker avant le démarrage. Utilisez-le au premier lancement et
  après une modification des dépendances ou des Dockerfiles.
- `-d` laisse les services tourner en arrière-plan et rend la main au terminal.

Compose démarre PostgreSQL, applique les migrations, insère les données de démonstration, puis
lance l’API et le frontend dans le bon ordre. Les migrations et le seed ne se lancent donc pas à
la main.

### 4. Vérifier le démarrage et ouvrir l’application

```bash
docker compose ps
```

La base doit être `healthy` et les services `backend` et `frontend` doivent être `Up`. Les services
`migrate` et `seed` peuvent apparaître `Exited (0)` : ce sont des tâches qui se terminent
normalement après leur exécution.

- Application GearShare : <http://localhost:8080>
- Catalogue : <http://localhost:8080/items>
- Documentation interactive de l’API : <http://localhost:8000/docs>
- Vérification de santé de l’API : <http://localhost:8000/health>

Les comptes de démonstration sont `alice@gearshare.local`, `bilal@gearshare.local` et
`camille@gearshare.local`. Leur mot de passe est `GearShareDemo2026!`.

### 5. Consulter les journaux

Depuis `gearshare/` :

```bash
docker compose logs -f
```

Pour suivre seulement l’API et le frontend :

```bash
docker compose logs -f backend frontend
```

`Ctrl+C` arrête l’affichage des journaux, mais laisse les conteneurs tourner.

### 6. Arrêter et relancer GearShare

Pour arrêter les conteneurs sans supprimer les données PostgreSQL :

```bash
docker compose down
```

Pour relancer plus tard, retournez dans le dossier du projet et exécutez :

```bash
cd ~/Documents/fullstack/fullstack-data-application-2026/gearshare
docker compose up -d
docker compose ps
```

Docker Desktop doit être démarré. Il n’est pas nécessaire de reconstruire les images à chaque
reprise, sauf si le code, les dépendances ou les Dockerfiles ont changé. `docker compose down`
conserve le volume de la base ; ne lui ajoutez pas `-v` si vous voulez garder les données.

### 7. Consulter PostgreSQL (facultatif)

La base tourne dans le conteneur `db`. Le port PostgreSQL n’est pas publié sur l’ordinateur :
connectez-vous depuis le conteneur avec :

```bash
docker compose exec db psql -U gearshare -d gearshare
```

`-U gearshare` sélectionne l’utilisateur PostgreSQL et `-d gearshare` sélectionne la base. Dans
`psql`, quittez avec `\q`.

### 8. Lancer les tests backend (facultatif)

Démarrez d’abord les services avec `docker compose up -d`. La base de test se crée une seule fois
par volume PostgreSQL :

```bash
docker compose exec db createdb -U gearshare gearshare_test
```

Si `gearshare_test` existe déjà, passez cette commande. Lancez ensuite la suite :

```bash
docker compose run --rm backend pytest
```

Les tests utilisent `gearshare_test`, jamais la base de démonstration `gearshare`.

## Ports utilisés

GearShare utilise les ports `8080` (frontend) et `8000` (API). Le TP de la séance 4 utilise les
mêmes ports : ne lancez pas les deux en même temps. Pour passer de GearShare au TP, arrêtez
d’abord GearShare avec `docker compose down` depuis `gearshare/`, puis démarrez le TP depuis son
dossier.

## Démarrer le TP de la séance 4

Après avoir cloné le dépôt, depuis sa racine :

```bash
cd seances/seance-4-webapp/tp/projet-demo
test -f .env || cp .env.example .env
docker compose up --build -d
docker compose ps
```

Le TP répond sur <http://localhost:8080> et son API sur <http://localhost:8000/docs>. Pour
l’arrêter, exécutez `docker compose down` depuis `seances/seance-4-webapp/tp/projet-demo/`.

Le `.env.example` du TP contient une valeur fictive de développement adaptée au TP local. Aucun
appel à OpenSSL n’est requis pour démarrer ce TP en local.
