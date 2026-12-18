#!/usr/bin/env bash
set -euo pipefail

PORTAL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SAKAI_TOOL="/home/agente/mayordomo/.agents/skills/quarto-to-sakai/scripts/quarto_to_sakai.py"
MAYORDOMO_PROJ="/home/agente/mayordomo"

BOOKS_DEFAULT=(datos-grado imagen-grado radiomica llm agentes-grado)
SELECTED_BOOKS=()
OUT_ROOT="/home/agente/mayordomo/entregables/sakai_udl"
IMAGE_MODE="inline"
IMAGES_BASE_URL=""
MATH_MODE="unicode"
VIDEO_MODE="card"
ONLY_FILES=()
WITH_PRACTICAS=0

usage() {
  cat <<'EOF'
Uso: ./scripts/exportar_sakai_udl.sh [opciones]

Opciones:
  --book <slug>            Libro a exportar (repetible). Por defecto: los 5 libros.
                           Valores: datos-grado, imagen-grado, radiomica, llm, agentes-grado
  --only <archivo.html>    Convertir solo un capítulo HTML concreto (repetible; usar con 1 libro).
  --out-dir <ruta>         Carpeta raíz de salida (por defecto: /home/agente/mayordomo/entregables/sakai_udl).
  --image-mode <modo>      inline (defecto, <900 KB) | resources | none
  --images-base-url <url>  Prefijo URL en Sakai Recursos cuando --image-mode resources
                           (ej.: /access/content/group/ID_ASIGNATURA/libro)
  --math-mode <modo>       unicode (defecto) | mathjax | mathml
  --video-mode <modo>      card (defecto) | iframe | link
  --with-practicas         Exportar también los cuadernos de prácticas (.sakai.html sin TOC + .zip).
  -h, --help               Mostrar esta ayuda.
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --book)
      SELECTED_BOOKS+=("$2"); shift 2 ;;
    --only)
      ONLY_FILES+=("$2"); shift 2 ;;
    --out-dir)
      OUT_ROOT="$2"; shift 2 ;;
    --image-mode)
      IMAGE_MODE="$2"; shift 2 ;;
    --images-base-url)
      IMAGES_BASE_URL="$2"; shift 2 ;;
    --math-mode)
      MATH_MODE="$2"; shift 2 ;;
    --video-mode)
      VIDEO_MODE="$2"; shift 2 ;;
    --with-practicas)
      WITH_PRACTICAS=1; shift ;;
    -h|--help)
      usage; exit 0 ;;
    *)
      echo "Opción desconocida: $1" >&2
      usage; exit 1 ;;
  esac
done

