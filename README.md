# GearShare et les TPs

Ce dépôt contient à la fois les supports et copies des TPs du cours, et le projet GearShare du
groupe.

## Structure

- [`seances/`](seances/README.md) contient les cours, les consignes et les copies pédagogiques des
  TPs. [`PRESENTATION.md`](seances/PRESENTATION.md) décrit le module et son évaluation ;
  [`OUTILS.md`](seances/OUTILS.md) explique l'installation des outils.
- [`gearshare/`](gearshare/README.md) contient l'application cumulative du groupe, partie du
  résultat des TPs et prolongée avec des fonctionnalités de projet.
- [`templates/`](templates/) contient les modèles de fiche feature et de plan.

Les dossiers `projet-demo` dans `seances/` sont des copies de travail propres aux TPs. Ils peuvent
répéter des fichiers et ne remplacent pas le projet cumulatif dans `gearshare/`.

## Lancer GearShare

Depuis la racine du dépôt :

```bash
cd gearshare
test -f .env || cp .env.example .env
docker compose up --build -d
docker compose ps
```

Le frontend est sur <http://localhost:8080> et la documentation API sur
<http://localhost:8000/docs>. Remplace le `JWT_SECRET` factice dans `.env` par une clé locale ; ne
commite jamais ce fichier. Les migrations existantes s'appliquent au démarrage.

Pour lancer les tests, crée d'abord la base de test une seule fois par volume PostgreSQL, puis
exécute la suite :

```bash
docker compose exec db createdb -U gearshare gearshare_test
docker compose run --rm backend pytest
```

Si `gearshare_test` existe déjà, passe directement à la commande pytest.

## Lancer le TP de la séance 4

Le projet de démonstration utilisé pour les TPs de frontend et backend/BDD se trouve dans
`seances/seance-4-webapp/tp/projet-demo/`. Depuis la racine du dépôt :

```bash
cd seances/seance-4-webapp/tp/projet-demo
test -f .env || cp .env.example .env
docker compose up --build -d
docker compose ps
```

Les autres TPs ont leurs propres dossiers `projet-demo` et consignes de lancement dans `seances/`.

GearShare et le TP exposent tous deux les ports `8000` et `8080`. Arrête les services du dossier
actif avec `docker compose down` avant de lancer l'autre.
