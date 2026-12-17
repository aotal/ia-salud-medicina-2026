#!/usr/bin/env python3
"""Ensambla el portal unificado (_site/) con los 5 libros (HTML + PDF) y sus 27 prácticas."""

from __future__ import annotations

import os
import shutil
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", str(ROOT / "_site")))
BOOKS = [
    "datos-grado",
    "imagen-grado",
    "radiomica",
    "llm",
    "agentes-grado",
]


def _newest_mtime(paths: list[Path]) -> float:
    return max((p.stat().st_mtime for p in paths if p.exists()), default=0.0)


def _needs_book_render(book_dir: Path) -> bool:
    if os.environ.get("ASSEMBLE_FORCE") == "1":
        return True
    out_dir = book_dir / "_book"
    index_html = out_dir / "index.html"
    pdfs = list(out_dir.glob("*.pdf"))
    if not index_html.is_file() or not pdfs:
        return True
    src_files = (
        list(book_dir.glob("*.qmd"))
        + list(book_dir.glob("*.yml"))
        + list(book_dir.glob("*.bib"))
        + list((book_dir / "images").glob("*") if (book_dir / "images").is_dir() else [])
    )
    return _newest_mtime(src_files) > min(index_html.stat().st_mtime, pdfs[0].stat().st_mtime)


def build_books() -> None:
    for slug in BOOKS:
        book_dir = ROOT / "libros" / slug
        if not book_dir.is_dir():
            raise FileNotFoundError(f"Falta el directorio fuente del libro: {book_dir}")
        if _needs_book_render(book_dir):
            print(f"[assemble_site] Compilando libro HTML+PDF: {slug} ...")
            subprocess.run(["quarto", "render"], cwd=book_dir, check=True)
        else:
            print(f"[assemble_site] Reutilizando compilación vigente: {slug}")

        src_book = book_dir / "_book"
        dst_book = SITE_DIR / "libros" / slug
        if dst_book.exists():
            shutil.rmtree(dst_book)
        shutil.copytree(src_book, dst_book)


def build_practicas() -> None:
    practicas_root = ROOT / "practicas"
    for slug in BOOKS:
        slug_dir = practicas_root / slug
        if not slug_dir.is_dir():
            continue
        for cap_dir in sorted(p for p in slug_dir.iterdir() if p.is_dir() and p.name.startswith("cap")):
            qmd_file = cap_dir / "cuaderno_practica.qmd"
            html_file = cap_dir / "cuaderno_practica.html"
            if qmd_file.is_file():
                if os.environ.get("ASSEMBLE_FORCE") == "1" or not html_file.is_file() or qmd_file.stat().st_mtime > html_file.stat().st_mtime:
                    print(f"[assemble_site] Renderizando práctica HTML: {slug}/{cap_dir.name}")
                    subprocess.run(
                        ["quarto", "render", qmd_file.name, "--to", "html", "--embed-resources", "--standalone"],
                        cwd=cap_dir,
                        check=True,
                    )

            dst_cap = SITE_DIR / "practicas" / slug / cap_dir.name
            if dst_cap.exists():
                shutil.rmtree(dst_cap)
            dst_cap.mkdir(parents=True, exist_ok=True)

            zip_path = dst_cap / f"{cap_dir.name}.zip"
            with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for item in sorted(cap_dir.rglob("*")):
                    if item.is_dir():
                        continue
                    rel = item.relative_to(cap_dir)
                    if "__pycache__" in rel.parts or any(part.endswith("_files") for part in rel.parts):
                        continue
                    if item.name.endswith((".html", ".zip", ".pdf")):
                        continue
                    zf.write(item, arcname=f"{cap_dir.name}/{rel.as_posix()}")
                    out_item = dst_cap / rel
                    out_item.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(item, out_item)

            if html_file.is_file():
                shutil.copy2(html_file, dst_cap / html_file.name)


def main() -> None:
    SITE_DIR.mkdir(parents=True, exist_ok=True)
    build_books()
    build_practicas()
    (SITE_DIR / ".nojekyll").touch()
    print(f"[assemble_site] Portal ensamblado correctamente en {SITE_DIR}")


if __name__ == "__main__":
    main()
