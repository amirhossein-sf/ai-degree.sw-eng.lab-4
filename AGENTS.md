# AGENTS.md — Lab 4 Repository Guardrails

All agents and contributors working in `lab-4` must follow these rules:

1. **Read Context First:** Read `docs/references/rules-and-tasks.qmd`, `docs/references/` (EN/ES course specs), and the HTML-only `Alcance, DoD y Criterios QA` panel of the target `.qmd` file before editing.
2. **Respect Explicit Scope Exclusions:** Per `01_GuiónPractica_Scrum_2026_2027.pdf`, do **not** add a test plan/results section or CI/CD GitHub Actions walkthrough to the deliverable report.
3. **Never Commit Secrets or Local Notes:** `*.local.md` (including Taiga credentials), local scratch/handoff notes, and raw course PDFs (`docs/references/pdfs/`) must never be committed or pushed to any shared remote.
4. **Strict Isolation & Tool Separation:** Use **Taiga** exclusively for Scrum planning/execution (`US #1`–`#7`), **GitHub Issues** exclusively for `docs/` deliverables and global management (never mix Scrum tasks into GitHub Issues), and **branches + Pull Requests** (`feat:`, `fix:`, `docs:`, `refactor:`, `chore:`) for both Python (`src/`, `tests/`) and `docs/`. When accepting/rejecting PRs on GitHub, always post a short, factual comment with an `@`-mention noting any Director tweaks.
5. **Permanent HTML-Only Panels:** Keep `::: {.content-visible when-format="html"}` Scope/DoD/QA blocks intact—they render only in HTML and are excluded from Typst PDF deliverables.
6. **Kit Boundaries:** Never edit external kit/template sources directly from this repository; log observed friction or reusable improvements outside the shared student repo.
7. **Zero Legacy `aion` References:** Never access, cite, or rely on the legacy `aion` repository.
8. **HTML Archive for Scrum Artefacts:** Archive every Scrum artefact (session briefs, session outputs, PO question lists, PO emails, session plans, Daily Scrum calendar) as `.qmd` files under `docs/scrum/` registered in `docs/_quarto-web.yml` (HTML-only view, excluded from Typst PDF deliverables). Standalone PDFs may also exist, but must be placed exclusively in the dedicated gitignored folder `docs/scrum/pdfs/`.
9. **Ratified Meeting Invariants:** Session 1 has three ratified artefacts: `docs/scrum/2026-12-07-01-session-brief.qmd`, `docs/scrum/2026-12-07-02-session-handoff.qmd`, and `docs/scrum/2026-12-07-03-preguntas-po.qmd`. Do not invent PO contact dates, channels, owners, or a next-session plan. Keep canonical invariants in `docs/chapters/01-uso-scrum.qmd`; meeting artefacts must link to them instead of repeating a divergent list of decisions.
