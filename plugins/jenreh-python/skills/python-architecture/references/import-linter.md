# Enforcing the rules with import-linter

Add `import-linter` as a dev dependency and run `lint-imports` in pre-commit and CI. Add every new slice to the contracts when you create it, and run `lint-imports` before calling a change done.

If a contract fails, fix the import, not the contract. Do not reach for `allow_indirect_imports = true` to silence a forbidden contract: an indirect hit usually means a slice `__init__.py` re-exports a repository or router (see `slice-layout.md`).

## Single package (example with FastAPI presentation)

```toml
[tool.importlinter]
root_package = "myapp"
include_external_packages = true

[[tool.importlinter.contracts]]
name = "Layers inside each slice"
type = "layers"
containers = ["myapp.invoices", "myapp.customers"]
layers = ["(routes)", "services", "(repositories) | (adapters)", "(entities)", "domain"]

[[tool.importlinter.contracts]]
name = "Presentation never touches persistence"
type = "forbidden"
source_modules = ["myapp.*.routes"]
forbidden_modules = ["myapp.*.repositories", "myapp.*.entities", "myapp.*.adapters"]

[[tool.importlinter.contracts]]
# The layers contract alone allows services -> repositories (services sit above them).
name = "Services reach persistence only through ports"
type = "forbidden"
# Wildcards cover every slice and tolerate slices that lack a module.
source_modules = ["myapp.*.services"]
forbidden_modules = ["myapp.*.repositories", "myapp.*.entities", "myapp.*.adapters",
                     "sqlalchemy", "sqlmodel", "httpx"]

[[tool.importlinter.contracts]]
name = "Backend is framework-free"
type = "forbidden"
source_modules = ["myapp.*.services", "myapp.*.domain"]
forbidden_modules = ["fastapi", "reflex", "typer"]

[[tool.importlinter.contracts]]
name = "Domain is pure"
type = "forbidden"
source_modules = ["myapp.*.domain"]
forbidden_modules = ["sqlalchemy", "sqlmodel", "httpx", "requests",
                     "pydantic_settings", "myapp.core.database"]

[[tool.importlinter.contracts]]
name = "Slices are independent"
type = "independence"
modules = ["myapp.invoices", "myapp.customers"]
# List every allowed one-way cross-slice dependency explicitly, always to the public API:
ignore_imports = ["myapp.invoices.** -> myapp.customers"]

[[tool.importlinter.contracts]]
name = "Core has no feature knowledge"
type = "forbidden"
source_modules = ["myapp.core"]
forbidden_modules = ["myapp.invoices", "myapp.customers"]
```

Notes:
- A `layers` contract with `containers` fails with "Missing layer" when a container lacks a layer. Wrap each layer that not every slice has in parentheses to make it optional: `"(routes)"`, `"(repositories) | (adapters)"`. Parentheses around a whole sibling group (`"(a | b)"`) are not valid.
- Adapt the presentation layer name to the framework (`routes`, `pages`, `cli`, `tools`). For several presentations, list them as optional siblings: `"(routes) | (cli)"`.
- In `forbidden` contracts, a plain module name that does not exist is an error ("Module ... does not exist"). Use wildcards (`myapp.*.adapters`) so slices without that module are fine and new slices are covered automatically.
- An `ignore_imports` entry that matches no import is an error. `"myapp.invoices.** -> myapp.customers"` matches `from myapp.customers import CustomerId`, but not `from myapp.customers.domain import ...`, which bypasses the public API anyway.
- `main.py` and `configuration.py` sit outside the slices, so they are not constrained by the per-slice contracts. That is intended: the composition root may import everything.

## Workspace

Add one contract over all root packages:

```toml
[tool.importlinter]
root_packages = ["app", "myorg_billing", "myorg_crm", "myorg_ui", "myorg_core"]
include_external_packages = true

[[tool.importlinter.contracts]]
name = "Workspace layers"
type = "layers"
layers = [
  "app",
  "myorg_billing | myorg_crm",
  "myorg_ui",
  "myorg_core",
]
```

`a | b` marks sibling packages that must not import each other. Keep the per-slice contracts inside each package's own `pyproject.toml`.
