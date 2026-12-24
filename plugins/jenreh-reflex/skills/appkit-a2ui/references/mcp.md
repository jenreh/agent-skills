# MCP tools with a surface

The extension `org.a2ui/ui` splits a user interface into a layout, which the client loads once,
and the data of each call. Needs `appkit-a2ui[fastmcp]` and FastMCP 4.

## Server

```python
LAYOUT = """\
root = Stack([title, state, restart])
title = Title("Search", 2)
state = Badge($/state)
restart = Button("Restart", Event("restart"))
"""

mcp = FastMCP("status")
a2ui_template(mcp, "a2ui://status", compile_spec(LAYOUT, "status", [mantine_catalog()]))


@a2ui_tool(mcp, resource_uri="a2ui://status", surface_id="status")
def search_status() -> dict[str, str]:
    """Show the state of the search."""
    return {"state": "Down"}


def on_action(action: A2uiAction) -> list[dict[str, Any]]:
    change = {"surfaceId": action.surface_id, "path": "/state", "value": "Running"}
    return [{"version": A2UI_VERSION, "updateDataModel": change}]


register_a2ui_actions(mcp, on_action)
```

- URIs start with `a2ui://`. `a2ui_template` checks the messages when the server starts.
- The returned dict becomes the whole data model (`/`), so the layout binds to its keys.
  Anything else than a dict or a Pydantic model ends up under `/result`.
- `text=` of `a2ui_tool` sets the text for clients without A2UI. The default is the JSON of the
  data.
- `messages=` instead of `resource_uri=` sends a complete surface with each call. Use it only if
  the layout depends on the data.
- `visibility=("app",)` hides a tool from the model.
- `register_a2ui_actions` adds `a2ui_action` and `a2ui_error`. The handlers may be async. The
  reply is checked before it is sent.
- Other keyword arguments of `a2ui_tool` go to `mcp.tool`, such as `name` and `annotations`.

## Client

```python
from fastmcp import Client
from mcp.client.extension import advertise

client = Client(server, extensions=[advertise(MCP_EXTENSION_ID, {})])


async def surface_of(tool: str) -> tuple[str, list[dict[str, Any]]]:
    async with client:
        result = await client.call_tool(tool)
        link = (result.meta or {})[MCP_EXTENSION_ID]
        layout = await client.read_resource(link["resourceUri"])
    surface_id = link["structuredContentSurfaceId"]
    data = {"surfaceId": surface_id, "path": "/", "value": result.structured_content}
    messages = [
        *json.loads(layout[0].text),
        {"version": A2UI_VERSION, "updateDataModel": data},
    ]
    return surface_id, validate_messages(messages, resolve_catalogs())
```

- Without `advertise`, the server sends text and `meta` has an empty `resourceUri`.
- Forward a click with `client.call_tool("a2ui_action", action.wire())`. The messages are in the
  resource of the result: `json.loads(content.resource.text)` where `content.type == "resource"`.
- Ask the user before you forward clicks to a server that they did not add themselves.

## Tests

`Client(mcp, ...)` talks to the server object in the same process, so tests need no port. Test
once with and once without `extensions`.
