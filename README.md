# Mini Projet RAG PDF

Application RAG (Retrieval-Augmented Generation) pour interroger un PDF via une interface web FastAPI.

Le projet prend un PDF, nettoie le texte, construit des chunks, retrouve les passages les plus pertinents avec un moteur hybride (embeddings + BM25), puis genere une reponse avec Gemini.

## Objectif

Ce projet sert a:

- construire une pipeline RAG de bout en bout,
- separer proprement l'orchestration web et la logique metier,
- afficher les resultats retrieval dans une interface web exploitable.

## Ce que le projet fait

1. Upload d'un PDF depuis l'interface.
2. Extraction du texte page par page.
3. Nettoyage du document (pagination, bruit recurrent, normalisation des lignes vides).
4. Decoupage en chunks (RecursiveCharacterTextSplitter).
5. Indexation hybride:
   - vectorielle: SentenceTransformers + cosine
   - lexicale: BM25
   - fusion: score final pondere par `alpha`
6. Generation de reponse avec Gemini a partir des meilleurs chunks.
7. Affichage optionnel des chunks (score global, score vectoriel, score BM25, page/chunk id).

## Architecture actuelle

```text
mini-projet/
|- app_fastapi.py         # Routes FastAPI (orchestration web)
|- pipeline_rag.py        # Service metier RAG (extraction -> nettoyage -> retrieval -> LLM)
|- src/processing/extracteur_pdf.py      # Extraction PDF (PyMuPDF)
|- src/processing/pdf_cleaner.py         # Nettoyage texte
|- src/indexing/hybrid_basic.py          # Retrieval hybride (embeddings + BM25)
|- src/indexing/chunking_recursive.py    # Chunking recursif
|- src/llm/LLM.py                        # Appel Gemini
|- config.py              # Parametres centralises
|- doctest.py             # Script CLI de test manuel de la pipeline
|- templates/index.html   # UI Jinja2
|- static/css/app.css     # Styles
|- static/js/app.js       # Interactions front (drag/drop, spinner)
|- tests/                 # Tests unitaires
```

## Flux technique (web)

### 1) FastAPI (routes minces)

`app_fastapi.py`Les routes:

- `/` rend la page,
- `/upload` sauvegarde le PDF,
- `/ask` delegue la question a `PipelineRAG`.

### 2) Service metier

`pipeline_rag.py` centralise:

- extraction (`ExtracteurPDF`),
- nettoyage (`src.processing.pdf_cleaner`),
- chunking (`src.indexing.chunking_recursive`),
- retrieval (`src.indexing.hybrid_basic`),
- generation (`src.llm.LLM`).

Il inclut aussi un cache memoire de retriever pour eviter de reconstruire l'index a chaque question.

### 3) Nettoyage

`src/processing/pdf_cleaner.py`:

- nettoie les lignes (espaces/controles),
- detecte les en-tetes/pieds recurrentes,
- supprime pagination et bruit,
- recompose le texte.

### 4) Retrieval hybride

`src/indexing/hybrid_basic.py`:

- embeddings du corpus (`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`),
- index BM25 sur tokens,
- normalisation min-max des scores,
- fusion lineaire: `alpha * vectoriel + (1 - alpha) * bm25`.

### 5) Frontend

UI server-side (Jinja2) avec:

- drag and drop,
- affichage des chunks,
- spinner de chargement pour upload et question.

## Configuration

Tous les parametres centraux sont dans `config.py`:

- `CHEMIN_PDF`
- `TAILLE_CHUNK`
- `CHEVAUCHEMENT_CHUNK`
- `ALPHA_HYBRIDE`
- `N_TOP_RESULTATS`
- `GEMINI_API_KEY` (variable d'environnement recommandee)

## Installation

## Prerequis

- Python 3.10+
- Environnement virtuel recommande

## Dependances minimales

```bash
pip install fastapi uvicorn jinja2 python-multipart pymupdf langchain-text-splitters rank-bm25 sentence-transformers numpy google-generativeai
```

## Variable d'environnement Gemini

PowerShell:

```powershell
$env:GEMINI_API_KEY="votre_cle_api"
```

Windows persistant:

```powershell
setx GEMINI_API_KEY "votre_cle_api"
```

## Lancer l'application web

```bash
uvicorn app_fastapi:app --reload
```

Puis ouvrir:

`http://127.0.0.1:8000`

Alternative Windows:

- lancer `run_app.bat`

## Utilisation (web)

1. Uploader un PDF.
2. Poser une question.
3. Lire la reponse.
4. Activer "Afficher les top chunks" pour inspecter le retrieval.

## Script CLI

`doctest.py` permet de tester la pipeline en terminal (mode interactif question/reponse).

```bash
python doctest.py
```
