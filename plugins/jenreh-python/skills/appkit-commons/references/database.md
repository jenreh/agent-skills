# Database

Read this when adding a table, query or repository.

```python
from appkit_commons.database.base_repository import BaseRepository
from appkit_commons.database.entities import (
    ArrayType,
    Base,
    EncryptedString,
    Entity,
)
from appkit_commons.database.session import get_asyncdb_session
from sqlalchemy import String, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column


class Account(Base, Entity):  # Entity adds id, created, updated
    __tablename__ = "accounts"

    email: Mapped[str] = mapped_column(String(200), unique=True)
    token: Mapped[str | None] = mapped_column(EncryptedString)
    tags: Mapped[list | None] = mapped_column(ArrayType)  # ARRAY on PG, else JSON


class AccountRepository(BaseRepository[Account, AsyncSession]):
    @property
    def model_class(self) -> type[Account]:
        return Account

    async def find_by_email(self, session: AsyncSession, email: str) -> Account | None:
        result = await session.execute(select(Account).where(Account.email == email))
        return result.scalars().first()


account_repo = AccountRepository()


async def rename(account_id: int, email: str) -> None:
    async with get_asyncdb_session() as session:
        account = await account_repo.find_by_id(session, account_id)
        if account is None:
            raise ValueError("Unknown account")
        account.email = email  # saved when the block ends
```

Built in: `create`, `update`, `save`, `save_all`, `find_by_id`, `find_all`,
`find_all_by_ids`, `exists_by_id`, `count`, `delete`, `delete_by_id`, `delete_all`,
`delete_all_by_ids`. Each takes the session first. They flush but do not commit, so
all calls in one block succeed or fail together.

- `update(session, Account(id=1, email=...))` copies only the values set on the
  object and raises `ValueError` for an unknown id.
- Sync code uses `with get_session_manager().session() as session:`.
- `EncryptedString` needs `app.database.encryption_key`, a Fernet key.
- Async SQLite needs `aiosqlite` and `url: sqlite+aiosqlite:///demo.db`.
- Tables are not created for you; use Alembic.

Never put entities into Reflex state, because lazy attributes fail outside the
session. Copy them into a Pydantic model
(`AccountModel.model_validate(account, from_attributes=True)`).
