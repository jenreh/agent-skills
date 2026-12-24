# Secrets

Read this when adding a secret, choosing a store or using `appkit-secrets`.

A `secret:<name>` value in settings is resolved when the configuration loads. It
works for text fields and lists of text, not inside a `dict` field. In code:

```python
from appkit_commons.configuration import get_secret

api_key = get_secret("mail-api-key")  # SecretNotFoundError if missing
```

## Providers

`SECRET_PROVIDER` picks the store. `SECRET_NAMESPACE` separates apps that share one.

| `SECRET_PROVIDER` | Store | Name with namespace `myapp` | Extra |
| --- | --- | --- | --- |
| `local` (default) | environment and `.env`: `db-password` or `DB_PASSWORD` | no namespace | none |
| `macos` | Keychain, account = namespace (`appkit` if unset) | service `name` | none |
| `windows` | Credential Manager | target `myapp:name` | `windows` |
| `azure` | the vault at `AZURE_KEY_VAULT_URL` | `myapp-name`, lower case | `azure` |
| `aws_ssm` | SSM Parameter Store (`AWS_PROFILE`, `AWS_REGION`) | `/myapp/name` | `aws` |

Without a namespace, `azure` and `aws_ssm` use the plain name. Unknown providers
raise `ValueError`.

`azure` covers two vaults, chosen by the host in the URL:

- Azure Key Vault: sign in with `az login`.
- Local appkit-vault (`https://localhost:8443`, development only): sign in with
  `appkit-secrets login` and set `APPKIT_VAULT_CA_BUNDLE`. `appkit_vault` as a
  provider name still works, but use `azure` so that code and configuration are the
  same in development and production.

Use letters, digits and `-` in names. Key Vault allows nothing else, and `db-password`,
`db.password` and `db_password` collide as environment variables.

## `appkit-secrets` (`cli` extra)

| Command | Does |
| --- | --- |
| `add <name>`, `update <name>` | Prompts for the value, or reads it with `--stdin` |
| `delete <name>` | `--yes` skips the question, `--purge` removes it from a vault for good |
| `list` | Names, masked values, dates; `--names-only` for names |
| `env [<name>...]` | Shell exports with the full values, for `SECRET_PROVIDER=local` |
| `check` | Is every `secret:` of `configuration/` present? `--profiles`, `--all-profiles`; exit 1 if not |
| `import-env` | Copies secrets from `.env` into the store; `--dry-run` first, then `--prune` |
| `login`, `logout`, `whoami` | appkit-vault sign-in |
| `completion [<shell>]` | Tab completion script |

Global options `--provider` and `--namespace` go before the command.

- `env` prints secret values. Do not run it where the output is logged or shown; use
  `check` or `list --names-only` to see what exists.
- `import-env --prune` keeps a `.bak` file that still holds the secrets.
- An installed `appkit-secrets` does not read the project's `.env`; export
  `SECRET_PROVIDER`, `SECRET_NAMESPACE` and the vault variables in the shell.
