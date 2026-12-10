#!/usr/bin/env bash
# Roteiro -> vídeo com narração e trilha.  Uso: scripts/video.sh roteiros/<slug>.json
set -euo pipefail
F="$1"
PASTA=$(mktemp -d)
R=$(python scripts/audio.py narrar "$F" "$PASTA")
SLUG=$(python -c "import json;print(json.load(open('$F'))['slug'])")
ROTEIRO="$R" SAIDA=saida python motor/motor.py render
python scripts/audio.py mixar "saida/$SLUG.mp4" "$PASTA"
cp "$PASTA/status.txt" saida/audio_status.txt 2>/dev/null || true
echo "$SLUG"
