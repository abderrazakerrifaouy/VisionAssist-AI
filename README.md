# VisionAssist-AI

## Présentation

VisionAssist AI est un prototype pédagogique d’assistance multimodale destiné aux personnes non-voyantes et malvoyantes. Il vise à transformer des informations visuelles en descriptions vocales en combinant vision par ordinateur, estimation de profondeur, traitement de la parole, LLM, RAG et agents collaboratifs. Il ne remplace pas la canne blanche et ne constitue pas un dispositif certifié de navigation.

## Objectifs

- Détecter des objets et présenter leur position relative; ne communiquer une distance métrique qu’après calibration et évaluation.
- Prioriser les alertes avec un chemin indépendant du LLM et du RAG.
- Fournir des réponses vocales contextualisées, avec incertitudes et sources.
- Préparer des pipelines de données, d’entraînement, d’évaluation et de déploiement traçables.
- Concevoir une API et une interface accessibles, sécurisées et testables.

## Architecture et technologies

Monorepo modulaire selon Clean Architecture et Modular Monolith. Les modules métier sont isolés; les échanges événementiels et agents spécialisés (Perception, Safety, Knowledge, Communication) sont préparés. Technologies envisagées : Python, FastAPI, React/TypeScript, PyTorch/YOLO, OpenCV, ByteTrack, LangGraph, Qdrant, PostgreSQL, Redis, Airflow, MLflow, Docker, Prometheus, Grafana, Evidently AI, Pytest et Playwright. Versions, fournisseurs et matériel restent à valider.

Voir l’[architecture générale](docs/architecture/architecture_generale.md), la [structure complète](PROJECT_STRUCTURE.md) et [l’arbre du projet](PROJECT_TREE.txt).

## Responsabilités des modules

- `docs/` : exigences, architecture, UML, gestion, données, sécurité et rapports.
- `data/`, `data_engineering/`, `notebooks/` : préparation et exploration des données.
- `training/`, `ai/`, `models/` : expérimentation, capacités IA et artefacts.
- `backend/`, `frontend/`, `hardware/` : API, interface accessible et prototypes.
- `mlops/`, `docker/`, `.github/` : orchestration, suivi, supervision et préparation du déploiement.
- `tests/`, `scripts/` : stratégie de tests et automatisation future.

## Phases prévues

1. Initialisation et validation des exigences et risques.
2. Sources, licences et préparation des données.
3. Baselines de détection et profondeur, calibration et évaluation.
4. RAG, agents, garde-fous et interaction vocale.
5. API, interface accessible et prototype matériel.
6. Tests, sécurité, conformité, MLOps et documentation.

## Statut

**Phase actuelle : initialisation du projet.** Le dépôt contient le squelette et des canevas; fonctionnalités, pipelines, modèles et services ne sont pas implémentés. Les tests fonctionnels restent en attente. Voir [PROJECT_STATUS.md](PROJECT_STATUS.md) et le [rapport de vérification](STRUCTURE_VERIFICATION_REPORT.md).

## Configuration et limites

Les versions de dépendances ne sont pas fixées. Ne lancez pas Compose avant d’avoir validé la configuration locale. Les images ne doivent pas être conservées par défaut. Ne commitez aucun secret, donnée personnelle, dataset ou poids de modèle. Le système est expérimental, peut manquer des obstacles et ne garantit pas la sécurité de déplacement. Les licences, la rétention, le RGPD et l’AI Act doivent être analysés avant usage réel.
