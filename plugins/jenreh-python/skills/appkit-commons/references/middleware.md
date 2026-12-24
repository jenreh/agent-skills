# ASGI middleware

Read this when wiring middleware into a Reflex or FastAPI app (HTTPS behind a proxy,
security headers).

`appkit_commons.middleware` holds two pure ASGI middlewares. They work with any ASGI
app. Do not copy them into an app.

## Reflex

```python
from appkit_commons.middleware import (
    ForceHTTPSMiddleware,
    SecurityHeadersMiddleware,
    trusted_proxy_hosts_from_env,
)
from starlette.types import ASGIApp


def add_security_headers(asgi_app: ASGIApp) -> ASGIApp:
    return SecurityHeadersMiddleware(asgi_app)


def add_https_middleware(asgi_app: ASGIApp) -> ASGIApp:
    return ForceHTTPSMiddleware(asgi_app, trusted_hosts=trusted_proxy_hosts_from_env())


rx.App(api_transformer=[create_rest_api(), add_security_headers, add_https_middleware])
```

## FastAPI

```python
from appkit_commons.middleware import (
    ForceHTTPSMiddleware,
    SecurityHeadersMiddleware,
    trusted_proxy_hosts_from_env,
)
from fastapi import FastAPI

app = FastAPI()
# The middleware added last runs first, so ForceHTTPSMiddleware goes last.
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(ForceHTTPSMiddleware, trusted_hosts=trusted_proxy_hosts_from_env())
```

## Behavior

- `ForceHTTPSMiddleware` sets `scope["scheme"]` from `X-Forwarded-Proto`; it never
  redirects. Set `FORWARDED_ALLOW_IPS` to the proxy addresses (single addresses, no
  ranges) wherever the backend port can be reached without the proxy; unset or `*`
  trusts every client.
- `SecurityHeadersMiddleware` adds `X-Content-Type-Options`, `Referrer-Policy`,
  `Content-Security-Policy: frame-ancestors 'self'`, `Permissions-Policy` (camera,
  microphone, geolocation for this origin), `Cross-Origin-Opener-Policy:
  same-origin-allow-popups` and, on https, HSTS. Headers a
  route sets itself are kept. A full CSP stays with the proxy (Reflex needs inline
  scripts).
- In Reflex, transformers apply in list order, each wrapping the previous. Put
  `SecurityHeadersMiddleware` before `ForceHTTPSMiddleware`, so it sits inside it and
  sees the corrected scheme when it decides on HSTS.
- Tests: `BASE_SECURITY_HEADERS` and `HSTS` are module constants; assert on them.
