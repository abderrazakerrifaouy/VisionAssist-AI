# Cahier des charges — VisionAssist AI

## Lunettes intelligentes pour les personnes non-voyantes

- **Établissement :** YouCode
- **Projet :** Fil Rouge — Intelligence Artificielle
- **Modalité :** Individuel
- **Version :** 1.0
- **Lancement :** 04/12/2026
- **Livraison :** 26/03/2027
- **Soutenance :** à partir du 29/03/2027

## 1. Contexte
Les personnes non-voyantes et malvoyantes rencontrent des difficultés pour identifier les objets, comprendre leur environnement et détecter certains obstacles. VisionAssist AI vise à transformer les informations visuelles en informations vocales accessibles grâce à une caméra et à un système intelligent.

## 2. Problématique
Comment combiner la vision par ordinateur, les LLM, le RAG et les systèmes multi-agents pour améliorer la compréhension de l’environnement des personnes non-voyantes grâce à une assistance vocale ?

## 3. Objectifs
Développer un assistant multimodal capable de détecter les objets, estimer leurs distances et directions, prioriser les alertes, générer des descriptions vocales et répondre aux questions de l’utilisateur. Intégrer un RAG, au moins quatre agents collaboratifs, une API sécurisée, une interface accessible et des pipelines automatisés de données, d’entraînement et de déploiement.

## 4. Public cible
Personnes non-voyantes et malvoyantes, associations d’accompagnement et administrateurs du système.

## 5. Périmètre
**Inclus :** acquisition vidéo, détection d’objets, estimation des distances, identification des directions, alertes vocales, assistant conversationnel, recherche documentaire, préférences utilisateur et supervision.

**Exclus :** navigation GPS autonome, reconnaissance faciale, fabrication industrielle, remplacement de la canne blanche et garantie de détection de tous les dangers. Le système est un prototype expérimental, non un dispositif certifié de navigation.

## 6. Besoins fonctionnels

| ID | Fonctionnalité | Priorité |
|---|---|---|
| BF01 | Acquisition des images | Haute |
| BF02 | Détection des objets | Haute |
| BF03 | Estimation des distances | Haute |
| BF04 | Identification des directions | Haute |
| BF05 | Priorisation des alertes | Haute |
| BF06 | Génération de descriptions | Haute |
| BF07 | Synthèse vocale TTS | Haute |
| BF08 | Reconnaissance vocale STT | Haute |
| BF09 | Assistant conversationnel LLM | Haute |
| BF10 | Recherche contextuelle RAG | Haute |
| BF11 | Collaboration multi-agents | Haute |
| BF12 | Gestion des utilisateurs | Haute |
| BF13 | Dashboard React | Haute |
| BF14 | Préférences vocales | Moyenne |
| BF15 | Supervision des performances | Haute |

## 7. Besoins non fonctionnels

| ID | Exigence | Description |
|---|---|---|
| BNF01 | Performance | Réduire la latence de traitement et de génération audio. |
| BNF02 | Accessibilité | Compatibilité avec les lecteurs d’écran. |
| BNF03 | Sécurité | Protéger les API et les données. |
| BNF04 | Fiabilité | Gérer les erreurs et les prédictions incertaines. |
| BNF05 | Maintenabilité | Architecture modulaire et documentée. |
| BNF06 | Scalabilité | Permettre l’évolution des composants. |
| BNF07 | Confidentialité | Limiter la collecte et la conservation des images. |
| BNF08 | Disponibilité | Prévoir un mode dégradé. |
| BNF09 | Traçabilité | Suivre les modèles et événements techniques. |

## 8. Architecture fonctionnelle

```mermaid
flowchart TD
 A[Caméra] --> B[YOLO]
 A --> C[Depth Estimation]
 B --> D[Données structurées JSON]
 C --> D
 D --> E[Analyse et priorisation]
 E --> F[Multi-agents / LLM / RAG]
 F --> G[Text-to-Speech]
 E --> H[Alertes prioritaires directes]
 H --> G
 G --> I[Utilisateur]
```
Les alertes prioritaires suivent un chemin indépendant du LLM et du RAG. Les distances métriques nécessitent une méthode calibrée et validée.

## 9. Architecture multi-agents

