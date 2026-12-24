# Rendering, streaming and clicks

## Contents

- Component
- Stream a surface into Reflex state
- Answer clicks
- Forms with errors
- Tests

## Component

`a2ui_surface(messages, surface_id, *, action_url="", **props)`

- `messages`: JSON string of the message list, or a state var with it.
- `surface_id`: has to be the id in the messages.
- `action_url`: URL that gets the clicks, as `f"{get_config().api_url}/api/a2ui"` with
  `from reflex.config import get_config`. The browser uses it as it is, so a bare path goes to
  the port of the pages in development and fails there. No `public_path()`.

The component brings the MantineProvider and loads the map code only if a surface has a map.

## Stream a surface into Reflex state

`feed` takes any pieces of text and says whether something changed. `snapshot()` is valid at
every moment. `close()` checks the result and raises `A2uiSpecError`.

```python
def replace_surface(surface_id: str, messages: list[dict[str, Any]]) -> str:
    delete = {"version": A2UI_VERSION, "deleteSurface": {"surfaceId": surface_id}}
    return json.dumps([delete, *messages])


class PageState(rx.State):
    messages: str = ""
    error: str = ""

    @rx.event
    async def draw(self) -> AsyncGenerator[None]:
        stream = SurfaceStream("answer", [mantine_catalog()])
        try:
            async for text in model_text():
                if stream.feed(text).changed and (ops := stream.snapshot()):
                    self.messages = replace_surface("answer", ops)
                    yield
            self.messages = replace_surface("answer", stream.close())
        except A2uiSpecError as error:
            self.error = str(error)
```

- `snapshot()` is empty until `root` is known.
- Deleting an unknown surface is harmless, creating a known one is not. So the delete always
  comes first.
- Models like to add code fences. `compile_spec` removes them; for a stream use
  `normalize_spec` on the whole text or tell the model not to.
- `fmt="json"` compiles A2UI JSON instead of Express. `detect_format(spec)` finds out which.
- With a slow model, limit the updates to about 20 per second.

## Answer clicks

The browser posts `{"kind": "action", "payload": {name, surfaceId, sourceComponentId,
timestamp, context}}` and applies the messages of the answer.

```python
class SurfaceEvent(BaseModel):
    kind: str
    payload: A2uiAction  # .name, .surface_id, .context


@api.post("/api/a2ui")
async def click(
    event: SurfaceEvent, session: RequiredSession
) -> dict[str, list[dict[str, Any]]]:
    if event.payload.name != "select_place":
        return {"messages": []}
    place = str(event.payload.context.get("id", ""))
    change = {
        "surfaceId": event.payload.surface_id,
        "path": "/selected",
        "value": place,
    }
    return {"messages": [{"version": A2UI_VERSION, "updateDataModel": change}]}


app = rx.App(api_transformer=api)
```

`RequiredSession` comes from `appkit_auth.fastapi`. Leave it out only in an app without a login.

The spec decides what the context contains: `Event("select_place", {id: $/selected})` sends the
current value, `{id: "museum"}` a literal. For a map, the clicked marker is written to the path
of `selectedId` before the event is sent.

## Forms with errors

```text
root = Stack([name, submit, status], _, _, 480)
$/form = {name: ""}
$/errors = {name: ""}
$/status = "Fill in the form."
name = TextInput("Name", $/form/name, _, _, true, $/errors/name)
submit = Button("Save", Event("save", {form: $/form}))
status = Text($/status)
```

The route checks `context["form"]`, which can be anything, and answers with new values for
`/errors` and `/status`. The input of the user stays.

## Tests

No browser needed:

```python
def test_spec_compiles() -> None:
    messages = compile_spec(SPEC, "sales", [mantine_catalog()])
    assert next(iter(messages[0].keys() - {"version"})) == "createSurface"


def test_click_selects_the_place(client: TestClient) -> None:
    payload = {
        "name": "select_place",
        "surfaceId": "trip",
        "sourceComponentId": "map",
        "context": {"id": "museum"},
    }
    reply = client.post("/api/a2ui", json={"kind": "action", "payload": payload})
    assert reply.json()["messages"][0]["updateDataModel"]["value"] == "museum"
```

Look at a new surface in the browser too. The checks don't see that a chart is too wide for its
card or that a map has no height.
