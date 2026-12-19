# GearShare — projet du groupe

Application de prêt de matériel entre étudiants. Ce dossier contient le projet cumulatif, parti
du socle des TPs et prolongé avec ses nouvelles fonctionnalités. Les supports et copies
pédagogiques des TPs restent dans `seances/`.

## Démarrer

Depuis ce dossier, créez votre configuration locale, puis lancez les services :

```bash
cp .env.example .env
docker compose up --build -d
```

Remplacez le `JWT_SECRET` factice dans `.env` par une clé locale. Ne commitez jamais `.env`.

- Frontend : <http://localhost:8080>
- API : <http://localhost:8000/docs>

## Tests

La base de test est à créer une fois pour chaque nouveau volume PostgreSQL :

```bash
docker compose exec db createdb -U gearshare gearshare_test
docker compose run --rm backend pytest
```

## Migrations

Les migrations existantes s’appliquent au démarrage de Compose. Pour appliquer une migration
nouvellement ajoutée :

```bash
docker compose run --rm --build migrate
```

Les sessions utilisent un access token d’une heure et un refresh token rotatif valable 30 jours.
Le refresh token est stocké sous forme hachée en base et révoqué à la déconnexion.

Le backend est dans `backend/`, le frontend dans `frontend/` et la documentation du projet dans
`docs/`.
