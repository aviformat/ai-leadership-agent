#!/usr/bin/env bash
# Run the AI Leadership Insight Agent (ingest or query).
# Usage: ./run.sh ingest [path_to_docs]  |  ./run.sh query "your question"
# Ensure .venv exists and deps are installed: python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

set -e
cd "$(dirname "$0")"

if [[ ! -d .venv ]]; then
  echo "Creating virtual environment..."
  python3 -m venv .venv
  .venv/bin/pip install -r requirements.txt
fi

source .venv/bin/activate

if [[ "$1" == "ingest" ]]; then
  DOCS_PATH="${2:-sample_docs}"
  echo "Ingesting documents from: $DOCS_PATH"
  python main.py ingest "$DOCS_PATH"
elif [[ "$1" == "query" ]]; then
  shift
  if [[ -z "$*" ]]; then
    echo "Usage: ./run.sh query \"Your question here\""
    exit 1
  fi
  python main.py query "$@"
else
  echo "Usage: ./run.sh ingest [path_to_docs]  |  ./run.sh query \"question\""
  exit 1
fi
