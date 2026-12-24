# Testing and security helpers

## pytest plugin

```sh
uv add --dev pytest pytest-asyncio faker aiosqlite
```

```python
# conftest.py
pytest_plugins = ["appkit_commons.testing"]
```

It registers an in-memory SQLite `DatabaseConfig` with a test encryption key and a
default `ReflexConfig`, so tests need no configuration files.

| Fixture | Gives |
| --- | --- |
| `async_session` | Session on an empty database with the tables of `Base`, rolled back afterwards |
| `async_engine`, `async_session_factory` | What is behind it |
| `clean_service_registry` | Empty registry; the old content returns after the test |
| `mock_secret_provider`, `mock_secrets` | Secrets from the environment |
| `faker_instance`, `temp_dir`, `captured_logs` | Test data, a folder, log records |

Also: `TEST_PASSWORD`, the one password literal for tests.

```python
async def test_send_welcome(clean_service_registry):
    fake = FakeMailSender()
    clean_service_registry.register_as(MailSender, fake)
    await send_welcome("a@example.com")
    assert fake.sent == ["a@example.com"]
```

`async_session` does not patch `get_asyncdb_session()`. Pass the session into the code
under test, or monkeypatch that function where it is used.

## Passwords

```python
from appkit_commons.security import check_password_hash, generate_password_hash

stored = generate_password_hash(password)  # scrypt
check_password_hash(stored, password)
```

## URLs chosen by someone else (SSRF)

Call this before the server fetches such a URL, and turn off redirects in the HTTP
client, because a redirect or a changed DNS answer can get around the check.

```python
from appkit_commons.net import UnsafeURLError, assert_public_http_url

await assert_public_http_url(url)  # raises UnsafeURLError
```

## Roles

`appkit_commons.roles` has the `Role` model (`id`, `name`, `label`, `description`,
`group`) and `NO_ROLE`.