| Agent | Responsabilité |
|---|---|
| Perception Agent | Analyser les détections et distances. |
| Safety Agent | Prioriser les risques potentiels. |
| Knowledge Agent | Rechercher les informations pertinentes dans le RAG. |
| Communication Agent | Générer des réponses adaptées et compréhensibles. |

Orchestration avec LangGraph, outils externes ou MCP, mémoire conversationnelle, validation et guardrails. Le RAG s’appuie sur une base documentaire relative à l’accessibilité, aux lieux documentés et à l’utilisation du système.

## 10. Data Engineering
Collecte des datasets, nettoyage, validation, anonymisation, annotation, augmentation, séparation entraînement/validation/test, orchestration Airflow et journalisation. Documenter les sources, licences et contraintes légales.

## 11. Développement IA
Fine-tuning de YOLO sur des données adaptées aux obstacles du quotidien. Comparaison avec le modèle pré-entraîné, optimisation et versionnement MLflow. Évaluation : Precision, Recall, F1-score, mAP50, mAP50-95, matrice de confusion, latence, erreur de distance et taux de non-détection des obstacles.

## 12. Technologies envisagées

| Domaine | Technologie |
|---|---|
| Langage | Python |
| Vision | OpenCV, YOLO, PyTorch |
| Profondeur | Depth Anything V2 ou caméra de profondeur |
| Tracking | ByteTrack |
| LLM | API externe ou modèle local |
| RAG | LangChain, Qdrant |
| Multi-agents | LangGraph |
| STT | Whisper |
| TTS | Piper ou API TTS |
| Backend | FastAPI, Swagger/OpenAPI |
| Frontend | React |
| Base de données | PostgreSQL |
| Authentification | JWT / OAuth2 |
| ETL | Apache Airflow |
| Expériences | MLflow |
| Déploiement | Docker, GitHub Actions |
| Monitoring | Prometheus, Grafana |
| Data Drift | Evidently AI |
| Tests | Pytest, Playwright |
| Gestion de projet | Trello ou Jira |
| Modélisation | UML |

## 13. Sécurité et conformité
Authentification, autorisation, chiffrement des communications, validation des entrées, bonnes pratiques OWASP, politique de conservation et suppression, logs et audit, analyse des obligations RGPD et AI Act, guardrails contre les réponses non fondées. Les images capturées ne sont pas conservées par défaut. La conformité reste à vérifier selon l’usage prévu.

## 14. Contraintes
Réalisation individuelle, durée et budget limités, qualité des datasets, précision des distances, latence, consommation énergétique, conditions de luminosité et risques de non-détection. Le matériel définitif reste à sélectionner.

## 15. Livrables
- Cahier des charges et spécifications fonctionnelles et techniques.
- User stories et critères d’acceptation, diagrammes UML et tableau Trello/Jira.
- Dataset documenté, scripts et pipeline ETL automatisé avec logs.
- Modèles entraînés, notebooks, rapport d’évaluation et suivi MLflow.
- RAG opérationnel, quatre agents collaboratifs, outils, mémoire et guardrails.
- API REST FastAPI sécurisée et documentée, interface React accessible.
- Prototype de capture et assistance vocale.
- CI/CD, Docker, monitoring et détection du drift.
- Tests unitaires, API, intégration, E2E et rapport de couverture.
- Documentation sécurité et conformité, code GitHub.
- Rapport final, présentation et export des tâches.

## 16. Planning prévisionnel

| Période | Travaux |
|---|---|
| Décembre 2026 | Analyse, cahier des charges, UML et préparation des données. |
| Janvier 2027 | ETL, entraînement YOLO et estimation des distances. |
| Février 2027 | LLM, RAG, agents, API et React. |
| Mars 2027 | Prototype matériel, MLOps, sécurité, tests et documentation. |

## 17. Critères de réussite
Détection et estimation évaluées, assistance vocale fonctionnelle, interaction conversationnelle, RAG évalué, collaboration effective des quatre agents, API et interface opérationnelles, pipelines automatisés, supervision et prise en compte de la sécurité et de l’accessibilité. Les seuils quantitatifs seront définis après les premières expérimentations.

## 18. Résultat attendu
Une solution multimodale transformant les informations visuelles en informations vocales pertinentes, tout en mobilisant les compétences du référentiel YouCode.

> Version initiale : nom, technologies, planning et matériel restent à valider avec le formateur. Le prototype ne remplace pas les aides à la mobilité existantes.
