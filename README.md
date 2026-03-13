# Workflow OCR avec Tesseract & Correction Ollama

Ce projet propose un workflow Python pour transformer des documents (images, PDF) en texte brut propre, optimisé pour être utilisé dans un système de **RAG (Retrieval-Augmented Generation)**.

Il utilise **Tesseract** pour l'extraction initiale du texte et **Ollama** pour corriger les erreurs d'OCR et reconstituer la structure des phrases.

## Prérequis

### 1. Dépendances Système (Linux/Ubuntu)
Le script nécessite l'installation de Tesseract (moteur OCR) et Poppler (pour la conversion des PDF).

```bash
sudo apt-get update
sudo apt-get install tesseract-ocr tesseract-ocr-fra poppler-utils
```

### 2. Ollama
Vous devez avoir [Ollama](https://ollama.com/) installé et le modèle de correction téléchargé (par défaut `gemma3`).

```bash
ollama pull gemma3
```

### 3. Dépendances Python
Installez les bibliothèques nécessaires :

```bash
pip install -r requirements.txt
```

## Structure du Projet

- `input/` : Placez ici vos fichiers à traiter (PDF, JPG, PNG, TIFF).
- `output/` : Les fichiers texte résultants seront générés ici.
- `ocr_tesseract_ollama.py` : Le script principal.

## Utilisation

1. Placez vos documents dans le dossier `input/`.
2. Lancez le script :

```bash
python ocr_tesseract_ollama.py
```

### Options
Vous pouvez spécifier un modèle Ollama différent via l'argument `--model` :

```bash
python ocr_tesseract_ollama.py --model llama3
```

## Fonctionnement
1. **OCR** : Tesseract extrait le texte brut (en mode français par défaut).
2. **Segmentation** : Le texte est découpé en morceaux pour respecter les limites de contexte des LLM.
3. **Correction LLM** : Ollama (Gemma 3) corrige les fautes de frappe, les erreurs de reconnaissance de caractères et reconstruit les paragraphes sans altérer le sens original.
4. **Export** : Sauvegarde dans `output/` au format `.txt`.
