# Choix du démarrage des migrations

## Réponses aux questions

1. Au deuxième `docker compose up`, le service `migrate` relance `alembic upgrade head`. Alembic voit que la base est déjà à la révision courante et ne modifie rien ; la commande réussit, puis l'API démarre.
2. Si une migration échoue, `migrate` s'arrête avec un code non nul. `docker compose ps -a` le montre en `Exited`, et ses logs donnent l'erreur Alembic. Pour un démarrage neuf, la condition `service_completed_successfully` empêche alors le backend de démarrer.
3. Le service `migrate` est une tâche unique du projet Compose ; les instances API attendent sa fin. En production, les migrations doivent rester un job de déploiement unique et sérialisé, avant de lancer ou remplacer les instances API.
4. `--reload` redémarre seulement Uvicorn quand le code Python change. Il ne relance pas les migrations. Pendant le développement, après une nouvelle migration, on peut lancer `docker compose run --rm migrate` ; un déploiement complet passe par `docker compose up`.

## Choix

J'utilise un service Compose `migrate`, construit depuis la même image que le backend. Il rend la migration visible comme une tâche distincte et, grâce à `service_completed_successfully`, bloque le démarrage neuf de l'API si elle échoue. Une migration n'est exécutée qu'une fois par lancement du projet, au lieu d'être lancée par chaque processus API.
