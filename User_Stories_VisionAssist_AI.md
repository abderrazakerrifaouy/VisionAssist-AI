# VisionAssist AI — User Stories et critères d’acceptation

**Version :** 1.0 | **Projet :** Fil Rouge – YouCode | **Méthodologie :** Agile Scrum

## Epic 1 – Acquisition et analyse visuelle

### US01 – Capture des images

**En tant que** personne non-voyante, **je souhaite** que les lunettes capturent mon environnement, **afin de** permettre son analyse.

**Critères d’acceptation :**

- [ ] La caméra peut être activée et désactivée.
- [ ] Les images sont transmises au traitement.
- [ ] Une déconnexion est détectée.
- [ ] Une notification sonore signale le dysfonctionnement.

### US02 – Détection des objets

**En tant que** personne non-voyante, **je souhaite** identifier les objets autour de moi, **afin de** comprendre mon environnement.

**Critères d’acceptation :**

- [ ] YOLO détecte les classes prises en charge.
- [ ] Chaque détection contient une classe, une bounding box et un score de confiance.
- [ ] Les prédictions sous le seuil configuré sont filtrées.
- [ ] Les résultats sont structurés en JSON.

### US03 – Estimation des distances

**En tant que** personne non-voyante, **je souhaite** connaître la distance approximative des objets, **afin de** comprendre leur proximité.

**Critères d’acceptation :**

- [ ] Le système estime les distances.
- [ ] Les distances sont exprimées en mètres si la méthode est calibrée.
- [ ] Les estimations sont comparées aux distances réelles.
- [ ] Les estimations non fiables sont signalées.

### US04 – Identification des directions

**En tant que** personne non-voyante, **je souhaite** connaître la position des objets, **afin de** comprendre leur emplacement.

**Critères d’acceptation :**

- [ ] Trois directions sont distinguées : gauche, droite et devant.
- [ ] La direction est calculée à partir de la position dans l’image.
- [ ] Chaque objet est associé à une direction relative au champ de vision.

### US05 – Priorisation des obstacles

**En tant que** personne non-voyante, **je souhaite** recevoir les informations importantes en priorité, **afin de** éviter la surcharge sonore.

**Critères d’acceptation :**

- [ ] Un niveau de priorité est attribué aux obstacles.
- [ ] La priorité tient compte de la distance, de la direction et du type d’objet.
- [ ] Les alertes prioritaires sont indépendantes du LLM et du RAG.
- [ ] Les répétitions sont limitées sans masquer les nouveaux risques.

## Epic 2 – Assistance et interaction vocale

### US06 – Description intelligente

**En tant que** personne non-voyante, **je souhaite** recevoir une description compréhensible, **afin de** connaître mon environnement.

**Critères d’acceptation :**

- [ ] Le LLM reçoit les détections structurées.
- [ ] La description est courte et compréhensible.
- [ ] Elle respecte les données détectées.
- [ ] Les incertitudes sont exprimées.

### US07 – Conversion texte en voix (TTS)

**En tant que** personne non-voyante, **je souhaite** écouter les descriptions, **afin de** recevoir les informations sans écran.

**Critères d’acceptation :**

- [ ] Le texte est converti en audio.
- [ ] La voix est intelligible.
- [ ] Les alertes prioritaires interrompent les descriptions ordinaires.
- [ ] Le volume est réglable.

### US08 – Reconnaissance vocale (STT)

**En tant que** personne non-voyante, **je souhaite** poser des questions oralement, **afin de** communiquer naturellement.

**Critères d’acceptation :**

- [ ] Le microphone capture la question.
- [ ] La parole est convertie en texte.
- [ ] Le texte est transmis à l’assistant.
- [ ] Une demande de répétition est émise si nécessaire.

### US09 – Assistant conversationnel

**En tant que** personne non-voyante, **je souhaite** poser des questions sur mon environnement, **afin de** recevoir des réponses adaptées.

**Critères d’acceptation :**

- [ ] Les données visuelles disponibles sont utilisées.
- [ ] Les réponses couvrent objets, distances et directions.
- [ ] Les réponses sont vocales.
- [ ] Les informations incertaines ne sont pas présentées comme confirmées.

### US10 – Mémoire conversationnelle

**En tant que** utilisateur, **je souhaite** conserver le contexte de la conversation, **afin de** éviter les répétitions.

**Critères d’acceptation :**

- [ ] Le contexte à court terme est conservé.
- [ ] Les questions de suivi sont comprises.
- [ ] Les observations anciennes ne sont pas présentées comme actuelles.
- [ ] L’historique peut être effacé.

## Epic 3 – RAG et système multi-agents

### US11 – Recherche contextuelle RAG

**En tant que** utilisateur, **je souhaite** obtenir des informations issues d’une base de connaissances, **afin de** recevoir des réponses documentées.

