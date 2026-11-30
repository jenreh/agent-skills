# Project and workspace layout

## Single package (every new project starts here)

```
myapp/
  pyproject.toml
  README.md
  configuration/          # environment profiles (YAML, .env.default)
  src/myapp/
    __init__.py
    py.typed
    main.py               # composition root: load config, wire adapters, start app
    configuration.py      # settings models (pydantic-settings)
    core/                 # shared kernel: infrastructure only
      database.py         # engine, session factory
      clock.py            # Clock protocol + system implementation
      domain.py           # DomainModel base class
      logging.py
      testing.py          # shared fakes and fixtures
    invoices/             # slice
    customers/            # slice
  tests/
    core/
    invoices/             # mirrors the slices
    customers/
```

Rules:
- Always `src/` layout and `py.typed`.
- Name slices after business capabilities (`invoices`, `offers`, `sync`), never after technical roles (`models`, `services`, `utils`, `helpers`).
- `core/` holds infrastructure every slice needs. No business logic. If a module in `core/` knows about invoices or customers, it belongs in that slice.
- `main.py` is the only place that knows all concrete implementations. If the project uses a service registry, registration happens there.

## Workspace of packages (only when needed)

Extract a slice or `core/` into its own package only when a second application reuses it or it needs its own release cycle.

```
repo/
  pyproject.toml          # uv workspace root
  app/                    # the runnable application: composition + app-specific slices
  packages/
    myorg-core/           # shared kernel (infrastructure only)
    myorg-ui/             # shared presentation building blocks (optional)
    myorg-<capability>/   # reusable capability, contains one or more slices
  configuration/
  tests/                  # cross-package integration and end-to-end tests
  scripts/  docs/
```

Each package has its own `pyproject.toml`, `src/` layout, `py.typed`, `tests/`, `README.md` and, if it has settings, a `configuration.py` at package root.

Dependency direction between packages:

```
app → capability packages → ui package → core package
```

- Nothing imports `app`.
- `core` imports no other workspace package.
- UI packages contain no business logic and no data access.
- Capability packages do not depend on each other unless the dependency is one-way, deliberate and declared in `pyproject.toml`.
- Other packages import only what a package's `__init__.py` exports.
- Each runnable app has its own `main.py` composition root and its own dependencies. Presentation (routes, Reflex pages, CLI commands) lives in the app or a UI package, never in a capability package's public API.

Practical checks before splitting:
- Frameworks with tight pins (Reflex, some ML libraries) must resolve together with everything else in the single workspace lock. Try it first; an app that cannot share the lock needs its own project.
- Build and deploy each app with `uv sync --package <app>` so it installs only what it declares.
- Decide who owns the database schema and migrations (usually the capability package that owns the entities).
- A new UI consumer gets data through the capability's services, scoped by the authenticated user, never by an ID taken from the URL alone.
