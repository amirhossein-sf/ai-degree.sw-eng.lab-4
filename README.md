# [Título de la Práctica] — Práctica [N] (Grupo L)

> **Universidad de Santiago de Compostela · Grado en Inteligencia Artificial (`2026–2027`)**  
> **Materia:** Ingeniería del Software · **Grupo:** Grupo L

`[Resumen breve de 2–3 líneas sobre el objetivo de la práctica y el caso de estudio.]`

---

## Quick Links

| Resource | Path / Link | Purpose |
| :--- | :--- | :--- |
| **GitHub Project Board** | `[https://github.com/users/<owner>/projects/<N>]` | Task board, WBS issue status, and deadlines |
| **Project Guide Hub** | [`meta/index.md`](meta/index.md) | Standalone multi-language Quarto guide (`meta/_site/`, EN default + ES switcher) |
| **Project Brief** | [`meta/00-project-brief.md`](meta/00-project-brief.md) | Context, scope, constraints, and deliverables checklist |
| **Theoretical References** | [`meta/01-theoretical-references.md`](meta/01-theoretical-references.md) | Core theory, formulas, pitfalls, and AI context rules |
| **Course References (Campus Virtual)** | [`meta/references/course/en/`](meta/references/course/en/) · [`meta/references/course/es/`](meta/references/course/es/) | Official subject guides & annexes from Campus Virtual in Markdown + original diagrams (`meta/references/images/`) |
| **Extra References** | [`meta/references/extra/en/`](meta/references/extra/en/) | Supplementary external papers, standards, or notes (outside Campus Virtual) |
| **Toolbox & Cheatsheets** | [`meta/toolbox/index.md`](meta/toolbox/index.md) | Standalone guides for [Markdown](meta/toolbox/markdown.md), [Quarto](meta/toolbox/quarto.md), [Git](meta/toolbox/git.md), and [Diagrams](meta/toolbox/diagrams.md) |
| **WBS Map (PlantUML)** | [`meta/wbs/wbs.puml`](meta/wbs/wbs.puml) | WBS hierarchy mapped to target deliverable files |

---

## Team Roles

| Role | Assigned Member | Core Responsibilities |
| :--- | :--- | :--- |
| **Director** *(Director del Proyecto)* | `[Nombre del integrante]` | Planning, GitHub Issues/WBS governance, coordination, and final sign-off |
| **Quality Manager** *(Responsable de Calidad)* | `[Nombre del integrante]` | Rubric verification, theoretical/numerical audits, and PR quality review |
| **Document Writer** *(Redactor Documental)* | `[Nombre del integrante]` | Technical drafting, narrative coherence, and terminology consistency |
| **Document Manager** *(Gestor Documental)* | `[Nombre del integrante]` | Repository hygiene, Quarto/Typst layout, assets, and final ZIP packaging |

---

## Mandatory Git & Quality Rules

1. **No work without an assigned GitHub Issue:** Every task must correspond to an open WBS Issue (`.github/ISSUE_TEMPLATE/wbs-task.yml`) assigned to you before writing any content or code.
2. **Edit only your assigned file(s):** Restrict changes strictly to the exact `.qmd`, diagram, or code file(s) listed in your Issue to avoid merge conflicts.
3. **Never push directly to `main`:** Always create a dedicated feature branch (e.g., `wbs/1.2.1-short-name`) and open a Pull Request linking `Closes #<issue_number>`.
4. **Pass the Definition of Done (DoD):** Every Pull Request must satisfy all items in `.github/pull_request_template.md` (scope met, valid cross-references, clean Quarto render, and compliance with `meta/01-theoretical-references.md`) before merge.

---

## Repository Layout

```text
.
├── README.md                  # Teammate onboarding, rules, and quick commands
├── .github/                   # GitHub Issue Form (WBS tasks) & PR template
├── meta/                      # Standalone Quarto Project Guide (excluded from deliverable PDF)
│   ├── _quarto.yml            # Builds multi-language HTML guide + Typst PDFs into meta/_site/ (gitignored)
│   ├── references.bib         # BibTeX catalog for Campus Virtual course files & extra references
│   ├── index.md               # English Home (default view)
│   ├── es.md                  # Spanish Home (Course References ES only)
│   ├── 00-project-brief.md    # Internal brief, scope & deliverables checklist
│   ├── 01-theoretical-references.md
│   ├── toolbox/               # Dedicated standalone cheatsheets & useful info
│   │   ├── index.md
│   │   ├── markdown.md
│   │   ├── quarto.md
│   │   ├── git.md
│   │   └── diagrams.md
│   ├── wbs/wbs.puml           # WBS hierarchy mapped to deliverable files
│   └── references/
│       ├── course/{en,es}/    # Official subject materials from Campus Virtual (.md)
│       ├── extra/{en,es}/     # Supplementary external references (.md)
│       └── images/            # Original untranslated diagrams extracted from source PDFs
├── docs/                      # Deliverable Quarto/Typst book project
├── references/                # Optional local-only archive for raw professor PDFs/DOCX (gitignored)
├── _book/                     # Compiled deliverable Quarto output directory
└── pack_deliverables.sh       # Flat ZIP packager for final submission
```

---

## Quick Commands

### Render the Project Guide (`meta/` — ES & EN)

```bash
# Compile HTML guide + ES & EN Typst PDFs into meta/_site/ (gitignored)
quarto render meta

# Compile PDFs only (ES & EN) or HTML only
quarto render meta --to typst
quarto render meta --to html
```

### Render the Deliverable Document (`docs/`)

```bash
# Compile PDF only (Typst)
quarto render docs --to typst

# Compile both PDF and HTML
quarto render docs
```

### Package Final Deliverables into a Flat ZIP

```bash
./pack_deliverables.sh
```
