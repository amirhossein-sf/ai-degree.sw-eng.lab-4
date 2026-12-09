# AGENTS.md — Lab 3 Repository Guardrails

All AI agents and contributors working in `lab-3` must follow these rules:

1. **Read Project Specs First:** Before editing any deliverable, read the relevant course specs in `docs/web-only/references/` (EN/ES), the repository guardrails in this file, and the HTML-only `Alcance, DoD y Criterios QA` block at the top of your target `.qmd` file.
2. **Strict File Isolation:** Edit **only** the exact output file(s) assigned in your GitHub Issue. Never modify unrelated chapters, `docs/_quarto.yml`, `docs/_quarto-web.yml`, or `.github/` unless explicitly assigned.
3. **Never Push Directly to `main`:** Always work on a dedicated branch created from your GitHub Issue (`wbs/X.Y.Z-short-name`) and open a Pull Request linking `Closes #<issue_number>`. Use Conventional Commits (`docs:`, `fix:`, `chore:`, `feat:`, `refactor:`). Only the Project Director merges into `main`.
4. **Permanent HTML-Only Scope/DoD/QA Panels:** Keep `::: {.content-visible when-format="html"}` scope/DoD/QA blocks intact at the top of each module—they render permanently in HTML working views and are automatically excluded from Typst PDF deliverables.
5. **Deliverable Quality & Zero Meta Leakage:**
   - Write deliverable prose (`docs/book/`) in clear, formal Spanish matching `Plantilla_practicas.docx`.
   - Use stable IDs (`OBJ-01`, `OPE-01`, `RES-01`, `REN-01`) and keep H3 (`docs/book/chapters/03-listas-consensuadas.qmd`) frozen once created (all improvements go into H5 with explicit justifications).
   - Verify every `@sec-`, `@tbl-`, `@fig-`, and `@citation` key resolves cleanly.
   - Never include AI assistant names, raw copy-paste prompt labels (`User prompt:` / `Response:`), or internal scratch notes in `docs/`.
6. **ProjectLibre Reproducibility:** Never overwrite `projectlibre/native/Grupo_L_Planificacion_Practica_3.pod` by re-importing or reconstructing it. Keep `docs/book/chapters/00-planificacion-projectlibre.qmd`, `projectlibre/native/`, and `projectlibre/exports/` synchronized.
