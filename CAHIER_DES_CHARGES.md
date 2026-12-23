# Cahier des charges — LeaWiA

**Application d'estimation de la réussite étudiante et d'analyse de supports pédagogiques**

Version : 1.0 — Décembre 2026

---

## 1. Présentation du projet

LeaWiA est une application web (Streamlit) destinée aux étudiants et enseignants. Elle propose deux fonctionnalités principales :

1. **Prédiction** : estimation du pourcentage de réussite d'un étudiant à partir de ses habitudes de vie et caractéristiques personnelles, via un modèle de Machine Learning.
2. **Analyse de support** : dépôt d'un document pédagogique (texte, PDF, DOCX) pour générer automatiquement un résumé et un quiz de compréhension noté.

---

## 2. Objectifs

| # | Objectif | Priorité |
|---|----------|----------|
| OBJ-1 | Fournir une estimation chiffrée (0–100 %) de la réussite d'un étudiant | Haute |
| OBJ-2 | Classer le profil de risque (favorable / moyen / élevé) | Haute |
| OBJ-3 | Générer un résumé extractif d'un document déposé | Haute |
| OBJ-4 | Générer un QCM de compréhension et le corriger automatiquement | Haute |
| OBJ-5 | Permettre le réentraînement du modèle sur données CSV | Moyenne |

---

## 3. Acteurs

- **Étudiant** : saisit ses informations personnelles pour obtenir une estimation ; dépose ses supports de cours pour révision.
- **Enseignant / administrateur** : utilise les mêmes fonctionnalités ; peut réentraîner le modèle.

---

## 4. Environnement technique

### 4.1 Stack

| Composant | Technologie | Version |
|-----------|-------------|---------|
| Framework web | Streamlit | >= 1.30.0 |
| Langage | Python | 3.10+ |
| Manipulation de données | pandas, NumPy | >= 2.0.0 / >= 1.24.0 |
| Machine Learning | scikit-learn | >= 1.3.0 |
| Sérialisation modèle | joblib | >= 1.3.0 |
| Lecture PDF | pypdf | >= 4.0.0 |
| Lecture DOCX | python-docx | >= 1.1.0 |

### 4.2 Architecture

```
projet 365 - Copie/
├── app.py                  # Point d'entrée (lanceur Streamlit)
├── train_model.py          # Script d'entraînement du modèle
├── requirements.txt
├── datasets/
│   └── student_habits_performance_fr.csv
├── model/
│   └── success_model.joblib
└── interface/              # Package applicatif
    ├── __init__.py         # main() : configuration page + onglets
    ├── config.py           # Chemins et liste des features
    ├── prediction.py       # Onglet Prédiction (formulaire + inférence)
    ├── support.py          # Onglet Analyse de support
    ├── document.py         # Extraction de texte (txt/pdf/docx)
    ├── summary.py          # Résumé extractif par fréquence de mots
    ├── quiz.py             # Génération et correction du QCM
    └── text_utils.py       # Normalisation, phrases, tokens, stopwords
```

---

## 5. Spécifications fonctionnelles

### 5.1 Module Prédiction de réussite

#### 5.1.1 Entrées (features)

**Variables numériques (8)**

| Feature | Type | Contraintes UI |
|---------|------|----------------|
| `age` | entier | 15 – 40 ans, défaut 20 |
| `heures_etude_par_jour` | décimal | 0 – 16 h, pas 0.1, défaut 2.0 |
| `heures_reseaux_sociaux` | décimal | 0 – 16 h, pas 0.1, défaut 2.0 |
| `heures_netflix` | décimal | 0 – 16 h, pas 0.1, défaut 1.0 |
| `pourcentage_presence` | décimal | 0 – 100 %, pas 0.1, défaut 80.0 |
| `heures_sommeil` | décimal | 3 – 12 h, pas 0.1, défaut 7.0 |
| `frequence_exercice` | entier | 0 – 10, défaut 3 |
| `note_sante_mentale` | entier | 0 – 10, défaut 5 |

**Variables catégorielles (6)** — valeurs issues du CSV (`load_categories`), avec valeurs par défaut si le fichier est absent :

| Feature | Valeurs par défaut |
|---------|--------------------|
| `genre` | Femme, Homme, Autre |
| `emploi_a_temps_partiel` | Non, Oui |
| `qualite_alimentation` | Mauvaise, Moyenne, Bonne |
| `niveau_etudes_parentales` | Aucun, Lycee, Licence, Master |
| `qualite_internet` | Mauvaise, Moyenne, Bonne |
| `participation_extrascolaire` | Non, Oui |

#### 5.1.2 Traitement

- Le modèle est un **Pipeline scikit-learn** : `ColumnTransformer` (OneHotEncoder `handle_unknown="ignore"` sur les catégorielles + passthrough sur les numériques) suivi d'un **RandomForestRegressor** (300 arbres, `random_state=42`, `n_jobs=-1`).
- La cible est `note_examen` (pourcentage).
- La prédiction est **bornée entre 0 et 100**.

