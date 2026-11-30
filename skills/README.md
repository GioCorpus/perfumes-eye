# Perfumes EYE — AI Skills Index

This directory contains modular, reusable `SKILL.md` files that define the architectural boundaries, coding conventions, and verification gates for the Perfumes EYE codebase. AI coding agents (Codex CLI, Cline, Cursor, etc.) should reference these before and during any implementation work.

## Skills Overview

| Skill | Purpose | When to Invoke |
|-------|---------|----------------|
| [`perfumes-eye-architect`](./perfumes-eye-architect/SKILL.md) | Cross-cutting architecture: modular monolith boundaries, MXN currency, mixed-inventory rules | **Always first** — before any feature work |
| [`perfumes-eye-backend-fastapi`](./perfumes-eye-backend-fastapi/SKILL.md) | Backend module recipe: models→migrations→schemas→repositories→services→endpoints→tests | Any backend feature (M6–M10) |
| [`perfumes-eye-frontend-luxury`](./perfumes-eye-frontend-luxury/SKILL.md) | Frontend: Modern Luxury Design System, architecture separation, TypeScript/Vitest | Any frontend feature (M6–M10) |
| [`perfumes-eye-milestone-gatekeeper`](./perfumes-eye-milestone-gatekeeper/SKILL.md) | Milestone protocol: inspect→increment→verify→document with real command evidence | **Start of every milestone** (M6–M10) |

## Quick Reference: Command Palettes

### Cline (VS Code Extension)
In Cline chat, reference skills by name or path:

```
> @perfumes-eye-architect Please review this PR for architectural compliance

> @perfumes-eye-backend-fastapi Walk me through adding a new Order module

> @perfumes-eye-frontend-luxury Create a ProductCard component following design system

> @perfumes-eye-milestone-gatekeeper Verify M6 gates before closing
```

Or include the skill file content directly:
```
> Read skills/perfumes-eye-architect/SKILL.md and apply to this task
```

### Codex CLI (Terminal)
Use `--skill` flag or reference in prompt:

```bash
# Explicit skill reference
codex --skill perfumes-eye-architect "Add shipping calculation service"

# Or in prompt
codex "Following skills/perfumes-eye-backend-fastapi/SKILL.md, create the Order module"
```

### Generic AI Agents (Cursor, Copilot, etc.)
Include skill content in system prompt or context:

```markdown
## System Context
You are working on Perfumes EYE. Follow these skills:
- [perfumes-eye-architect](skills/perfumes-eye-architect/SKILL.md)
- [perfumes-eye-backend-fastapi](skills/perfumes-eye-backend-fastapi/SKILL.md)
- [perfumes-eye-frontend-luxury](skills/perfumes-eye-frontend-luxury/SKILL.md)
- [perfumes-eye-milestone-gatekeeper](skills/perfumes-eye-milestone-gatekeeper/SKILL.md)
```

## Milestone Activation Protocol (M6–M10)

### 1. Start of Milestone
```bash
# Read gatekeeper skill first
cat skills/perfumes-eye-milestone-gatekeeper/SKILL.md

# Run discovery phase
git status
git log --oneline -5
```

### 2. During Implementation
- **Backend task?** → Read `perfumes-eye-backend-fastapi/SKILL.md`
- **Frontend task?** → Read `perfumes-eye-frontend-luxury/SKILL.md`
- **Cross-cutting?** → Read `perfumes-eye-architect/SKILL.md`

### 3. Before Marking Complete
Run **all** verification gates (copy-paste from gatekeeper skill):

```bash
# Backend
cd backend && .venv\Scripts\Activate.ps1
ruff check .
ruff format --check .
pytest -v
alembic upgrade head
alembic current

# Frontend
cd frontend
npm run typecheck
npm run build
npm run test -- --run

# Infra
docker compose config
```

### 4. Documentation
Create with **real evidence**:
- `docs/M<X>_ACCEPTANCE.md` — checklist + command outputs
- `docs/M<X>_FINAL_REPORT.md` — executive summary + tool versions

## Linking in DEVELOPMENT.md

The root development guide (`docs/DEVELOPMENT.md`) now references this skills index. Add to your workflow:

> **Before starting any M6+ work**: Read `skills/README.md` and the relevant skill file(s).

## Version Compatibility

| Skill | Compatible With |
|-------|-----------------|
| `perfumes-eye-architect` | M1–M10 (foundational) |
| `perfumes-eye-backend-fastapi` | M3–M10 (backend exists from M1) |
| `perfumes-eye-frontend-luxury` | M2–M10 (design system from M2) |
| `perfumes-eye-milestone-gatekeeper` | M1–M10 (protocol established M1) |

## Updating Skills

When conventions evolve (e.g., new design token, migration pattern):
1. Edit the relevant `SKILL.md`
2. Update this `README.md` if structure changes
3. Commit with `docs(skills): <description>`
4. All agents pick up changes on next read

---

**Remember**: These skills are **living documents** grounded in the actual repository structure. They are not aspirational — they describe *exactly* how this codebase works today.