#!/usr/bin/env bash
set -e

mkdir -p logs data

pip install -r requirements.txt

echo "[STEP 2] Dev Container Started" >> logs/lab5.log

python -c "import requests; print('PKG_OK: requests')" >> logs/lab5.log
python -c "import ncclient; print('PKG_OK: ncclient')" >> logs/lab5.log
python -c "import dotenv; print('PKG_OK: python-dotenv')" >> logs/lab5.log
python -c "import xmltodict; print('PKG_OK: xmltodict')" >> logs/lab5.log
