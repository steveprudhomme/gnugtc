#!/usr/bin/env sh
set -eu

python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[ocr-tesseract]'
printf '%s\n' 'Installation terminée. Activez avec: . .venv/bin/activate'
