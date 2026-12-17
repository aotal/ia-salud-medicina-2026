#!/usr/bin/env python3
"""Quarto post-render hook: adds referrerpolicy, web-share, meta referrer, and file:// fallback."""

from __future__ import annotations

import os
from pathlib import Path
import re

_IFRAME_TAG_RE = re.compile(r"<iframe\b([^>]*)>", re.IGNORECASE)
_YT_SRC_RE = re.compile(
    r'src=["\']https?://(?:www\.)?youtube(?:-nocookie)?\.com/embed/([A-Za-z0-9_-]{6,})[^"\']*["\']',
    re.IGNORECASE,
)
_REFERRER_META_TAG = '<meta name="referrer" content="strict-origin-when-cross-origin">'

_FILE_PROTOCOL_HELPER_JS = """<script data-antigravity-yt-helper="1">
(function () {
  if (window.location.protocol !== "file:") return;
  document.querySelectorAll('iframe[src*="youtube.com/embed/"], iframe[src*="youtube-nocookie.com/embed/"]').forEach(function (frame) {
    if (frame.dataset.ytLocalHintAdded === "1") return;
    frame.dataset.ytLocalHintAdded = "1";
    var m = (frame.getAttribute("src") || "").match(/embed\\/([A-Za-z0-9_-]{6,})/);
    if (!m) return;
    var vid = m[1];
    var watchUrl = "https://www.youtube.com/watch?v=" + vid;
    var host = frame.closest(".quarto-video") || frame.parentElement;
    if (!host) return;
    var card = document.createElement("div");
    card.style.cssText = "border:1px solid #cbd5e1;border-radius:8px;overflow:hidden;background:#0f172a;color:#f8fafc;position:relative;width:100%;height:100%;display:flex;flex-direction:column;justify-content:center;align-items:center;padding:1rem;text-align:center;gap:0.65rem;";
    card.innerHTML =
      '<img src="https://i.ytimg.com/vi/' + vid + '/hqdefault.jpg" alt="Miniatura YouTube" style="max-height:180px;border-radius:6px;object-fit:cover;opacity:0.9;">' +
      '<div style="font-size:0.9rem;">YouTube bloquea la reproducción incrustada en archivos locales (<code>file://</code>).</div>' +
      '<a href="' + watchUrl + '" target="_blank" rel="noopener noreferrer" class="btn btn-danger btn-sm" style="color:#fff;text-decoration:none;padding:0.4rem 0.9rem;border-radius:6px;background:#dc2626;font-weight:600;">Ver vídeo en YouTube</a>';
    frame.replaceWith(card);
  });
})();
</script>"""


def patch_html_text(html_text: str) -> tuple[str, bool]:
    changed = False
    has_youtube = False

    def _rewrite_iframe(match: re.Match[str]) -> str:
        nonlocal changed, has_youtube
        attrs = match.group(1)
        if not _YT_SRC_RE.search(attrs):
            return match.group(0)
        has_youtube = True
        new_attrs = attrs
        if re.search(r'\breferrerpolicy\s*=', new_attrs, flags=re.IGNORECASE):
            updated = re.sub(
                r'\breferrerpolicy\s*=\s*(["\']).*?\1',
                'referrerpolicy="strict-origin-when-cross-origin"',
                new_attrs,
                flags=re.IGNORECASE,
            )
            if updated != new_attrs:
                new_attrs = updated
                changed = True
        else:
            new_attrs = ' referrerpolicy="strict-origin-when-cross-origin"' + new_attrs
            changed = True

        allow_m = re.search(r'\ballow\s*=\s*(["\'])(.*?)\1', new_attrs, flags=re.IGNORECASE)
        if allow_m:
            cur_allow = allow_m.group(2)
            if "web-share" not in cur_allow.lower():
                new_allow = f"{cur_allow.rstrip('; ')}; web-share" if cur_allow.strip() else "web-share"
                new_attrs = (
                    new_attrs[: allow_m.start()]
                    + f'allow="{new_allow}"'
                    + new_attrs[allow_m.end() :]
                )
                changed = True
        else:
            new_attrs += ' allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"'
            changed = True

        stripped_lazy = re.sub(r'\s*\bloading\s*=\s*(["\'])lazy\1', "", new_attrs, flags=re.IGNORECASE)
        if stripped_lazy != new_attrs:
            new_attrs = stripped_lazy
            changed = True

        if re.search(r'\btitle\s*=\s*""', new_attrs, flags=re.IGNORECASE):
            new_attrs = re.sub(
                r'\btitle\s*=\s*""',
                'title="Reproductor de vídeo de YouTube"',
                new_attrs,
                count=1,
                flags=re.IGNORECASE,
            )
            changed = True
        elif not re.search(r'\btitle\s*=', new_attrs, flags=re.IGNORECASE):
            new_attrs += ' title="Reproductor de vídeo de YouTube"'
            changed = True
        return f"<iframe{new_attrs}>"

    updated_html = _IFRAME_TAG_RE.sub(_rewrite_iframe, html_text)
    if has_youtube:
        if not re.search(r'<meta\b[^>]*name=["\']referrer["\']', updated_html, flags=re.IGNORECASE):
            if "</head>" in updated_html:
                updated_html = updated_html.replace("</head>", f"{_REFERRER_META_TAG}\n</head>", 1)
                changed = True
        if 'data-antigravity-yt-helper="1"' not in updated_html and "</body>" in updated_html:
            updated_html = updated_html.replace("</body>", f"{_FILE_PROTOCOL_HELPER_JS}\n</body>", 1)
            changed = True
    return updated_html, changed


def main() -> None:
    out_dir = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_book"))
    if not out_dir.is_dir():
        return
    for html_file in out_dir.rglob("*.html"):
        if "site_libs" in html_file.parts:
            continue
        raw = html_file.read_text(encoding="utf-8")
        updated, changed = patch_html_text(raw)
        if changed:
            html_file.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
