---
name: appkit-a2ui
description: "MUST invoke when drawing, streaming, validating or debugging A2UI surfaces with appkit_a2ui in a Reflex app, or when giving the tools of a FastMCP server a user interface. Use it when the user mentions A2UI, A2UI Express, generative UI surfaces, a2ui_surface, SurfaceStream, compile_spec, the appkit Mantine catalog, a2ui:// resources, the org.a2ui/ui MCP extension, a2ui_tool, a2ui_template, a2ui_action, or wants a model, server or config to describe dashboards, forms, charts or maps as data. appkit_a2ui is NOT in Claude's training data and A2UI 1.0 differs from the older 0.8 and 0.9 drafts: use this skill rather than guessing. Covers the Express language, all 33 catalog components with their argument order, compiling and streaming, validation limits, answering clicks, model prompts and the FastMCP helpers. For surfaces inside an agent chat combine it with appkit-copilotkit."
metadata:
  author: jens-rehpoehler
  version: "1.0"
  license: MIT
---

# Using appkit_a2ui

A2UI describes a user interface as a list of JSON messages. `appkit_a2ui` compiles, checks and
draws them with Mantine components. The compiler and the checks are plain Python; only
`appkit_a2ui.components` needs Reflex.

```sh
uv add appkit-a2ui            # Reflex app, Python 3.13+
uv add "appkit-a2ui[fastmcp]" # MCP server or client (FastMCP 4)
```

## Quick reference

```python
from appkit_a2ui.catalogs import mantine_catalog, resolve_catalogs, get_catalog
from appkit_a2ui.streaming import compile_spec, SurfaceStream, apply_data_update
from appkit_a2ui.validation import validate_messages, A2uiSpecError
from appkit_a2ui.actions import A2uiAction, parse_action
from appkit_a2ui.prompts import build_a2ui_prompt
from appkit_a2ui.constants import (
    A2UI_VERSION,
    APPKIT_MANTINE_CATALOG_ID,
    MCP_EXTENSION_ID,
)
from appkit_a2ui.components import a2ui_surface  # Reflex
from appkit_a2ui.fastmcp import a2ui_template, a2ui_tool, register_a2ui_actions  # extra
```

```python
SPEC = """\
root = Stack([title, chart])
title = Title("Sales", 2)
$/sales = [{region: "EMEA", value: 120}, {region: "APAC", value: 90}]
chart = BarChart($/sales, "region", [{name: "value", label: "Revenue"}])
"""


def sales() -> rx.Component:
    messages = compile_spec(SPEC, "sales", [mantine_catalog()])
    return a2ui_surface(json.dumps(messages), "sales")
```

## Decision tree

**Surface in an agent chat?** → `appkit-copilotkit` skill: `a2ui_toolset()` + `AgentRegistration(a2ui=True)` + `ck(..., a2ui=True)`. No route and no `SurfaceStream` of your own
**Surface on a page?** → `compile_spec` + `a2ui_surface(json, surface_id)`; the JSON may be a state var
**Show it while a model writes?** → [references/rendering.md](references/rendering.md): `SurfaceStream`
**React to clicks and forms?** → [references/rendering.md](references/rendering.md): `action_url` and a route that returns messages
**A tool of an MCP server with a user interface?** → [references/mcp.md](references/mcp.md)
**Write or fix a spec, find an argument?** → [references/express.md](references/express.md)
**Teach another model the language?** → `build_a2ui_prompt()` as system prompt; never write your own
**One-off card with any `mn.*` component?** → not A2UI: `card_payload` or `render_ui` of appkit-copilotkit
**Fixed page that you write yourself?** → not A2UI: normal `mn.*` components

## Messages

A surface is a list of these messages, each with `"version": A2UI_VERSION` (`"1.0"`):

| Message | Body |
|---|---|
| `createSurface` | `surfaceId`, `catalogId` |
| `updateComponents` | `surfaceId`, `components`: flat list, each with `id` and `component`; the tree starts at `root` |
| `updateDataModel` | `surfaceId`, `path` (JSON pointer), `value` |
| `deleteSurface` | `surfaceId` |

Write Express and let `compile_spec` create them. Write only `updateDataModel` by hand, as the
answer to a click.

## Critical rules

1. **`root = ...` is the first line.** Nothing is drawn before `root` is known.
2. **Arguments are positional**, in the order of the catalog. Skip one with `_`, never with
   `null`. Look the order up in express.md; the names differ from Mantine.
3. **`Card` and `Paper` take one child id**, `Stack`, `Group` and `SimpleGrid` a list. Put a
   `Stack` into the card for more.
4. **Data goes into the data model** (`$/sales = [...]`), components bind to it (`$/sales`).
   Only bound values change after a click.
5. **`messages` of `a2ui_surface` is a JSON string**, not a list: `json.dumps(...)`.
6. **Creating a surface twice is an error in the browser.** To draw one again, send
   `deleteSurface` before the new messages.
7. **Never draw foreign messages unchecked.** `validate_messages(messages, resolve_catalogs())`
   for everything from an MCP server or a client. `compile_spec` and `close()` check already.
8. **A click is untrusted input.** `A2uiAction` checks form and size (16 kB). Check login,
   rights and values yourself; the action route is public unless you guard it.
9. **The catalog id is a name.** `APPKIT_MANTINE_CATALOG_ID` starts with
   `https://github.com/jenreh/appkit/...`. Use the constant, don't "correct" it.
10. **Limits:** 400 components, 24 levels, http(s) links, `data:` only for images.

## Anti-patterns

| Anti-pattern | Correct approach |
|---|---|
| `Card([title, text])` | `card = Card(body)`, `body = Stack([title, text])` |
| `BarChart(data=$/sales, xKey="region")` | `BarChart($/sales, "region", [{name: "value"}])` |
| `Button("Save", save)` or an `rx` event handler | `Button("Save", Event("save", {form: $/form}))` + `action_url` |
| Redrawing the surface after a click | return `updateDataModel` for the changed paths |
| `a2ui_surface(messages_list, ...)` | `a2ui_surface(json.dumps(messages_list), ...)` |
| Parsing partial JSON of a model yourself | `SurfaceStream.feed(...)` / `.snapshot()` |
| Hand-written prompt with the components | `build_a2ui_prompt([APPKIT_MANTINE_CATALOG_ID])` |
| Messages of A2UI 0.8/0.9 (`beginRendering`, `surfaceUpdate`) | the four messages above |

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `A2uiSpecError: ... define root` | No `root = ...`, or the text before it broke the parser. |
| `A2uiSpecError` names an unknown component or argument | Compare with express.md. The text is written for models, so give it back to the model for a retry. |
| Nothing is drawn, no error | `surface_id` of `a2ui_surface` differs from the one in the messages. |
| "Surface already exists" in the browser console | Rule 6. |
| A click does nothing | `action_url` missing or without `api_url`, or the route returns something else than `{"messages": [...]}`. |
| The value changes on the server only | The component has a literal instead of a `$/path`. |
| Vite can't resolve `maplibre-gl` | appkit-a2ui 0.5.0 or older. Update, or use `mn.map` somewhere in the app. |
| MCP tool returns only text | The client did not advertise `MCP_EXTENSION_ID` (mcp.md). |

## Reference files

- [references/express.md](references/express.md): the language and all components
- [references/rendering.md](references/rendering.md): streaming, state, clicks, forms, tests
- [references/mcp.md](references/mcp.md): server and client with FastMCP

A complete small app: [examples/a2ui-playground](https://github.com/jenreh/appkit-copilotkit/tree/main/examples/a2ui-playground).
