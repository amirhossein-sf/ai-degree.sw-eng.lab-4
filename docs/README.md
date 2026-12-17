# `docs/` - Memorias y documentación compartida

Guía rápida para el Grupo L: dónde vive cada cosa y cómo se compila.

## Estructura (dos memorias separadas)

| Ruta | Qué es | Salida |
| :--- | :--- | :--- |
| `memoria-4/` | Memoria de la Práctica 4 (libro Quarto independiente) | `_book/practica-4/Grupo_L_Memoria_Practica_4_V1.0.pdf` |
| `memoria-5/` | Memoria de la Práctica 5 (libro Quarto independiente) | `_book/practica-5/Grupo_L_Memoria_Practica_5_V1.0.pdf` |
| `shared/` | Capturas, diagramas y bibliografía comunes | - |
| `scrum/` | Archivo Scrum (solo HTML) | `_book/web/` |
| `web-only/` | Referencias y avisos (solo HTML) | `_book/web/` |

Cada memoria es un proyecto Quarto autocontenido con su propio `_quarto.yml`: los capítulos de una nunca se renderizan en la otra.

## Comandos rápidos (desde la raíz del repositorio)

| Objetivo | Comando |
| :--- | :--- |
| PDF de la Práctica 4 | `quarto render docs/memoria-4 --to typst` |
| PDF de la Práctica 5 | `quarto render docs/memoria-5 --to typst` |
| HTML de una memoria | `quarto render docs/memoria-5 --to quarto-kit-html` |
| Archivo web (Scrum + referencias) | `quarto render docs` |
| Previsualizar | `quarto preview docs/memoria-5` |
| Limpiar caché entre renders | `rm -rf docs/memoria-4/.quarto docs/memoria-5/.quarto` |

## Guía rápida de edición

- `index.qmd`: portada, datos generales, firmas y control de versiones de cada memoria.
- `preliminares/`: descripción de la práctica, descripción del grupo y planificación.
- `chapters/`: cuerpo de la memoria (Scrum, plan de pruebas, flujo de CI, trabajo individual).
- `chapters/_individual/`: un archivo por integrante; cada miembro edita SOLO el suyo, en la memoria que corresponda, y lo hace mediante rama + Pull Request.
- `appendices/`: bibliografía y relatorio de documentos.
- Evidencias: capturas en `shared/assets/screenshots/` y diagramas en `shared/assets/diagrams/`.
- Regla de oro: no se inventan evidencias; las cifras (pruebas, cobertura, fechas) salen de ejecuciones reales y se citan con su referencia.
