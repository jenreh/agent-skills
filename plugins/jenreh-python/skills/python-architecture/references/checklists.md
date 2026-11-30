# Checklists

## New project

1. Create one package with `src/` layout, `py.typed`, `main.py`, `configuration.py`, `core/` (see `project-layout.md`).
2. Add the `DomainModel` base to `core/domain.py` and a `Clock` protocol to `core/clock.py`.
3. Create the first slice for the first business capability.
4. Set up import-linter (see `import-linter.md`), pre-commit and CI.

## New feature

1. Existing slice or new one? Own vocabulary and data → new slice.
2. Write the rules as pure functions over frozen Pydantic models in `domain.py`, tests first.
3. Define the ports (Protocols) and the use case in `services.py` (load → decide → act).
4. Implement repositories, entities and adapters.
5. Add the presentation (routes, pages, commands, tools). It only calls services.
6. Export the public API in the slice's `__init__.py`.
7. Wire concrete implementations in `main.py` (or register them in the service registry).
8. Add settings to `configuration.py` if needed.
9. Add the slice to the import-linter contracts. Run `lint-imports` and the tests; both must pass.

## Restructuring an existing project

1. List the external contract before moving anything: URLs, methods, status codes, error bodies, response schema names, entry points (`module:app`, `[project.scripts]`), CLI commands, env vars, table and column names.
2. Pin that contract with black-box tests (HTTP via TestClient, CLI via its runner) and make them pass against the old code.
3. Find the business capabilities and map every existing class and function to a slice. Shared infrastructure goes to `core/`.
4. Move business rules out of routes, services and utils into pure domain functions. Turn hidden inputs (`datetime.now()`, `os.environ`) into parameters and settings.
5. Put ORM tables in `entities.py` behind repositories that return domain models. Put external calls in `adapters.py` behind Protocols.
6. Wire everything in `main.py` and `configuration.py`. Keep thin re-export shims at old import paths and entry points (e.g. `shop/routes.py` re-exporting `app`) so deploy commands keep working.
7. Add import-linter contracts. The contract tests, the new domain tests and `lint-imports` must all pass.
8. Report pre-existing bugs and behaviour you kept on purpose, instead of silently changing them.

## Extracting a package

1. Confirm a second consumer exists or a separate release cycle is needed.
2. Move the slice (or `core/`) into `packages/<name>/` with its own `pyproject.toml`, `src/`, `tests/`.
3. Define the public API in the package `__init__.py`; update imports in consumers.
4. Each app keeps its own `main.py` composition root. A shared package may offer factory helpers, but wiring decisions stay in the app.
5. Add the package to the workspace `layers` contract.
6. Check that every app still installs and builds on its own (`uv sync --package <app>`).
