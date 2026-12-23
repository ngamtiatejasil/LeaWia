# LeaWiA — Apprendre avec l'IA

Application web (Streamlit) d'estimation de la réussite étudiante et d'analyse de supports pédagogiques, avec assistant IA Groq et application Android compagnon.

## Fonctionnalités

1. **Prédiction** : estimation du pourcentage de réussite d'un étudiant (RandomForest + données CSV).
2. **Analyse de support** : dépôt d'un document (TXT, PDF, DOCX) → résumé et QCM générés par Groq (avec repli local).
3. **Assistant IA** : chat conversationnel avec Groq dans l'application web.
4. **App Android** : chat Groq natif (Kotlin) dans `android/`.

## Structure du projet

```
projet 365 - Copie/
├── app.py                     # Point d'entrée Streamlit
├── train_model.py             # Entraînement du modèle de prédiction
├── requirements.txt
├── .env.example               # Modèle de configuration (copier en .env)
├── datasets/
│   └── student_habits_performance_fr.csv
├── model/
│   └── success_model.joblib
├── interface/                 # Code de l'application web
│   ├── __init__.py            # main() : onglets
│   ├── prediction.py          # Onglet Prédiction
│   ├── support.py             # Onglet Analyse de support
│   ├── chat.py                # Onglet Assistant IA (Groq)
│   ├── groq_client.py         # Client API Groq
│   ├── document.py            # Extraction txt/pdf/docx
│   ├── summary.py             # Résumé extractif (repli local)
│   ├── quiz.py                # QCM local (repli)
│   ├── text_utils.py          # Utilitaires texte
│   └── config.py              # Chemins et features
├── android/                   # Application Android (Kotlin)
│   └── README.md
├── CAHIER_DES_CHARGES.md
└── CAHIER_DES_CHARGES.pdf
```

## Installation

```bash
pip install -r requirements.txt
```

## Configuration Groq

Copiez `.env.example` en `.env` et renseignez votre clé :

```
GROQ_API_KEY=votre_clé_ici
```

Obtenez une clé sur https://console.groq.com/keys
Sans clé, l'application fonctionne mais le résumé/QCM utilisent la méthode locale et l'onglet chat est désactivé.

## Entraînement du modèle

```bash
python train_model.py
```

Affiche MAE, RMSE, R² et sauvegarde `model/success_model.joblib`.

## Lancement

```bash
streamlit run app.py
```

## Déploiement

Ce dépôt est prêt à être poussé sur GitHub :

```bash
git remote add origin https://github.com/VOTRE_COMPTE/VOTRE_REPO.git
git push -u origin master
```

Pour héberger l'application en ligne, utilisez [Streamlit Community Cloud](https://share.streamlit.io) :
importez le dépôt, pointez vers `app.py`, et ajoutez `GROQ_API_KEY` dans les *secrets* de l'app.

## Application Android

Voir `android/README.md` — ouvrez le dossier `android/` dans Android Studio.
