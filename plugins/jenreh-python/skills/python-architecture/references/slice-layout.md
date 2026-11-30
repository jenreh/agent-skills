# Slice layout and dependency rules

## Modules of a slice

```
invoices/
  __init__.py             # public API of the slice
  presentation/           # or a single module, see below
  services.py             # imperative shell: use cases + ports (Protocols)
  domain.py               # functional core: models + pure rules
  repositories.py         # persistence adapters
  entities.py             # ORM tables, used only by repositories
  adapters.py             # other external systems: email, HTTP APIs, LLMs, files
  templates/              # slice-local assets
```

Presentation modules by framework:

| Framework | Modules |
|---|---|
| Web API (FastAPI) | `routes.py`, `schemas.py` (request/response models) |
| Reflex | `pages.py`, `components/`, `states/` |
| CLI (Typer) | `cli.py` |
| MCP server | `tools.py` |

A slice may have several presentations (e.g. CLI and MCP) on top of the same services.

Scale with size:
- Start with one module per layer. Turn a module into a subpackage when it passes ~300 lines or mixes topics (`domain/pricing.py`, `domain/dunning.py`).
- Do not create empty layer modules up front. Add a layer when the slice needs it.

## Dependency rules inside a slice

```
presentation → services → domain
                  ↓
      repositories / adapters → domain
                  ↓
              entities
```

- Presentation calls services and maps results to its output format. It never imports `repositories`, `entities` or `adapters`, and contains no business rules.
- Services depend on repositories and adapters only through `Protocol`s they define themselves (ports). Concrete classes are wired in the composition root.
- Repositories and adapters implement those Protocols and translate between external formats and domain models. ORM entities and raw API payloads never leave them.
- Services, repositories, adapters and domain never import the presentation framework. The backend of a slice must work without any UI.
- Domain imports only other pure domain modules and pure types.

## Public API (`__init__.py`)

The `__init__.py` is what other slices, other packages and the presentation of other apps may use. Keep it framework-free so importing it never pulls in the ORM, HTTP clients or the web framework:

```python
# invoices/__init__.py
from myapp.invoices.domain import Invoice, InvoiceId, Status
from myapp.invoices.services import InvoiceNotFound, InvoiceRepository, InvoiceService

__all__ = ["Invoice", "InvoiceId", "InvoiceNotFound", "InvoiceRepository", "InvoiceService", "Status"]
```

- Export: domain models, IDs, enums and pure functions other slices need; services, their ports and their errors.
- Do not export repositories, entities, adapters, routers, pages or CLI apps. `main.py` imports those directly from their modules (`from myapp.invoices.repositories import SqlInvoiceRepository`, `from myapp.invoices.routes import router`). The composition root is the only module allowed to reach inside a slice.
- Services may be exported because they depend only on the domain and on Protocols, never on concrete classes.

## Between slices

- Import another slice only through its `__init__.py`.
- Prefer calling the other slice's service over sharing models. If two slices need the same model, it belongs to one of them, or the slices are cut wrong.
- A slice's domain may use another slice's domain types (an ID, a value object) through that slice's public API. Keep the direction one-way and declare it in the independence contract (`ignore_imports`, see `import-linter.md`).
- When a use case needs data from another slice, define a port in your own `services.py` (e.g. `CustomerDirectory` with `email_of(id)`) and adapt the other slice's service to it in `main.py`. Your tests then fake the port, not the other slice.
- No cycles between slices or packages.
