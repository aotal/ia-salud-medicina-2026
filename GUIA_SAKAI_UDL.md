# Guía Rápida: Exportación de los Libros a Sakai (Campus Virtual UdL)

Esta guía explica cómo utilizar `scripts/exportar_sakai_udl.sh` para convertir cualquiera de los cinco libros del curso (`datos-grado`, `imagen-grado`, `radiomica`, `llm`, `agentes-grado`) en fragmentos HTML compatibles con **OWASP AntiSamy** en **Lliçons (Lessons)** de Sakai (Universitat de Lleida).

> Las **prácticas Python** (`cuaderno_practica.qmd`, scripts `.py` y datasets `.csv`/`.npy`) no se convierten a HTML de Sakai: se recomienda enlazarlas directamente desde Sakai hacia el portal (<https://aotal.github.io/ia-salud-medicina-2026/>) mediante *Afegeix un enllaç web*.

---

## 1. ¿Qué hace automáticamente el script?

1. **No altera el portal web ni GitHub Pages:** copia las fuentes del libro a una carpeta temporal en `/tmp/`.
2. **Rasteriza diagramas `{mermaid}` a PNG (`-M mermaid-format:png`):** como Sakai bloquea JavaScript (`mermaid.min.js`), convertirlos previamente a PNG evita que aparezcan como texto plano y los muestra como figuras reales.
3. **Convierte y sanea con `quarto_to_sakai.py`:** extrae el cuerpo del capítulo, convierte etiquetas HTML5 (`<section>`, `<figure>`, `<details>`), incrusta CSS inline permitido, genera tarjetas de vídeo sin `<iframe>` (`--video-mode card`), hace visible la bibliografía `#refs` con tooltips nativos y comprime imágenes bajo `900 KB` (`--image-mode inline`).
4. **Audita automáticamente (`audit`):** verifica que todos los archivos `.sakai.html` superen `all_ok == true`, pesen `< 1 MB` y no contengan etiquetas ni CSS rechazados por Sakai.

---

## 2. Ejemplos de Uso

### Caso A — Exportar un solo libro (recomendado para empezar, p. ej. `agentes-grado`)
```bash
cd /home/agente/ia-salud-medicina-2026
./scripts/exportar_sakai_udl.sh --book agentes-grado
```
Salida en `/home/agente/mayordomo/entregables/sakai_udl/agentes-grado/`:
- `01_index.sakai.html`, `02_01-bucle-agentico-percepcion-verificacion.sakai.html`, ...
- `LEEME_SAKAI.md` con el orden exacto de portada y subpáginas para pegar en **Lliçons**.

### Caso B — Exportar los 5 libros completos
```bash
cd /home/agente/ia-salud-medicina-2026
./scripts/exportar_sakai_udl.sh
```

### Caso C — Actualizar únicamente un capítulo recién editado
```bash
./scripts/exportar_sakai_udl.sh \
  --book agentes-grado \
  --only 04-evaluacion-trayectorias-supervision-hitl.html
```

### Caso D — Usar MathJax nativo de Sakai (fórmulas complejas) o imágenes en *Recursos*
- **Si activas MathJax en Sakai** (*Informació del lloc → Gestiona eines → Enable MathJax*):
  ```bash
  ./scripts/exportar_sakai_udl.sh --book radiomica --math-mode mathjax
  ```
- **Si prefieres alojar las imágenes en *Recursos* (máxima nitidez y HTML ~50 KB):**
  ```bash
  ./scripts/exportar_sakai_udl.sh \
    --book imagen-grado \
    --image-mode resources \
    --images-base-url /access/content/group/TU_ID_ASIGNATURA
  ```
  Después sube la carpeta `recursos_images/` generada dentro de **Recursos** de tu asignatura en Sakai.

---

## 3. Cómo pegar cada capítulo en Sakai UdL (*Lliçons*)

1. Abre la herramienta **Lliçons** de tu asignatura en el Campus Virtual UdL.
2. Para la portada (`01_index.sakai.html`): pulsa **Afegeix contingut → Afegeix text**, abre el botón **Font / Source (`<>`)**, pega todo el contenido del archivo `.sakai.html` y pulsa **Desa**.
3. Para cada capítulo listado en `LEEME_SAKAI.md`: pulsa **Afegeix contingut → Afegeix subpàgina**, indica el título del capítulo y pega su `.sakai.html` en **Afegeix text → Font / Source (`<>`) → Desa**.
4. *(Alternativa sin copiar código)*: si prefieres mantener búsqueda interactiva, menú lateral y descargas automáticas, enlaza `https://aotal.github.io/ia-salud-medicina-2026/` directamente mediante **Contingut web** o **Afegeix un enllaç web**.
