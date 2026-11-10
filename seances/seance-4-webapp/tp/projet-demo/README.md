# Projet de travail — TP1 frontend

Copie de travail du projet de référence de la séance 2, préparée pour le
[TP1 frontend](../tp1-frontend.md). Le projet de référence reste inchangé.

L’API et ses tests sont dans `backend/`; l’application web est dans `frontend/`. Le fichier
`docker-compose.yml` lance les deux services.

Depuis ce dossier :

```bash
docker compose up --build -d
docker compose ps
docker compose exec backend pytest
```

Le backend répond sur `http://localhost:8000` et le frontend sur `http://localhost:8080`.
