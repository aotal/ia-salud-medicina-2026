# Curso de Iniciación en Inteligencia Artificial en Salud (2026) — 1.º de Grado en Medicina (UdL)

Portal unificado y fuentes `.qmd` de los cinco libros del curso y sus 27 cuadernos de prácticas reproducibles (`SEED = 42`, cero datos reales de pacientes):

1. **Datos (`datos-grado`):** *Auscultar el Dato Clínico: Arquitectura, Gobernanza e Ingeniería del Dato en Salud* (6 capítulos + 6 prácticas)
2. **Imagen (`imagen-grado`):** *Aprender a Mirar con Inteligencia Artificial: Imagenología Médica y Visión por Computador* (6 capítulos + 6 prácticas)
3. **Radiómica (`radiomica`):** *Descifrar la Textura Invisible: Radiómica, Armonización y Biomarcadores Cuantitativos* (5 capítulos + 5 prácticas)
4. **LLM (`llm`):** *La Palabra Calculada: Grandes Modelos de Lenguaje en la Práctica Clínica* (5 capítulos + 5 prácticas)
5. **Agentes (`agentes-grado`):** *Agentes Clínicos: De las Herramientas al Razonamiento Supervisado* (5 capítulos + 5 prácticas)

## Portal en línea

- **Web unificada (GitHub Pages):** <https://aotal.github.io/ia-salud-medicina-2026/>

## Publicación y actualización automática

- Cualquier cambio en archivos `.qmd`, `.bib`, `_quarto.yml` o `practicas/` enviado a la rama `main` dispara automáticamente el flujo [`.github/workflows/publish.yml`](.github/workflows/publish.yml), que recompila los cinco libros (HTML + PDF), las 27 prácticas HTML con paquetes `.zip` y publica `_site/` en la rama `gh-pages`.
- Desde la estación local `agente`, puede lanzarse la sincronización y publicación directa mediante:

```bash
./scripts/publicar_portal.sh "Mensaje del commit"
```