#### 5.1.3 Sorties

- Pourcentage de réussite estimé (affiché avec 1 décimale + barre de progression).
- Message de interprétation :
  - `>= 70 %` → « Profil plutôt favorable à la réussite. »
  - `>= 50 %` → « Résultats moyens : des ajustements peuvent améliorer la performance. »
  - `< 50 %` → « Risque élevé d'échec : un accompagnement est recommandé. »
- Erreur explicite si `model/success_model.joblib` est absent : inviter à exécuter `python train_model.py`.

### 5.2 Module Analyse de support

#### 5.2.1 Entrée

- Téléversement d'un fichier unique, formats acceptés : **.txt, .pdf, .docx**.

#### 5.2.2 Extraction de texte

| Format | Méthode |
|--------|---------|
| `.txt` | Décodage UTF-8 (erreurs ignorées) |
| `.pdf` | `pypdf.PdfReader`, concaténation du texte de chaque page |
| `.docx` | `python-docx`, concaténation des paragraphes |

- Erreurs gérées : bibliothèque manquante (ImportError), format non supporté (ValueError), erreur de lecture (affichage Streamlit).

#### 5.2.3 Résumé automatique

- Algorithme **extractif** (pas de LLM) :
  1. Découpage en phrases (`split_sentences`, seuil > 20 caractères).
  2. Comptage de fréquence des mots (> 3 lettres, hors stopwords français).
  3. Score de chaque phrase = somme des fréquences de ses mots / √(nombre de mots).
  4. Sélection des **5 meilleures phrases**, réordonnées dans l'ordre d'apparition.
- Sortie : liste de phrases affichée dans un expander « Résumé du document ».

#### 5.2.4 Génération du QCM

- **5 questions** maximum, format « Complétez la phrase : … _____ … ».
- Critères de sélection des phrases candidates : 8 à 35 tokens.
- Mot-clé choisi = token le plus fréquent (fréquence × longueur), ≥ 5 lettres, hors stopwords.
- Un mot-clé n'est utilisé qu'une seule fois.
- Le mot-clé est masqué dans la phrase affichée.

#### 5.2.5 Correction

- L'utilisateur saisit une réponse libre par question.
- Critère de correction (`answers_match`) :
  - égalité après normalisation (minuscules, sans accents, sans ponctuation), **ou**
  - inclusion mutuelle des chaînes normalisées, **ou**
  - similarité `SequenceMatcher` ≥ **0.75**.
- Sortie : score `X/5` + pourcentage, puis détail question par question (réponse utilisateur vs réponse attendue, statut Bien/Mal).

#### 5.2.6 État applicatif

- `st.session_state` conserve : `summary`, `quiz`, `answers`, `score`, `corrections`.
- Le bouton « Analyser le document » réinitialise les réponses et scores précédents.

### 5.3 Module Entraînement (`train_model.py`)

1. Chargement de `datasets/student_habits_performance_fr.csv` (erreur si absent).
2. Nettoyage : suppression des NaN et doublons.
3. Split train/test : **80/20**, `random_state=42`.
4. Entraînement du pipeline.
5. Évaluation : **MAE, RMSE, R²** affichés en console.
6. Sauvegarde du modèle dans `model/success_model.joblib` (création du dossier si besoin).

---

## 6. Spécifications non fonctionnelles

| Exigence | Détail |
|----------|--------|
| Performance | Cache Streamlit : `@st.cache_resource` (modèle), `@st.cache_data` (catégories) |
| Robustesse | Valeurs par défaut pour les listes déroulantes si le CSV est absent ; bornage de la prédiction [0, 100] |
| Maintenabilité | Code découpé en modules par responsabilité dans `interface/` |
| Portabilité | Chemins relatifs via `Path(__file__).resolve().parent` ; aucune configuration externe requise |
| Langue | Interface en français ; commentaires/docstrings en français |

---

## 7. Contraintes et limites connues

- Le résumé et le QCM reposent sur des **méthodes extractives statistiques** (fréquence de mots) : qualité limitée sur textes courts ou mal structurés ; pas de compréhension sémantique.
- Le QCM porte sur la **restitution de mots** (texte à trous), pas sur la compréhension profonde.
- Le modèle de prédiction dépend entièrement de la qualité et du volume du CSV fourni.
- Pas d'authentification, pas de base de données, pas de persistance des sessions au-delà de `session_state`.
- Formats de fichiers limités à txt/pdf/docx ; pas de gestion des fichiers scannés (PDF image sans texte).

---

## 8. Évolutions possibles (hors périmètre actuel)

- Intégration d'un LLM (API) pour résumé et QCM plus riches.
- Authentification et suivi des étudiants.
- Historique des prédictions et export des résultats.
- Tests unitaires automatisés.
- Interface multilingue.

---

## 9. Commandes d'utilisation

```bash
# Installation des dépendances
pip install -r requirements.txt

# Entraînement / réentraînement du modèle
python train_model.py

# Lancement de l'application
streamlit run app.py
```
