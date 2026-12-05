# Desarrollo Ágil con Scrum — Práctica 4 (Grupo L)

> **Universidad de Santiago de Compostela · Grado en Inteligencia Artificial (`2026–2027`)**  
> **Materia:** Ingeniería del Software · **Entrega:** `2026-12-22 23:59`

Aplicación Python con interfaz gráfica para predicción de series temporales (caso **REE / MLSoft**) desarrollada bajo el marco **Scrum** con **Taiga**, **Git** y **GitHub**.

> **Separación de alcances del proyecto:**
> - **Alcance Scrum del producto (Taiga):** Historias de Usuario del cliente (`US #1`–`#7`), investigación inicial, código (`src/`), pruebas (`tests/`) y documentación técnica de usuario (`README.md`, `US #7`).
> - **Alcance documental de la asignatura (GitHub Issues / WBS):** Memoria académica formal en `docs/` (compilada a PDF) y registro documental del proceso, sin duplicar tarjetas de Taiga.

---

## Guía de Instalación y Despliegue *(Entregable Software)*

`[Completar durante el Sprint con los requisitos de Python, instalación de dependencias y comando exacto para ejecutar la aplicación.]`

---

## Manual de Usuario *(Entregable Software)*

`[Completar durante el Sprint con instrucciones paso a paso y capturas de pantalla (docs/assets/screenshots/) de todas las funcionalidades implementadas: carga de CSV, entrenamiento/visualización de modelos, métrica optimizada, guardado, carga y reentrenamiento.]`

---

## Documentación de la Memoria (`docs/` · `projects-kit` + `quarto-kit@v0.1.1`)

```bash
# Vista HTML completa de trabajo (incluye referencias oficiales EN/ES, reglas y toolbox)
quarto preview docs --profile web --to quarto-kit-html

# Compilar memoria oficial en PDF vía Typst (_book/Grupo_L_Memoria_Practica_4_V1.0.pdf)
# Nota: excluye automáticamente paneles HTML-only y docs/references/
quarto render docs --to typst

# Sincronizar o verificar la extensión fijada quarto-kit@v0.1.1
./scripts/sync-quarto-kit.sh --source <ruta-o-owner/repo> --dry-run
```

## Estructura del Repositorio

```text
.
├── README.md                  # Guía de instalación, manual de usuario y comandos
├── AGENTS.md                  # Reglas del repositorio para equipo y agentes
├── .copier-answers.yml        # Respuestas de projects-kit@v0.1.0 (Copier)
├── .github/                   # Plantillas de PR/Issue y watchdog main-guard.yml
├── scripts/sync-quarto-kit.sh # Sincronización fijada de quarto-kit@v0.1.1
├── src/                       # Código fuente de la aplicación Python + GUI
├── tests/                     # Pruebas del software (Python)
└── docs/                      # Memoria Quarto + Typst (WBS, capítulos y referencias HTML-only)
```

## Colaboración en GitHub

1. Sincronizar `main` y crear una rama dedicada desde cada tarea/historia (`git checkout -b feat/...` o `docs/...`).
2. Usar prefijos de *Conventional Commits* (`feat:`, `fix:`, `docs:`, `refactor:`, `chore:`) y abrir **Pull Request** usando `.github/pull_request_template.md`.
3. Configurar reglas reales de protección de rama en **GitHub Settings → Rules** sobre `main` (`.github/workflows/main-guard.yml` es solo una alerta post-push).
