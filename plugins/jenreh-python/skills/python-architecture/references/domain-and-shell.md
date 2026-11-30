# Functional core and imperative shell

## Domain models: frozen Pydantic

```python
# core/domain.py
from pydantic import BaseModel, ConfigDict

class DomainModel(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
```

```python
# invoices/domain.py
from datetime import date
from enum import StrEnum
from typing import NewType

from myapp.core.domain import DomainModel

InvoiceId = NewType("InvoiceId", str)

class Status(StrEnum):
    OPEN = "open"
    OVERDUE = "overdue"
    PAID = "paid"

class Invoice(DomainModel):
    id: InvoiceId
    due: date
    status: Status

def is_overdue(invoice: Invoice, today: date) -> bool:
    return invoice.status is Status.OPEN and invoice.due < today

def mark_overdue(invoice: Invoice) -> Invoice:
    return invoice.model_copy(update={"status": Status.OVERDUE})
```

- Every domain model inherits from `DomainModel`. Do not use `@dataclass` for domain types.
- `model_copy(update=...)` does not validate. When an update could break an invariant, build a new instance (`Invoice(**{**invoice.model_dump(), "due": new_due})`) or validate in a domain function.
- Express invariants with field types, `Field` constraints and validators on the model.

## Allowed in the domain

- Frozen Pydantic models, enums, `NewType` IDs.
- Pure functions: same input, same output, no side effects. Return new objects instead of mutating.
- Domain exceptions defined in the slice.

## Forbidden in the domain

- I/O: database, HTTP, files, environment variables, configuration lookups, email, `print`.
- Hidden inputs: `datetime.now()`, `date.today()`, `uuid4()`, `random`. Pass time, IDs and randomness in as parameters.
- Framework imports: web/UI frameworks, ORMs, HTTP clients, LLM clients, `pydantic_settings`.
- Module-level mutable state.

Typical core candidates: validation and policy rules, permission checks, throttling decisions, pricing and calculations, state transitions, matching and ranking.

## Shell: load → decide → act

```python
# invoices/services.py
class InvoiceRepository(Protocol):
    async def open_invoices(self) -> list[Invoice]: ...
    async def save_all(self, invoices: Sequence[Invoice]) -> None: ...

class InvoiceService:
    def __init__(self, repository: InvoiceRepository, clock: Clock) -> None:
        self._repository = repository
        self._clock = clock

    async def flag_overdue(self) -> list[InvoiceId]:
        invoices = await self._repository.open_invoices()                      # load
        today = self._clock.today()
        overdue = [mark_overdue(i) for i in invoices if is_overdue(i, today)]  # decide (pure)
        await self._repository.save_all(overdue)                               # act
        return [i.id for i in overdue]
```

For batch jobs (nightly runs, sync, reminders), let one pure function decide for the whole batch and return what to do, so the service has no business branching left:

```python
# dunning/domain.py
def plan_reminders(invoices: Sequence[Invoice], last_sent: Mapping[InvoiceId, date], today: date) -> list[Reminder]: ...
```

The service loads invoices and history, calls `plan_reminders`, then sends and records each reminder. Record each side effect right after it succeeds, so a crash midway does not repeat it on the next run.

Rules:
- Services orchestrate. A business `if` in a service, route, state or command belongs in the domain.
- Keep the shell thin. Branching and calculation belong in the core.
- Transactions, retries, logging, sending messages and error translation live in the shell.
- Configuration is read in the shell (`configuration.py`) and passed to the domain as plain values or models.
- Repositories map between entities and domain models. Entities never leave `repositories.py`.

## CRUD-only slices

A slice that only stores and lists data may skip `domain.py` and let services work with entities directly. Introduce domain models and mapping with the first real business rule, not before.
