---
name: perfumes-eye-milestone-gatekeeper
description: Enforces execution & verification protocol for every milestone with real command validation
---

# Perfumes EYE Milestone Gatekeeper Skill

## When to Use
- Starting any new milestone (M6–M10)
- Verifying completion of a milestone
- Creating acceptance criteria and final reports
- Running pre-merge verification gates

## When NOT to Use
- Day-to-day feature implementation (use domain-specific skills)
- Architectural decisions (use `perfumes-eye-architect`)

## Non-Negotiable Rules

### 1. Inspect First, Execute in Increments
- **Never** assume current state — always read files, run `git status`, check existing tests
- **Never** make large changes in one step — small, verifiable increments
- **Never** fabricate outputs — run real commands, capture real results

### 2. Verification Gates (Every Milestone)
Each milestone must pass **all** of these before marking complete:

| Gate | Command | Must Show |
|------|---------|-----------|
| **Backend Lint** | `cd backend && .venv\Scripts\Activate.ps1 && ruff check .` | `All checks passed!` |
| **Backend Format** | `cd backend && .venv\Scripts\Activate.ps1 && ruff format --check .` | `56 files already formatted` (or similar) |
| **Backend Tests** | `cd backend && .venv\Scripts\Activate.ps1 && pytest -v` | All tests `PASSED`, 0 failures |
| **Migration** | `cd backend && .venv\Scripts\Activate.ps1 && alembic upgrade head` | `Running upgrade ... -> head` |
| **Migration Current** | `cd backend && .venv\Scripts\Activate.ps1 && alembic current` | Shows `(head)` at latest revision |
| **Frontend Typecheck** | `cd frontend && npm run typecheck` | No errors, exits 0 |
| **Frontend Build** | `cd frontend && npm run build` | `✓ built in XXXXms` |
| **Frontend Tests** | `cd frontend && npm run test -- --run` | All tests pass, 0 failures |
| **Docker Config** | `docker compose config` | Valid YAML, no errors |

### 3. Documentation Artifacts (Required per Milestone)
Create these **only with verified evidence** from above gates:

1. `docs/M<X>_ACCEPTANCE.md` — Checklist with ✅/❌ and **real command output** as evidence
2. `docs/M<X>_FINAL_REPORT.md` — Executive summary with tool versions, blockers, readiness

### 4. Evidence Standards
- **No placeholder outputs** — copy/paste actual terminal output
- **Include timestamps** — when commands were run
- **Show failures too** — if a gate fails, document it and fix before proceeding
- **Version pin** — record exact tool versions (Python, Node, FastAPI, React, etc.)

### 5. Git Discipline
- Conventional commits: `feat(scope): description`, `fix(scope): description`, etc.
- Branch per feature: `feat/<milestone>-<description>`
- PR checklist: tests pass, CI green, types clean, docs updated

## Step-by-Step Milestone Protocol

### Phase 1: Discovery (Before Writing Code)
```bash
# 1. Check current state
git status
git log --oneline -5

# 2. Review existing patterns
ls backend/app/models/
ls backend/app/services/
ls frontend/src/components/ui/

# 3. Read relevant SKILL.md files
cat skills/perfumes-eye-architect/SKILL.md
cat skills/perfumes-eye-backend-fastapi/SKILL.md  # if backend work
cat skills/perfumes-eye-frontend-luxury/SKILL.md  # if frontend work
```

### Phase 2: Implementation (Small Increments)
1. Write failing test first (TDD)
2. Implement minimal code to pass test
3. Run verification gates **after each logical unit**
4. Commit with conventional message

### Phase 3: Verification (Before Marking Complete)
```bash
# Run ALL gates in sequence — stop on first failure
cd backend && .venv\Scripts\Activate.ps1 && ruff check .
cd backend && .venv\Scripts\Activate.ps1 && ruff format --check .
cd backend && .venv\Scripts\Activate.ps1 && pytest -v
cd backend && .venv\Scripts\Activate.ps1 && alembic upgrade head
cd backend && .venv\Scripts\Activate.ps1 && alembic current

cd frontend && npm run typecheck
cd frontend && npm run build
cd frontend && npm run test -- --run

docker compose config
```

### Phase 4: Documentation (With Real Evidence)
```markdown
# docs/M6_ACCEPTANCE.md

## M6-01: Payment Integration
- [x] Mercado Pago webhook endpoint created
- [x] Idempotency key validation implemented

**Evidence**:
```
$ cd backend && pytest tests/test_payments.py -v
tests/test_payments.py::TestPayments::test_mercadopago_webhook PASSED
tests/test_payments.py::TestPayments::test_idempotency_key PASSED
```
```

### Phase 5: Final Report
```markdown
# docs/M6_FINAL_REPORT.md

## Executive Summary
**Milestone**: M6 - Payments & Orders
**Status**: VERIFIED (all gates PASS)
**Date**: 2026-XX-XX
**Tool Versions**: Python 3.12.4, FastAPI 0.110, Node 20.11, React 18.3

## Gates Passed
| Gate | Command | Result |
|------|---------|--------|
| Backend Lint | ruff check . | PASS |
| Backend Tests | pytest -v | 52 passed |
| ... | ... | ... |

## Blockers: None
## Ready for M7: Yes
```

## Verification Checklist (Run Before Every PR/Milestone Close)

```bash
# ===== BACKEND =====
cd backend
.venv\Scripts\Activate.ps1

# 1. Lint
ruff check .
# → Must output: "All checks passed!"

# 2. Format
ruff format --check .
# → Must output: "NN files already formatted"

# 3. Tests (full suite)
pytest -v
# → Must show: "=== NN passed, 0 failed ==="

# 4. Migrations
alembic upgrade head
alembic current
# → Must show latest revision with "(head)"

# ===== FRONTEND =====
cd frontend

# 5. Typecheck
npm run typecheck
# → Must exit 0, no errors

# 6. Build
npm run build
# → Must output: "✓ built in XXXXms"

# 7. Tests
npm run test -- --run
# → Must show all tests passing

# ===== INFRA =====
docker compose config
# → Must output valid config, no errors
```

**If ANY gate fails — STOP. Fix before proceeding.**