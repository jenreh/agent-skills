# Testing per layer

| Layer | Style | Doubles |
|---|---|---|
| domain | plain unit tests, parametrize, many cases | none |
| services | use-case tests | in-memory fakes implementing the Protocols, fixed clock |
| repositories, adapters | integration tests against a real test backend or recorded responses | none |
| presentation | a few contract or end-to-end tests | fake services or full stack |
| across packages | root `tests/` | full stack |

Rules:
- Tests mirror the slice structure (`tests/invoices/test_domain.py`, `test_services.py`, ...).
- Slice-agnostic doubles (`FixedClock`, deterministic ID factories) live in `core/testing.py`. Fakes for a slice's ports live with that slice's tests (`tests/invoices/fakes.py` or `conftest.py`), because `core/` must not know any slice.
- A fake implements the same `Protocol` as the real adapter and keeps data in memory.
- Every repository and adapter gets at least one integration test: in-memory or temporary SQLite for repositories, `httpx.MockTransport` or a local stub server for HTTP adapters.
- When restructuring existing code, write black-box tests of the external contract (HTTP calls, CLI output) against the old code first, then keep them green while moving code.
- Use a fixed `Clock` in service tests; never patch `datetime`.
- A domain test that needs a mock reveals a hidden dependency. Fix the code, not the test.

```python
class FakeInvoiceRepository:
    def __init__(self, invoices: list[Invoice]) -> None:
        self.invoices = {i.id: i for i in invoices}

    async def open_invoices(self) -> list[Invoice]:
        return [i for i in self.invoices.values() if i.status is Status.OPEN]

    async def save_all(self, invoices: Sequence[Invoice]) -> None:
        self.invoices |= {i.id: i for i in invoices}
```
