import pytesseract
from PIL import Image
from pathlib import Path
from tqdm import tqdm
import subprocess
import textwrap
import argparse

# -------------------------
# Config
# -------------------------
INPUT_DIR = Path("input")
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

# -------------------------
# Nettoyage minimal (optionnel)
# -------------------------
def clean_text(text):
    return text.strip()

# -------------------------
# OCR avec Tesseract
# -------------------------
def run_tesseract(file_path):
    try:
        # PDF multipage
        if file_path.suffix.lower() == ".pdf":
            from pdf2image import convert_from_path
            images = convert_from_path(str(file_path))
        else:
            images = [Image.open(file_path)]

        all_text = []
        for img in images:
            gray = img.convert("L")  # niveaux de gris
            text = pytesseract.image_to_string(gray, lang="fra", config="--psm 1 --oem 3")
            all_text.append(text)
        return "\n".join(all_text)
    except Exception as e:
        print(f"❌ Erreur OCR sur {file_path.name} : {e}")
        return None

# -------------------------
# Correction avec Ollama (segmentée)
# -------------------------
def correct_text_with_ollama(text, model_name="gemma3", chunk_size=2000):
    corrected_chunks = []

    for chunk in textwrap.wrap(text, width=chunk_size, break_long_words=False, replace_whitespace=False):
        prompt = f"""
Corrige le texte suivant issu d'un OCR :
- Corrige toutes les fautes
- Reconstitue les phrases complètes
- Garde les paragraphes (retours à la ligne)
- N'ajoute pas de texte et ne dis rien d'autre que le texte
Texte OCR :
{chunk}
"""
        try:
            result = subprocess.run(
                ["ollama", "run", model_name],
                input=prompt,
                capture_output=True,
                text=True,
                check=True
            )
            corrected_chunks.append(result.stdout.strip())
        except subprocess.CalledProcessError as e:
            print("❌ Erreur Ollama sur un chunk :", e)
            corrected_chunks.append(chunk)

    return "\n\n".join(corrected_chunks)

# -------------------------
# Traitement d’un fichier
# -------------------------
def process_file(file_path, model_name):
    print(f"\n📄 Traitement de {file_path.name}")
    text = run_tesseract(file_path)
    if not text:
        return

    text = clean_text(text)
    text = correct_text_with_ollama(text, model_name=model_name)

    out_txt = OUTPUT_DIR / f"{file_path.stem}.txt"
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write(text)
    print("✅ Sauvegardé :", out_txt)

# -------------------------
# Main
# -------------------------
def main():
    parser = argparse.ArgumentParser(description="OCR avec Tesseract et correction Ollama")
    parser.add_argument("--model", type=str, default="gemma3", help="Nom du modèle Ollama à utiliser")
    args = parser.parse_args()
    model_name = args.model

    exts = [".pdf", ".jpg", ".jpeg", ".png", ".tif", ".tiff"]
    files = [p for p in INPUT_DIR.rglob("*") if p.suffix.lower() in exts]
    print("📚 Fichiers détectés :", len(files))
    for f in tqdm(files):
        process_file(f, model_name=model_name)

if __name__ == "__main__":
    main()
