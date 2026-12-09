# Análisis de Requisitos — TFEA · Práctica 3 (Grupo L)

> **Universidad de Santiago de Compostela · Grado en Inteligencia Artificial (`2026–2027`)**  
> **Materia:** Ingeniería del Software · **Grupo:** Grupo L · **Entrega:** `2026-12-07 23:59`

Requirements analysis practice applying **TFEA (FAST)** to the **MLSoft – Red Eléctrica de España (REE)** demand & renewable forecasting system, including milestones **H1–H5** (`docs/`) and practice scheduling in **ProjectLibre** (`projectlibre/`).

---

## Golden Rule (Read First)

> **Never push directly to `main`.** Click **Create a branch** inside your GitHub Issue, make your edits on that branch, and open a **Pull Request**. **Only the Director clicks Merge.**

*(Server-side guard: any direct push to `main` by a non-director is automatically saved to a `rescue/` branch and reverted from `main` by `.github/workflows/main-guard.yml`. Optional local guard after cloning: run `git config core.hooksPath .githooks`.)*

---

## Step-by-Step Team Workflow (GitHub)

Follow these 6 steps for every assigned task:

1. **Open your assigned Issue** in the **Issues** tab. Read:
   - The **Exact Output File(s)** (do **not** edit any other file),
   - Any **Required Corrections**, and
   - The **Definition of Done (DoD)** checklist.
2. **Create a branch from the Issue:**
   - In the right sidebar of the Issue under **Development**, click **Create a branch**.
   - Keep the suggested name (or use `wbs/X.Y.Z-short-name`) and run the 2 commands GitHub gives you:
     ```bash
     git fetch origin
     git checkout <your-branch-name>
     ```
3. **Do the work in your assigned file(s):**
   - Check the HTML-only **Alcance, DoD y Criterios QA** box at the top of your `.qmd` file while writing.
   - Keep formatting clean and follow [`docs/web-only/references/rules-and-tasks.qmd`](docs/web-only/references/rules-and-tasks.qmd).
4. **Commit and push your branch:**
   ```bash
   git add <your-assigned-file>
   git commit -m "docs: short summary of change"
   git push -u origin <your-branch-name>
   ```
5. **Open a Pull Request (PR):**
   - On GitHub, click the green **Compare & pull request** button.
   - Include `Closes #<issue_number>` in the PR description and check off your DoD items.
   - Click **Create pull request** and request review from the Director.
6. **Wait for approval & merge:**
   - **Do not click Merge yourself.** Once the Director approves and merges your PR into `main`, your Issue closes automatically.
   - Before starting your next task, sync `main` locally:
     ```bash
     git checkout main
     git pull origin main
     ```

---

## Quick Links

| Resource | Path | Purpose |
| :--- | :--- | :--- |
| **Methodology & WBS (Part I)** | [`docs/book/preliminares/03-planificacion-practica.qmd`](docs/book/preliminares/03-planificacion-practica.qmd) | Real team methodology, WBS diagram ([`wbs.puml`](docs/shared/assets/diagrams/wbs.puml)) & module ownership |
| **Rules, Milestones & QA** | [`docs/web-only/references/rules-and-tasks.qmd`](docs/web-only/references/rules-and-tasks.qmd) | `M0`–`M4` milestones, ID rules (`OBJ`/`OPE`/`RES`/`REN`) & Lab 3 traps *(HTML-only)* |
| **Course References (EN/ES)** | [`docs/web-only/references/`](docs/web-only/references/) · [`es/`](docs/web-only/references/es/) | Official Campus Virtual practice guide, REE annex & TFEA theory *(HTML-only)* |
| **Toolbox (External Links)** | [`docs/web-only/references/toolbox.qmd`](docs/web-only/references/toolbox.qmd) | Official Quarto, Typst, GitHub, PlantUML & ProjectLibre docs *(HTML-only)* |
| **ProjectLibre Schedule** | [`docs/book/chapters/00-planificacion-projectlibre.qmd`](docs/book/chapters/00-planificacion-projectlibre.qmd) | Canonical schedule specification for the practice `.pod` file |

---

## Repository Layout

```text
.
├── README.md                  # Team workflow guide & quick links
├── AGENTS.md                  # Repository guardrails
├── docs/
│   ├── index.qmd              # Required Quarto book home page and cover
│   ├── book/                  # Authored PDF deliverable: preliminaries, chapters, appendices
│   ├── shared/                # Shared assets, bibliography, and Typst templates
│   ├── web-only/              # HTML-only references and source course materials
│   ├── _quarto.yml            # Typst/PDF book profile
│   ├── _quarto-web.yml        # HTML working profile
│   └── README-layout.md       # Source/build map
├── projectlibre/
│   ├── native/                # ProjectLibre .pod and audit .xml
│   └── exports/               # Generated schedule exports
└── pack_deliverables.sh       # Flat ZIP packager for Campus Virtual submission
```

---

## Quick Commands

```bash
# Live HTML preview including HTML-only References, Rules & Toolbox (--profile web)
quarto preview docs --profile web --to html

# Render working HTML book with References & Toolbox
quarto render docs --profile web --to html

# Render deliverable report PDF (_book/Grupo_L_Memoria_Practica_3_V1.0.pdf — zero HTML-only sections)
quarto render docs --to typst

# Package final flat ZIP (Grupo_L_Practica_3.zip)
./pack_deliverables.sh
```
