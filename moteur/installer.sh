#!/bin/sh
# Installe ce qu'il faut pour construire les vidéos : cairo, voix Piper, police Montserrat.
set -e
pip install --break-system-packages -q cairocffi piper-tts
V=~/.local/share/piper; mkdir -p "$V"
for f in fr_FR-siwis-medium.onnx fr_FR-siwis-medium.onnx.json; do
  [ -s "$V/$f" ] || curl -sSfL -o "$V/$f" "https://raw.githubusercontent.com/arkdevuk/Webpiper/HEAD/voices/$f"
done
mkdir -p ~/.fonts
[ -s ~/.fonts/Montserrat.ttf ] || curl -sSfL -o ~/.fonts/Montserrat.ttf "https://raw.githubusercontent.com/google/fonts/main/ofl/montserrat/Montserrat%5Bwght%5D.ttf"
fc-cache -f >/dev/null 2>&1 || true
echo "Installation OK"