**Critères d’acceptation :**

- [ ] Les documents sont découpés et vectorisés.
- [ ] Les embeddings sont stockés dans une base vectorielle.
- [ ] Les documents pertinents sont récupérés.
- [ ] Le LLM exploite les informations récupérées.
- [ ] Les sources sont traçables.
- [ ] L’absence de résultat pertinent est signalée.

### US12 – Collaboration des agents

**En tant que** utilisateur, **je souhaite** bénéficier de plusieurs agents spécialisés, **afin de** recevoir des informations cohérentes.

**Critères d’acceptation :**

- [ ] Quatre agents au minimum collaborent : Perception, Safety, Knowledge et Communication.
- [ ] Chaque agent a une responsabilité définie.
- [ ] Les échanges sont structurés.
- [ ] LangGraph ou un équivalent orchestre le workflow.
- [ ] Les erreurs sont gérées et journalisées.

### US13 – Outils externes (Tools/MCP)

**En tant que** utilisateur, **je souhaite** utiliser des outils spécialisés, **afin de** bénéficier de fonctionnalités supplémentaires.

**Critères d’acceptation :**

- [ ] Au moins un outil externe est intégré.
- [ ] Les agents sélectionnent un outil adapté.
- [ ] Les paramètres sont validés.
- [ ] Les résultats sont exploités.
- [ ] Les erreurs externes sont gérées.

### US14 – Guardrails et validation

**En tant que** utilisateur, **je souhaite** recevoir des informations contrôlées, **afin de** limiter les risques d’erreur.

**Critères d’acceptation :**

- [ ] Les réponses respectent un format défini.
- [ ] Les objets et distances correspondent aux données disponibles.
- [ ] Les instructions dangereuses ou injustifiées sont bloquées.
- [ ] Les tentatives de manipulation sont détectées.
- [ ] Une réponse de secours est prévue.

## Epic 4 – Gestion des utilisateurs et interface web

### US15 – Inscription et authentification

**En tant que** utilisateur, **je souhaite** disposer d’un compte sécurisé, **afin de** protéger mes informations.

**Critères d’acceptation :**

- [ ] Inscription et connexion fonctionnelles.
- [ ] Mots de passe hachés de manière sécurisée.
- [ ] Authentification JWT.
- [ ] Les endpoints protégés refusent les accès non autorisés.
- [ ] Déconnexion possible.

### US16 – Préférences

**En tant que** utilisateur, **je souhaite** personnaliser mon assistant, **afin de** adapter son fonctionnement à mes besoins.

**Critères d’acceptation :**

- [ ] Sélection d’une langue prise en charge.
- [ ] Volume et vitesse réglables.
- [ ] Niveau de détail configurable.
- [ ] Préférences sauvegardées et restaurées.

### US17 – Interface web accessible

**En tant que** utilisateur, **je souhaite** disposer d’une interface accessible, **afin de** gérer mon assistant.

**Critères d’acceptation :**

- [ ] Interface React.
- [ ] Navigation clavier.
- [ ] Libellés accessibles.
- [ ] Compatibilité avec les lecteurs d’écran.
- [ ] Les informations importantes ne reposent pas uniquement sur la couleur.

### US18 – Tableau de bord administrateur

**En tant que** administrateur, **je souhaite** consulter les informations techniques, **afin de** superviser les performances.

**Critères d’acceptation :**

- [ ] Nombre de détections affiché.
- [ ] Temps de traitement affichés.
- [ ] Erreurs techniques affichées.
- [ ] Version du modèle affichée.
- [ ] Accès réservé aux utilisateurs autorisés.

## Epic 5 – Data Engineering et entraînement IA

### US19 – Collecte et préparation

**En tant que** Data Engineer, **je souhaite** préparer automatiquement les données, **afin de** disposer de datasets fiables.

**Critères d’acceptation :**

- [ ] Sources et licences documentées.
- [ ] Images invalides et doublons identifiés.
- [ ] Annotations vérifiées.
- [ ] Données sensibles anonymisées si nécessaire.
- [ ] Séparation train, validation et test sans fuite.

### US20 – Pipeline ETL

**En tant que** Data Engineer, **je souhaite** automatiser les traitements, **afin de** garantir leur reproductibilité.

**Critères d’acceptation :**

- [ ] Pipeline orchestré avec Airflow.
- [ ] Exécution automatique ou manuelle.
- [ ] Dépendances définies.
- [ ] Exécutions et erreurs journalisées.
- [ ] Données préparées versionnées.

### US21 – Entraînement YOLO

**En tant que** AI Engineer, **je souhaite** entraîner et optimiser un modèle, **afin de** améliorer les performances sur les obstacles ciblés.

**Critères d’acceptation :**

