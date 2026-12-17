#!/usr/bin/env bash
set -euo pipefail

PORTAL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROJECTS_DIR="/home/agente/antigravity_quarto/projects"
BOOKS=(datos-grado imagen-grado radiomica llm agentes-grado)

echo "==> Sincronizando fuentes desde $PROJECTS_DIR hacia $PORTAL_DIR..."
for slug in "${BOOKS[@]}"; do
  mkdir -p "$PORTAL_DIR/libros/$slug" "$PORTAL_DIR/practicas/$slug"
  rsync -a --delete \
    --exclude='_book/' --exclude='.quarto/' --exclude='__pycache__/' \
    --exclude='/*.pdf' --exclude='/*.log' --exclude='/*.tex' \
    "$PROJECTS_DIR/$slug/quarto_book/" "$PORTAL_DIR/libros/$slug/"
  rsync -a --delete \
    --exclude='__pycache__/' --exclude='*.html' --exclude='*.pdf' --exclude='*_files/' \
    "$PROJECTS_DIR/$slug/practicas/" "$PORTAL_DIR/practicas/$slug/"
  if [ -d "$PROJECTS_DIR/$slug/quarto_book/_book" ]; then
    rsync -a --delete "$PROJECTS_DIR/$slug/quarto_book/_book/" "$PORTAL_DIR/libros/$slug/_book/"
  fi
done

cd "$PORTAL_DIR"
git add -A
if ! git diff --cached --quiet; then
  git commit -m "${1:-Actualizar fuentes del portal y libros}"
fi
git push origin main

echo "==> Publicando portal unificado en GitHub Pages (gh-pages)..."
quarto publish gh-pages --no-prompt --no-browser
echo "==> Publicación completada."
