# AGENTS.md — Lab 4 Repository Guardrails

All agents and contributors working in `lab-4` must follow these rules (alongside universal L0 rules in `${HOME}/pro/projects/kits/agent-kit/rules/AGENTS.md`):

1. **Read Context First:** Read `_handoff/SESSION.md` (local), `docs/references/rules-and-tasks.qmd`, `docs/references/` (EN/ES course specs), and the HTML-only `Alcance, DoD y Criterios QA` panel of the target `.qmd` file before editing.
2. **Respect Explicit Scope Exclusions:** Per `01_GuiónPractica_Scrum_2026_2027.pdf`, do **not** add a test plan/results section or CI/CD GitHub Actions walkthrough to the deliverable report.
3. **Never Commit Secrets or Internal Handoffs:** `_handoff/`, `*.local.md` (including Taiga credentials), and raw course PDFs (`docs/references/pdfs/`) are gitignored and must never be pushed to any shared remote.
4. **Strict Isolation & Git Hygiene:** Work on dedicated branches, use Conventional Commits (`feat:`, `fix:`, `docs:`, `refactor:`, `chore:`), and open PRs. When accepting/rejecting PRs on GitHub, always post a short, factual comment with an `@`-mention noting any Director tweaks.
5. **Permanent HTML-Only Panels:** Keep `::: {.content-visible when-format="html"}` Scope/DoD/QA blocks intact—they render only in HTML and are excluded from Typst PDF deliverables.
6. **Kit Boundaries & Incremental Learning:** Never edit `${HOME}/pro/projects/kits/` directly. Log observed friction or reusable improvements in `_handoff/KIT-FEEDBACK.md` (`Status: Proposed`) and keep `_handoff/SESSION.md` current (`≤1 page`).
7. **Zero Legacy `aion` References:** Never access, cite, or rely on the legacy `aion` repository.
