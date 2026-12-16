# Desarrollo Ágil con Scrum — Práctica 4 (Grupo L)

> **Universidad de Santiago de Compostela · Grado en Inteligencia Artificial (`2026–2027`)**  
> **Materia:** Ingeniería del Software · **Entrega:** `2026-12-22 23:59`

Aplicación Python con interfaz gráfica para predicción de series temporales (caso **REE / MLSoft**) desarrollada bajo el marco **Scrum** con **Taiga**, **Git** y **GitHub**.

---

## Guía de Instalación y Despliegue *(Entregable Software)*

`[Completar durante el Sprint con los requisitos de Python, instalación de dependencias y comando exacto para ejecutar la aplicación.]`

---

## Manual de Usuario *(Entregable Software)*

`[Completar durante el Sprint con instrucciones paso a paso y capturas de pantalla (docs/shared/assets/screenshots/) de todas las funcionalidades implementadas: carga de CSV, entrenamiento/visualización de modelos, métrica optimizada, guardado, carga y reentrenamiento.]`

---

## Estructura del Repositorio

```text
.
├── README.md        # Guía de instalación y manual de usuario del software
├── src/             # Código fuente de la aplicación Python + GUI
├── tests/           # Pruebas del software (Python)
└── docs/
    ├── index.qmd    # Portada Quarto
    ├── book/        # Preliminares, capítulos y anexos del PDF
    ├── shared/      # Activos y bibliografía compartidos
    ├── web-only/    # Referencias y avisos excluidos del PDF
    ├── scrum/       # Archivo HTML por sesiones y materiales generales
    └── _extensions/ # Extensiones Quarto del proyecto
```

Dentro de `docs/scrum/`, las actas se agrupan en `sessions/YYYY-MM-DD/`, el
calendario en `sessions/`, las plantillas en `general/` y los PDF locales
ignorados por Git en `pdfs/`.

## Compilación de la Memoria (`docs/`)

```bash
# Vista HTML de trabajo (incluye referencias oficiales y guías internas)
quarto preview docs --profile web --to quarto-kit-html

# Compilar memoria oficial en PDF vía Typst (_book/Grupo_L_Memoria_Practica_4_V1.0.pdf)
quarto render docs --to typst
```

## Flujo de Colaboración

- **Scrum (Taiga):** Toda la planificación y ejecución del desarrollo software (`US #1`–`#7`, Sprints, tareas y *Burndown*) se gestiona en Taiga.
- **Memoria académica (GitHub Issues):** Los *Issues* de GitHub se reservan exclusivamente para los entregables de `docs/` y la gestión global.
- **Pull Requests (código y documentación):** Trabajar en ramas dedicadas (`feat/...`, `fix/...`, `docs/...`), usar prefijos *Conventional Commits* y abrir **Pull Request** hacia `main` utilizando `.github/pull_request_template.md`.
