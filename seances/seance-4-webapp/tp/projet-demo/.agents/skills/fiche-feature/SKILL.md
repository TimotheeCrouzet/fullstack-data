---
name: fiche-feature
description: Rédige la fiche d'une nouvelle fonctionnalité de GearShare dans docs/features/<nom>/fiche.md. À utiliser lorsqu'on demande de cadrer, spécifier, décrire ou rédiger la PRD d'une feature, avant le plan ou le code.
---

# Rédiger une fiche feature

1. Commence par une série de questions sur le problème, les utilisateurs, les cas de refus et le hors-périmètre ; ne choisis pas les décisions produit à leur place.
2. Lis le code existant concerné (modèles, schémas, services, repositories, routers et frontend) avant l'évaluation technique.
3. Signale explicitement les prérequis absents, les impacts par couche, les risques et une estimation grossière.
4. Pars de `docs/templates/fiche-feature.md` et écris dans `docs/features/<nom>/fiche.md`.
5. Pour chaque user story, écris des critères Given/When/Then observables, dont au moins un refus.
6. Vérifie que les refus couvrent l'authentification, les droits, l'absence de ressource, les doublons et les données invalides selon le domaine.
7. Les critères décrivent le comportement visible, jamais une route, une classe, une table ou un code HTTP.
8. Dans « Options et compromis », propose les options et laisse les décisions ouvertes à l'utilisateur ; reporte ses choix et leurs raisons tels quels après arbitrage.
9. Garde le MVP explicite et sépare nettement ce qui est reporté ; n'ajoute pas d'exigences hors demande.
