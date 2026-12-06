# Structure du projet VisionAssist AI

Cette arborescence consolide la structure communiquée pour l’initialisation. Les 24 notebooks sont des canevas établis à partir du brief et des exigences; aucun résultat expérimental n’est prérempli.

```text
VisionAssist-AI/
├── docs/{requirements,architecture,uml,management,datasets,security,guides,reports}/
├── data/{raw,interim,processed,knowledge_base,evaluation,manifests}/
├── notebooks/ (24 canevas Jupyter)
├── data_engineering/{dags,ingestion,validation,preprocessing,analysis,pipelines,configs,utils}/
├── training/{detection,depth,evaluation,configs,tracking,outputs}/
├── ai/{computer_vision,safety,llm,rag,agents,guardrails,speech,workers,schemas,configs}/
├── backend/app/{domain,application,infrastructure,presentation,core}/
├── backend/migrations/
├── frontend/src/{components,pages,hooks,services,stores,types,routes,utils,styles}/
├── hardware/{webcam,raspberry_pi,esp32_cam,simulator,tests}/
├── models/{detection,depth,embeddings,stt,tts,registry,model_cards}/
├── mlops/{airflow,mlflow,prometheus,grafana,evidently,monitoring,deployment}/
├── tests/{unit,integration,api,e2e,acceptance,performance,security,accessibility,fixtures}/
├── docker/
├── scripts/
├── .github/workflows/
└── .vscode/
```

Les fichiers effectifs et les chemins générés sont inventoriés dans [PROJECT_TREE.txt](PROJECT_TREE.txt).
