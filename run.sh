#!/usr/bin/env bash
# Launch Meta Translations - PDF Editor.
set -euo pipefail
cd "$(dirname "$0")"
source venv/bin/activate
exec streamlit run Home.py --server.port "${PORT:-8502}"
