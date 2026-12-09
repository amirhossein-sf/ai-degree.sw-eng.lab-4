# Estructura de fuentes y compilación

## Mapa de carpetas

| Ruta | Contenido | Uso |
| :--- | :--- | :--- |
| `index.qmd` | Página de inicio y portada requerida por Quarto Book | Entrada del libro Typst/PDF |
| `book/` | Preliminares, capítulos y anexos redactados | Contenido del libro Typst/PDF |
| `shared/` | Recursos gráficos, estilos, bibliografía y plantillas Typst compartidos | Recursos compartidos entre perfiles |
| `web-only/` | Referencias de trabajo HTML y materiales oficiales de la asignatura | Excluidos del libro PDF |
| `projectlibre/` | Especificación textual e historial del cronograma | Fuente de referencia para `#3` |
| `_quarto.yml` | Configuración del libro y formato Typst | Entregable PDF |
| `_quarto-web.yml` | Configuración de la vista web de trabajo | HTML de consulta |

Los parciales incluidos por los capítulos se mantienen en
`book/chapters/_includes/{h1,h2,h4,h5}/`; los archivos de capítulo de primer
nivel actúan como envoltorios y conservan sus paneles de alcance, DoD y QA
exclusivos de HTML.

La especificación canónica de ProjectLibre está en
`book/chapters/00-planificacion-projectlibre.qmd`. Los archivos binarios y
derivados permanecen bajo `../projectlibre/`:
`native/` conserva los archivos `.pod` y `.xml`, y `exports/` contiene
exportaciones derivadas.

## Comandos

Desde la raíz del repositorio:

```bash
quarto render docs --to typst
quarto preview docs --profile web --to html
quarto render docs --profile web --to html
```

Los productos de compilación se escriben fuera de las fuentes, en `_book/` y
`_site/`, respectivamente. El paquete final se prepara desde la raíz con
`./pack_deliverables.sh`.