- [ ] Modèle pré-entraîné évalué comme référence.
- [ ] Fine-tuning sur dataset personnalisé.
- [ ] Plusieurs configurations comparées.
- [ ] Hyperparamètres documentés.
- [ ] Modèle final sauvegardé et réutilisable.

### US22 – Évaluation et versionnement

**En tant que** AI Engineer, **je souhaite** évaluer et suivre les modèles, **afin de** sélectionner le modèle adapté.

**Critères d’acceptation :**

- [ ] Precision, Recall, F1 et mAP calculés.
- [ ] Matrice de confusion générée.
- [ ] Temps d’inférence mesuré.
- [ ] Expériences enregistrées dans MLflow.
- [ ] Choix final justifié.
- [ ] Évaluation sur un jeu de test indépendant.

## Epic 6 – API et MLOps

### US23 – API REST

**En tant que** développeur, **je souhaite** exposer les fonctionnalités IA, **afin de** permettre leur utilisation par les interfaces.

**Critères d’acceptation :**

- [ ] API FastAPI.
- [ ] Endpoints de détection et d’assistance opérationnels.
- [ ] Entrées validées.
- [ ] Erreurs HTTP gérées.
- [ ] Swagger/OpenAPI disponible.

### US24 – Déploiement automatisé

**En tant que** MLOps Engineer, **je souhaite** automatiser le déploiement, **afin de** faciliter les mises à jour.

**Critères d’acceptation :**

- [ ] Composants conteneurisés avec Docker.
- [ ] GitHub Actions configuré.
- [ ] Tests automatiques.
- [ ] Déploiement bloqué si les tests obligatoires échouent.
- [ ] Versions déployées identifiables.

### US25 – Monitoring

**En tant que** MLOps Engineer, **je souhaite** surveiller les performances, **afin de** détecter les dysfonctionnements.

**Critères d’acceptation :**

- [ ] Prometheus collecte les métriques.
- [ ] Grafana affiche les métriques.
- [ ] Latence, erreurs et disponibilité surveillées.
- [ ] Seuils d’alerte configurés.
- [ ] Incidents journalisés.

### US26 – Data Drift

**En tant que** AI Engineer, **je souhaite** détecter les changements de données, **afin de** identifier une éventuelle dégradation.

**Critères d’acceptation :**

- [ ] Dataset de référence défini.
- [ ] Nouvelles caractéristiques comparées à la référence.
- [ ] Rapports Evidently AI.
- [ ] Alerte si seuil dépassé.
- [ ] Résultats conservés pour analyse.

## Epic 7 – Sécurité, conformité et qualité

### US27 – Protection des données

**En tant que** utilisateur, **je souhaite** protéger mes données personnelles, **afin de** préserver ma vie privée.

**Critères d’acceptation :**

- [ ] Images non conservées par défaut.
- [ ] Communications chiffrées.
- [ ] Suppression des données sur demande.
- [ ] Politique de confidentialité disponible.
- [ ] Obligations RGPD et AI Act analysées et documentées.

### US28 – Sécurisation de l’application

**En tant que** administrateur, **je souhaite** protéger le système, **afin de** empêcher les accès non autorisés.

**Critères d’acceptation :**

- [ ] Rôles et permissions vérifiés.
- [ ] Secrets absents du code source.
- [ ] Entrées validées.
- [ ] Bonnes pratiques OWASP appliquées.
- [ ] Événements de sécurité journalisés.

### US29 – Tests automatisés

**En tant que** développeur, **je souhaite** automatiser les tests, **afin de** limiter les régressions.

**Critères d’acceptation :**

- [ ] Tests unitaires disponibles.
- [ ] Tests d’intégration et API réalisés.
- [ ] Tests E2E disponibles.
- [ ] Modèles et réponses RAG évalués.
- [ ] Rapport de couverture généré.
- [ ] Tests intégrés à la CI/CD.

### US30 – Gestion des dysfonctionnements

**En tant que** personne non-voyante, **je souhaite** être informée des pannes, **afin de** ne pas dépendre d’informations incorrectes.

**Critères d’acceptation :**

- [ ] Panne caméra signalée vocalement.
- [ ] Perte de connexion détectée et signalée.
- [ ] Observations obsolètes non présentées comme actuelles.
- [ ] Mode dégradé si possible.
- [ ] Aucune garantie d’absence d’obstacles.
- [ ] Tests en environnement contrôlé.

## Priorisation du Product Backlog

| Priorité | User Stories |
|---|---|
| P0 – Principales | US01 à US09, US11, US12, US21, US23, US30 |
| P1 – Techniques et pédagogiques | US10, US13 à US15, US17, US19, US20, US22, US24 à US29 |
| P2 – Personnalisation et supervision | US16, US18 |

**Total : 7 Epics, 30 User Stories.** Les priorités sont provisoires. Les seuils quantitatifs seront définis après les premières expérimentations. Le dispositif est un prototype d’assistance, non un substitut à la canne blanche.
