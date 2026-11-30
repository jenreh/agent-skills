---
name: "python-architecture"
description: "Blueprint for where Python code lives and which way dependencies point: feature slices (package by feature) with internal layers, a functional core / imperative shell, import-linter contracts, and when to split into a uv workspace. Use it whenever you create a Python project, package, slice, feature, use case or module, restructure or refactor a codebase organized by technical role (models/, services/, utils/), decide where business logic, I/O or wiring should go, make code testable without patching time or env, set up import-linter, or plan splitting an app into packages, even if the user never says 'architecture'."
metadata:
  jenreh.registry/id: "jenreh:jenreh-python"
  jenreh.registry/kind: "local"
  jenreh.registry/version: "0.7.0"
  jenreh.registry/source-marketplace: "jenreh/agent-skills"
  jenreh.registry/source-commit: "eb24764cea7639b9015655a8da5b0f46f5840c75"
  jenreh.registry/source-license: "MIT"
  jenreh.registry/source-path: "plugins/jenreh-python/skills/python-architecture"
  jenreh.registry/source-digest: "2a9e7c6f0e4bb1eb2e261c5d1ed752cd336f8ab69e048347e62654a6328dee84"
  jenreh.registry/risk-tier: "standard"
  jenreh.registry/data-classification: "internal"
  jenreh.registry/supported-channels: "beta,stable"
---

# Python Architecture Blueprint

This skill decides where code lives and which way dependencies point. It works at workspace, package and module level. Related skills, do not repeat them:

* `python-clean-code`, `python-coding`: class- and function-level rules.
* `appkit-commons`: service registry, repository base, configuration, scheduler APIs.
* `reflex-state-and-architecture`: Reflex State and event handler details.

## Three ideas

1. **Vertical slices (package by feature):** one package per business capability (`invoices`, `customers`), never per technical role (`models`, `services`, `utils`). A change to one feature should touch one folder.
2. **Layers inside each slice:** presentation → services → domain, with repositories and adapters at the edge.
3. **Functional core, imperative shell:** the domain is pure, so rules are tested with plain values; everything with side effects lives in the shell.

## Core rules

**Structure**
- Every project starts as one package: `src/` layout, `py.typed`, `main.py` (composition root), `configuration.py`, `core/` (infrastructure only), one folder per slice.
- Split into a workspace of packages only when a second consumer exists.
- A slice has `__init__.py` (public API), presentation modules, `services.py`, `domain.py`, `repositories.py`, `entities.py`, `adapters.py`. Create a module only when the slice needs it.

**Dependencies**
- Presentation → services → domain. Services reach repositories and adapters only through `Protocol`s they define; concrete classes are wired in `main.py`.
- Presentation never imports repositories, entities or adapters. Backend modules never import the UI framework.
- A slice's `__init__.py` exports only framework-free code: domain types and errors, services and their ports. Never repositories, entities, adapters, routers or router/CLI factories, because anything that imports the slice would drag the ORM, HTTP client or web framework along.
- Other slices are imported only through their `__init__.py`. Cross-slice dependencies are one-way, deliberate and declared in the import-linter independence contract. No cycles.
- `main.py` is the one exception: as composition root it imports concrete classes and routers from their modules.
- `core/` contains no business logic and imports no slice. Adapters to external systems (mail, HTTP APIs) belong in the slice that uses them, not in `core/`.

**Domain (functional core)**
- Models inherit from a frozen Pydantic `DomainModel` (`frozen=True, extra="forbid"`). No `@dataclass` for domain types.
- Only pure functions: no I/O, no config or env lookups, no `datetime.now()`, `uuid4()` or `random` (pass them in), no framework imports.

**Shell**
- Every use case follows load → decide (pure domain call) → act.
- Business `if`s belong in the domain, not in services, routes, UI state or commands.
- Entities and raw API payloads never leave repositories and adapters.
- Settings are read once in `configuration.py` and passed in; no `os.environ` outside it.
- CRUD-only slices may skip `domain.py` until the first real business rule appears.

**Existing code**
- In a codebase that already follows this blueprint, extend it the same way. Fix boundary violations you touch, and report the rest.
- When restructuring, keep every external contract stable: URLs, status codes, response bodies and schema names, entry points (`module:app`, console scripts), CLI names, env vars, table names. Leave thin re-export shims at old import paths. Follow the restructure checklist.

**Done means verified**
- `lint-imports` and the test suite both pass. Run them, and never weaken a contract just to make it pass.

## Reference files

Read only the file the current task needs:

| Task | Read |
|---|---|
| Set up a new project, add `core/`, split into a workspace | `references/project-layout.md` |
| Create or restructure a slice, choose presentation modules, cross-slice calls | `references/slice-layout.md` |
| Write domain models, pure rules or services | `references/domain-and-shell.md` |
| Write tests or fakes | `references/testing.md` |
| Configure or extend import-linter contracts | `references/import-linter.md` |
| Step-by-step: new project, new feature, restructure existing code, extract a package | `references/checklists.md` |

## Reject on sight

- Top-level technical folders holding code of all features (`models/`, `services/`, `utils/`, or `domain/`, `application/`, `adapters/` at package root).
- Business rules in routes, UI state, event handlers or CLI commands.
- Framework imports in services or domain; ORM entities returned from services.
- Hidden inputs (time, env, DB) inside the domain; mutable domain models.
- Importing another slice's internals; a slice `__init__.py` that re-exports repositories or routers; business logic or adapters in `core/`.
- Packages, layers or abstractions created "for later" (YAGNI).
