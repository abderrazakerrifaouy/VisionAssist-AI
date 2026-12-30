# VisionAssist AI · YOLO26s

Prototype expérimental de détection de 34 catégories d’objets et d’obstacles. Le modèle détecte des objets dans une image. Une détection peut être fausse ou manquer un danger. Ce prototype ne fournit aucune garantie de navigation.

## Récupérer le modèle sur Windows

**Lancement Windows** — Après le clonage de la branche `dev`, double-cliquer sur [VisionAssist-Windows.cmd](VisionAssist-Windows.cmd) avec Git et uv installés. Le lanceur utilise l’archive officielle du dossier Téléchargements si elle est présente, ou la récupère sur GitHub. Il contrôle les empreintes, installe Ultralytics dans `.venv` pour cette copie, teste le modèle sur CPU et ouvre le dossier dans VS Code si la commande `code` est disponible. Pour préserver un autre environnement, utiliser un nouveau clone. On peut aussi déposer l’archive sur le lanceur.

### Commandes manuelles

Utiliser Git, Python 3.11 ou plus récent et [uv](https://docs.astral.sh/uv/) pour le test. Les commandes suivantes créent un nouveau dossier. Si le dépôt existe déjà, travailler depuis une copie propre de la branche `dev`.

```powershell
git clone --branch dev --single-branch https://github.com/abderrazakerrifaouy/VisionAssist-AI.git VisionAssist-5090
cd VisionAssist-5090
python training/visionassist/restore.py
uv run --no-project --python 3.12 training/visionassist/predict.py
```

Le script de restauration télécharge le [ZIP de l’expérience](https://github.com/abderrazakerrifaouy/VisionAssist-AI/releases/tag/yolo26s-v1-5090), vérifie son empreinte SHA-256 et celle de chaque fichier, puis installe le dossier `runs/yolo26s_kaggle_v1_5090/`. Une exécution existante est préservée. Pour la comparer à l’archive, ajouter `--verify`. Pour une archive déjà téléchargée, ajouter `--zip "C:\chemin\VisionAssist-YOLO26s-v1.zip"`.

Le dernier appel vérifie sur CPU le chargement des 34 classes et une passe sur une image vide. Pour essayer une photo locale, adapter son chemin. L’option `--save` écrit une copie annotée dans `runs/predictions/`.

```powershell
uv run --no-project --python 3.12 training/visionassist/predict.py "C:\chemin\rue.jpg" --save
```

## Résultats de validation

Consulter les [39 époques](experiments/yolo26s-v1/results.csv), les [34 classes](experiments/yolo26s-v1/per_class.csv), la [matrice de confusion](experiments/yolo26s-v1/confusion_matrix.csv) et le [résumé](experiments/yolo26s-v1/summary.json) directement dans GitHub.

Le modèle a atteint son meilleur score à l’époque **29**. Après dix époques sans amélioration, l’arrêt anticipé a terminé l’entraînement à l’époque **39 sur 50**. Utiliser `best.pt` pour les prédictions.

| Modèle | Précision | Rappel | mAP50 | mAP50–95 |
| --- | ---: | ---: | ---: | ---: |
| YOLO26s, 640 px, époque 29 | 70,77 % | 62,86 % | 66,05 % | 44,29 % |

À un seuil de confiance de 0,25, le modèle manque encore beaucoup de petits obstacles. Le tableau donne les annotations correctement détectées par classe et les omissions sur la validation.

| Classe | Détections correctes | Omissions | Rappel |
| --- | ---: | ---: | ---: |
| Feu de circulation (`traffic_light`) | 1 025 / 1 237 | 212 | 82,9 % |
| Personne (`person`) | 2 369 / 4 184 | 1 815 | 56,6 % |
| Nid-de-poule (`pothole`) | 162 / 372 | 210 | 43,5 % |
| Marche isolée (`step`) | 62 / 156 | 94 | 39,7 % |
| Revêtement tactile (`tactile_paving`) | 471 / 1 864 | 1 393 | 25,3 % |

Le débit médian pendant les lots mesurés après les 100 premiers lots de chaque époque a atteint 265 images/s. Les relevés du GPU, préparation et validation incluses, donnent une utilisation moyenne de 66,3 % et un maximum de 100 %.

La sélection du meilleur modèle utilise les 9 565 images de validation, soit 47 148 annotations. Les 5 061 images de test restent réservées à une évaluation ultérieure. Ces résultats ne mesurent donc pas la performance sur le jeu de test.

| Dans le dossier de l’expérience | Contenu |
| --- | --- |
| `weights/best.pt` | Modèle sélectionné pour l’inférence |
| `weights/last.pt` | Poids de la dernière époque terminée |
| `weights/resume.pt` | État de l’entraînement avant suppression de l’optimiseur |
| `results.csv`, `results.png` | Historique des pertes et des métriques |
| `summary.json`, `per_class.csv`, `confusion_matrix.csv` | Évaluation du meilleur modèle, globale et par classe |
| `validation/` | Matrices et courbes disponibles |
| `speed.csv`, `gpu.csv` | Débit par tranche de 100 lots et relevés du GPU toutes les 3 secondes |
| `args.yaml`, `input/` | Paramètres et chemins d’origine sur le serveur, versions et changements de lot |

Les colonnes de précision et de rappel du résumé suivent le calcul d’Ultralytics sur les courbes. Les colonnes suffixées `_025` sont calculées à partir de la matrice de confusion avec confiance 0,25 et IoU 0,45. Les lignes représentent les prédictions et les colonnes les annotations. Le temps d’inférence est mesuré par image en lot sur le serveur. Il ne représente pas la latence de la caméra sur un PC.

## Refaire l’entraînement

Le jeu [Kaggle VisionAssist v1](https://www.kaggle.com/datasets/abderrazakerrifaouy/visionassist-yolo26s-1c9b07496b) reste séparé des poids. Ce lancement utilise directement les 39 767 images d’entraînement de la version publiée. Il conserve les paramètres de détection du notebook 06, sans nouvelle passe de nettoyage, sans rééquilibrage et sans utiliser les listes locales de la variante A. Les partitions et l’ordre des classes sont contrôlés avant l’entraînement.

Sur une machine Linux avec PyTorch CUDA et torchvision compatibles, utiliser Python 3.12, une connexion Internet et une copie neuve de `dev`. Le serveur utilisait 70 Go de disque, 47 Go de mémoire partagée et une RTX 5090 de 32 Go. Prévoir plus de 50 Go de mémoire vive libre pour le cache seul. Sur une machine plus modeste, réduire `--batch` et `--workers` et ajouter `--no-cache`.

```bash
python -m pip install -r training/visionassist/requirements.txt
python training/visionassist/prepare.py --jobs 6
python training/visionassist/train.py --name essai_local --batch 64 --workers 12
python training/visionassist/export_run.py --name essai_local --output essai_local.zip
```

Le script de préparation restaure uniquement train et validation dans `data/row/`. Le script de lancement régénère les chemins locaux à partir des classes de `data_final.yaml`. Les chemins absolus du serveur dans l’archive servent de trace de l’expérience. Aucune donnée d’entraînement n’est requise pour la prédiction.

L’entraînement utilise YOLO26s pré-entraîné, 640 px, AMP, graine 42, un maximum de 50 époques et une patience de 10. Le mode déterministe est désactivé pour le débit. Les deux premières époques ont utilisé des lots de 64 et 12 processus de chargement. La suite a repris depuis le point de contrôle avec des lots de 88 et 8 processus. Le compteur `time` d’Ultralytics repart à zéro après une reprise. La durée du résumé additionne les phases et exclut la préparation des données.

Pour reprendre un essai interrompu après une époque enregistrée, conserver le même dossier, les mêmes données et le même nom, puis lancer `python training/visionassist/train.py --name essai_local --resume`. Les options `--batch` et `--workers` permettent un ajustement. Une expérience arrivée à son terme est destinée à l’inférence ou à un nouvel entraînement initialisé avec ses poids. Les fichiers de données, les identifiants et les photos d’exemple sont exclus de l’archive.