if [[ ${#SELECTED_BOOKS[@]} -eq 0 ]]; then
  SELECTED_BOOKS=("${BOOKS_DEFAULT[@]}")
fi

if [[ ! -f "$SAKAI_TOOL" ]]; then
  echo "ERROR: No se encuentra quarto_to_sakai.py en $SAKAI_TOOL" >&2
  exit 1
fi

mkdir -p "$OUT_ROOT"

for slug in "${SELECTED_BOOKS[@]}"; do
  SRC_BOOK="$PORTAL_DIR/libros/$slug"
  if [[ ! -d "$SRC_BOOK" ]]; then
    echo "ERROR: No existe el libro '$slug' en $SRC_BOOK" >&2
    exit 1
  fi

  TMP_WORK="$(mktemp -d "/tmp/sakai_render_${slug}.XXXXXX")"
  trap 'rm -rf "$TMP_WORK"' EXIT

  echo "==> [$slug] Copiando fuentes temporales y compilando HTML con Mermaid en PNG..."
  rsync -a --exclude='_book/' --exclude='.quarto/' "$SRC_BOOK/" "$TMP_WORK/"
  (
    cd "$TMP_WORK"
    quarto render --to html -M mermaid-format:png --quiet
  )

  OUT_BOOK="$OUT_ROOT/$slug"
  rm -rf "$OUT_BOOK"
  mkdir -p "$OUT_BOOK"

  CONVERT_ARGS=(
    convert "$TMP_WORK/_book"
    --out-dir "$OUT_BOOK"
    --image-mode "$IMAGE_MODE"
    --math-mode "$MATH_MODE"
    --video-mode "$VIDEO_MODE"
    --lang auto
    --prefix-order
  )
  if [[ -n "$IMAGES_BASE_URL" ]]; then
    CONVERT_ARGS+=(--images-base-url "$IMAGES_BASE_URL/$slug")
  fi
  if [[ ${#ONLY_FILES[@]} -gt 0 ]]; then
    CONVERT_ARGS+=(--only "${ONLY_FILES[@]}")
  fi

  echo "==> [$slug] Convirtiendo a fragmentos compatibles con Sakai (AntiSamy)..."
  uv run --project "$MAYORDOMO_PROJ" python "$SAKAI_TOOL" "${CONVERT_ARGS[@]}"

  echo "==> [$slug] Auditando compatibilidad AntiSamy..."
  AUDIT_ARGS=(audit "$OUT_BOOK")
  if [[ "$MATH_MODE" == "mathml" ]]; then
    AUDIT_ARGS+=(--allow-mathml)
  fi
  uv run --project "$MAYORDOMO_PROJ" python "$SAKAI_TOOL" "${AUDIT_ARGS[@]}"

  rm -rf "$TMP_WORK"
  trap - EXIT

  if [[ $WITH_PRACTICAS -eq 1 && -d "$PORTAL_DIR/practicas/$slug" ]]; then
    echo "==> [$slug] Exportando prácticas a Sakai (--no-toc) + paquetes .zip..."
    OUT_PRAC_ROOT="$OUT_ROOT/${slug}_practicas"
    rm -rf "$OUT_PRAC_ROOT"
    mkdir -p "$OUT_PRAC_ROOT"

    for cap_dir in "$PORTAL_DIR/practicas/$slug"/cap*; do
      [[ -d "$cap_dir" ]] || continue
      cap_name="$(basename "$cap_dir")"
      qmd_file="$cap_dir/cuaderno_practica.qmd"
      [[ -f "$qmd_file" ]] || continue

      TMP_PRAC="$(mktemp -d "/tmp/sakai_prac_${slug}_${cap_name}.XXXXXX")"
      rsync -a --exclude='__pycache__/' --exclude='*.html' --exclude='*.zip' --exclude='*_files/' "$cap_dir/" "$TMP_PRAC/"
      (
        cd "$TMP_PRAC"
        quarto render cuaderno_practica.qmd --to html -M mermaid-format:png --quiet
      )

      OUT_CAP="$OUT_PRAC_ROOT/$cap_name"
      mkdir -p "$OUT_CAP"
      uv run --project "$MAYORDOMO_PROJ" python "$SAKAI_TOOL" \
        convert "$TMP_PRAC" \
        --only cuaderno_practica.html \
        --out-dir "$OUT_CAP" \
        --image-mode "$IMAGE_MODE" \
        --math-mode "$MATH_MODE" \
        --video-mode "$VIDEO_MODE" \
        --lang auto \
        --no-toc
      uv run --project "$MAYORDOMO_PROJ" python "$SAKAI_TOOL" audit "$OUT_CAP"

      python3 - "$cap_dir" "$OUT_CAP/${cap_name}.zip" "$cap_name" <<'PYEOF'
import sys, zipfile
from pathlib import Path
src = Path(sys.argv[1])
dst = Path(sys.argv[2])
name = sys.argv[3]
with zipfile.ZipFile(dst, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for item in sorted(src.rglob("*")):
        if item.is_dir():
            continue
        rel = item.relative_to(src)
        if "__pycache__" in rel.parts or any(p.endswith("_files") for p in rel.parts):
            continue
        if item.name.endswith((".html", ".pdf", ".zip")):
            continue
        zf.write(item, arcname=f"{name}/{rel.as_posix()}")
PYEOF
      rm -rf "$TMP_PRAC"
    done
  fi
done

echo ""
echo "Exportación Sakai UdL completada en: $OUT_ROOT"
