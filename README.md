# GearShare et les TPs

- `gearshare/` : projet de groupe.
- `seances/` : cours et projets de TP.

## GearShare — premier lancement

Prérequis : Git et Docker Desktop démarré. Aucun Python, PostgreSQL, Node.js ou OpenSSL à
installer sur l’ordinateur.

```bash
cd ~/Documents
mkdir -p fullstack
cd fullstack
git clone https://github.com/TimotheeCrouzet/fullstack-data.git fullstack-data-application-2026
cd fullstack-data-application-2026/gearshare
test -f .env || cp .env.example .env
docker compose up --build -d
docker compose ps
```

`JWT_SECRET` dans `.env.example` fonctionne en local ; c’est une valeur publique de démo, à
remplacer avant déploiement.

### Ouvrir l’application

- Accueil : <http://localhost:8080>
- Catalogue : <http://localhost:8080/items>
- API : <http://localhost:8000/docs>

Le seed crée ces trois comptes de démonstration : `alice@gearshare.local`,
`bilal@gearshare.local`, `camille@gearshare.local`.

Mot de passe commun : `GearShareDemo2026!`

## GearShare — reprise et arrêt

Reprise après fermeture de Docker ou de l’ordinateur :

```bash
cd ~/Documents/fullstack/fullstack-data-application-2026/gearshare
docker compose up -d
docker compose ps
```

Arrêt, sans supprimer les données de la base :

```bash
docker compose down
```

## Commandes utiles (depuis `gearshare/`)

```bash
docker compose logs -f                          # suivre les journaux ; Ctrl+C les ferme
docker compose exec db psql -U gearshare -d gearshare  # ouvrir PostgreSQL
```

Quitter `psql` : `\q`. Pour reconstruire après une modification de dépendances ou de Dockerfile :
`docker compose up --build -d`.

### Tests backend (facultatif)

Créer la base de test une seule fois par volume PostgreSQL, puis lancer les tests :

```bash
docker compose exec db createdb -U gearshare gearshare_test
docker compose run --rm backend pytest
```

Si `gearshare_test` existe déjà, passer la première commande. Les tests utilisent cette base, pas
la base de démonstration.

## TP séance 4 (facultatif)

GearShare et le TP utilisent les mêmes ports. Arrêter l’un avant de démarrer l’autre.

```bash
cd ~/Documents/fullstack/fullstack-data-application-2026/seances/seance-4-webapp/tp/projet-demo
test -f .env || cp .env.example .env
docker compose up --build -d
docker compose ps
```

Frontend : <http://localhost:8080> · API : <http://localhost:8000/docs>

Arrêt depuis le dossier du TP : `docker compose down`.
