---
name: appkit-commons
description: >
  Required patterns for any project that uses appkit-commons (`appkit-commons`
  in pyproject.toml or `appkit_commons` imports). Load this BEFORE writing,
  changing or reviewing Python there, even if the user does not name the
  library, so the code uses what it provides instead of a hand-rolled version.
  Covers settings and env variables (YAML profiles, not os.getenv), passwords
  and API keys (`secret:`, `appkit-secrets`), services and singletons (service
  registry), database models, queries and Alembic migrations (Entity,
  BaseRepository, encrypted columns), cron and background jobs (scheduler),
  security headers and HTTPS middleware, password hashing, checking
  user-supplied URLs, and tests (pytest plugin). Also use it for feature work,
  bug fixes and refactoring that touch any of these, such as "add a setting",
  "store this in the database" or "run this every night".
metadata:
  author: jens-rehpoehler
  version: "2.4"
  license: MIT
---

# appkit-commons

Shared configuration, secrets, database and scheduling code for AppKit apps (Python
3.14+). Reuse it instead of writing your own version in an app.

## Which reference to read

| Task | Read |
| --- | --- |
| Table, query, repository, encrypted column | [`references/database.md`](references/database.md) |
| Secrets, providers, `appkit-secrets` | [`references/secret-stores.md`](references/secret-stores.md) |
| Scheduled or recurring job | [`references/scheduler.md`](references/scheduler.md) |
| HTTPS behind a proxy, security headers | [`references/middleware.md`](references/middleware.md) |
| Tests, password hashing, fetching a URL a user chose, roles | [`references/testing-and-security.md`](references/testing-and-security.md) |

Extras: `pgqueuer`, `apscheduler`, `azure`, `aws`, `windows`, `cli`. PostgreSQL also
needs a driver (`psycopg[binary]`).

## Anti-patterns

| Anti-pattern | Correct approach |
| --- | --- |
| `rx.asession()` in background tasks / callbacks | `get_asyncdb_session()`; `rx.asession()` breaks outside the request lifecycle |
| `service_registry().get(...)` at module level | Call inside functions; nothing is registered yet at import time |
| Settings class derived from `BaseConfig` passed to `configure()` | Derive it from `ApplicationConfig`, which has `database`, `version`, `logging` |
| `PROFILE=prod` | `PROFILES=prod` (comma separated) |
| SQLAlchemy entities in Reflex state | Convert to a Pydantic `BaseModel` |
| Rewriting CRUD in a repository | Use `BaseRepository`; add only your own queries |
| `session.commit()` inside a session block | The block commits on exit and rolls back on an exception |
| `alembic revision --autogenerate` | Write migrations by hand |
| Credentials in YAML | `secret:<name>` |
| `CronTrigger(hour=2)` for "daily at 2" | `CronTrigger(hour=2, minute=0)`; `minute` defaults to `*` |

## Configuration

Define the settings and a cached `configure()` in `config.py`:

```python
from functools import lru_cache

from appkit_commons.configuration.base import BaseConfig
from appkit_commons.configuration.configuration import (
    ApplicationConfig,
    Configuration,
)
from appkit_commons.registry import service_registry
from pydantic import SecretStr


class MailConfig(BaseConfig):
    host: str = "localhost"
    api_key: SecretStr = SecretStr("")


class AppConfig(ApplicationConfig):
    mail: MailConfig = MailConfig()


@lru_cache(maxsize=1)
def configure() -> Configuration[AppConfig]:
    return service_registry().configure(AppConfig, env_file=".env")
```

Call `configure()` once at startup, before anything reads settings, and pass the
result to `init_logging` (`appkit_commons.configuration.logging`).

`configuration/config.yaml` (`profile`, `app.version`, `app.name` and `app.logging`
are required):

```yaml
profile: local
app:
  version: "1.0.0"
  name: my-app
  logging: logging.yaml
  database:
    host: localhost
    name: mydb
    password: secret:db-password
  mail:
    api_key: secret:mail-api-key
```

- Highest wins: init arguments, environment and `.env`, `config.<profile>.yaml` for
  each name in `PROFILES` (later wins), `config.yaml`. `__` separates levels:
  `APP__MAIL__HOST=smtp.internal`.
- Importing `appkit_commons` loads `.env` with `override=True`, so `.env` beats the
  shell. `PYTHON_DOTENV_DISABLED=1` turns that off.
- A field missing from YAML is also read from the plain variable name (`host` takes
  `$HOST`). Set `model_config = SettingsConfigDict(env_prefix="app_mail_")` on a
  section where that can bite.
- `secret:` without a name uses the key as the name.
- `DatabaseConfig` keys (`app.database`): `type` (`postgresql`|`sqlite`), `host`,
  `port`, `name`, `username`, `password`, `url` (replaces the address and login),
  `ssl_mode`, `encryption_key`, `pool_size`, `max_overflow`, `pool_recycle`, `echo`,
  `listen_host` (direct host for the scheduler's `LISTEN` if `host` is a pooler).

## Service registry

One object per class, shared by the whole process. `configure()` registers the
configuration and every nested section under its own class, so code can ask for
exactly the section it needs.

- `service_registry()` from `appkit_commons.registry` returns it. `get(MailConfig)`
  raises `KeyError` if nothing is registered.
- `register(obj)` stores under `type(obj)`, `register_as(Interface, obj)` under an
  interface. Also `has(cls)` and `unregister(cls)`.
- The class must match exactly: `get(ApplicationConfig)` fails after
  `configure(AppConfig)`.
- Two sections of the same class register only the first. Give each its own class.
- Register app-lifetime objects only, never a database session or request data.

## Database

Read [`references/database.md`](references/database.md) before adding a table or
query. The rules that always apply:

- Tables derive from `Base` and `Entity` (`appkit_commons.database.entities`).
  `Entity` adds `id`, `created` and `updated`.
- Queries live in a `BaseRepository[Model, AsyncSession]` subclass, which already has
  the CRUD methods.
- Open sessions with `get_asyncdb_session()`. The block commits on exit; repository
  methods only flush.

## Alembic migrations

Write them by hand. `down_revision` is the `revision` string inside the previous
migration file, not its filename, and the `# Revises:` docstring line must match it.
