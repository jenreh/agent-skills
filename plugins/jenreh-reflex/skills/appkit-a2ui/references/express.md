# A2UI Express

The text format in which models and people write surfaces. `compile_spec` turns it into messages.

## Contents

- Syntax
- Actions
- Layout advice
- Complete example
- Components with their arguments

## Syntax

```text
root = Stack([title, card], "md")
title = Title("Orders", 2)
card = Card(table, _)
$/orders = [{id: "A1", total: "$20"}]
table = Table([{key: "id", label: "Order"}, {key: "total", label: "Total"}], $/orders)
```

- One statement per line: `name = Component(arguments)`. `root` comes first.
- Arguments are positional. Skip an optional one with `_`, leave out the ones at the end. No
  `null`, no keyword arguments.
- Children are names of other lines: a list for `children`, a single name for `child`.
- Strings have double quotes. Lists are `[a, b]`, maps are `{key: value}` with bare keys.
- `$/path = value` writes the data model, `$/path` binds a value to it. Paths are JSON pointers:
  `$/form/name`.
- Inputs need a path as their value, or the input of the user is lost.
- Arguments marked with `(static)` can't be bound to a path.

## Actions

`Event("name", {key: $/path}, userMessage="...")` is the action of a `Button` and of `onSelect`
of a `Map`. The map contains what the click sends.

## Layout advice

- Layouts fill the full width. Give a form a `maxWidth` of about 480: `Stack([...], _, _, 480)`.
- A chart in a `SimpleGrid` with several columns needs a small height. A `DonutChart` is as wide
  as it is high, so use about 180 in half a page.
- Use `Stat` for numbers, `Badge` for a state, `Alert` for a message.
- Stay below about 60 components. Models get slow and make mistakes with more.

## Complete example

```text
root = Stack([title, map, detail, stops])
title = Title("Berlin in a day", 2)
$/places = [{id: "gate", lat: 52.5163, lng: 13.3777, label: "Brandenburg Gate"}, {id: "museum", lat: 52.5169, lng: 13.4019, label: "Museum Island"}]
$/selected = ""
$/detail = "Click a marker or a button."
map = Map($/places, _, _, _, $/selected, 380, Event("select_place", {id: $/selected}))
detail = Alert($/detail, "Selected place", "blue", "map-pin")
stops = Group([gate, museum])
gate = Button("Brandenburg Gate", Event("select_place", {id: "gate"}), "light")
museum = Button("Museum Island", Event("select_place", {id: "museum"}), "light")
```

## Components with their arguments

From `build_a2ui_prompt([APPKIT_MANTINE_CATALOG_ID])`. `?` marks an optional argument. The basic
catalog of A2UI is also bundled: `build_a2ui_prompt([BASIC_CATALOG_ID])` prints it.

• Alert(text, title?, color? (static), icon? (static))
  - Description: Callout box.
  - text: Message.
  - color: Mantine theme color. Must be one of: 'blue', 'cyan', 'teal', 'green', 'yellow', 'orange', 'red', 'pink', 'violet', 'gray'
  - icon: Icon name, see Icon.
• Anchor(text, url)
  - Description: Link opening in a new tab; http(s) URLs only.
• AreaChart(data, xKey (static), series (static), stacked? (static), height? (static), title?)
  - Description: Area chart.
  - data: List of row objects, e.g. $/sales.
  - xKey: Key of the category (x) value in each row.
  - series: Series to plot. Each item names a key in the data rows.
    List of maps keys:
    * name - Key of the value in each data row.
    * label - Legend label.
    * color - Mantine theme color.
  - height: Pixels, default 260.
• Badge(text, color? (static), variant? (static))
  - Description: Small status label.
  - color: Mantine theme color. Must be one of: 'blue', 'cyan', 'teal', 'green', 'yellow', 'orange', 'red', 'pink', 'violet', 'gray'
  - variant: Must be one of: 'light', 'filled', 'outline', 'dot'
• BarChart(data, xKey (static), series (static), stacked? (static), orientation? (static), height? (static), title?)
  - Description: Bar chart.
  - data: List of row objects, e.g. $/sales.
  - xKey: Key of the category (x) value in each row.
  - series: Series to plot. Each item names a key in the data rows.
    List of maps keys:
    * name - Key of the value in each data row.
    * label - Legend label.
    * color - Mantine theme color.
  - orientation: Must be one of: 'vertical', 'horizontal'
  - height: Pixels, default 260.
• Button(label, action (static), variant? (static), color? (static), disabled?)
  - Description: Button that dispatches an action.
  - variant: Must be one of: 'filled', 'light', 'outline', 'subtle'
  - color: Mantine theme color. Must be one of: 'blue', 'cyan', 'teal', 'green', 'yellow', 'orange', 'red', 'pink', 'violet', 'gray'
• Card(child (static), padding? (static))
  - Description: Bordered card around a single child; wrap several in a Stack.
  - child: Single child ID.
  - padding: Must be one of: 'xs', 'sm', 'md', 'lg', 'xl'
• Checkbox(label, value)
  - Description: Checkbox.
• DateInput(label, value, placeholder?)
  - Description: Date picker; value is an ISO date string.
• Divider(label?, orientation? (static))
  - Description: Thin separator line.
  - label: Optional centered label.
  - orientation: Must be one of: 'horizontal', 'vertical'
• DonutChart(data, height? (static), title?, label?)
  - Description: Donut chart of shares.
  - data: List of {name, value, color?} objects.
  - height: Pixels, default 220.
  - label: Center label.
• Group(children, gap? (static), justify? (static), align? (static))
  - Description: Horizontal layout; wraps on small screens.
  - children: Children IDs.
  - gap: Must be one of: 'xs', 'sm', 'md', 'lg', 'xl'
  - justify: Must be one of: 'start', 'center', 'end', 'space-between'
  - align: Must be one of: 'start', 'center', 'end', 'stretch'
• Icon(name (static), size? (static), color? (static))
  - Description: Single lucide icon.
  - name: Lucide icon name. Must be one of: 'activity', 'alert-circle', 'arrow-down', 'arrow-right', 'arrow-up', 'bell', 'calendar', 'check', 'chevron-right', 'clock', 'credit-card', 'dollar-sign', 'download', 'globe', 'heart', 'home', 'info', 'landmark', 'layers', 'mail', 'map-pin', 'message-circle', 'package', 'percent', 'phone', 'search', 'settings', 'shopping-cart', 'star', 'tag', 'target', 'thumbs-up', 'trending-down', 'trending-up', 'truck', 'user', 'users', 'wallet', 'wifi', 'zap', 'headphones', 'battery', 'coffee', 'utensils', 'building', 'tree-pine', 'train', 'music', 'camera', 'book-open'
  - size: Pixels, default 20.
  - color: Mantine theme color. Must be one of: 'blue', 'cyan', 'teal', 'green', 'yellow', 'orange', 'red', 'pink', 'violet', 'gray'
• Image(url, alt?, height? (static), radius? (static), fit? (static))
  - Description: Picture from an http(s) or data URL.
  - height: Pixels.
  - radius: Must be one of: 'xs', 'sm', 'md', 'lg', 'xl'
  - fit: Must be one of: 'cover', 'contain'
• LineChart(data, xKey (static), series (static), curve? (static), height? (static), title?)
  - Description: Line chart.
  - data: List of row objects, e.g. $/sales.
  - xKey: Key of the category (x) value in each row.
  - series: Series to plot. Each item names a key in the data rows.
    List of maps keys:
    * name - Key of the value in each data row.
    * label - Legend label.
    * color - Mantine theme color.
  - curve: Must be one of: 'linear', 'natural', 'step'
  - height: Pixels, default 260.
• Map(markers, route?, center? (static), zoom? (static), selectedId?, height? (static), onSelect? (static))
  - Description: Interactive map. Fits all markers unless center/zoom is given. Clicking a marker dispatches onSelect.
  - markers: List of {id, lat, lng, label, popup?, color?} objects, e.g. $/places.
  - route: Optional list of {lat, lng} points drawn as a line.
  - center: Map with keys:
    * lat
    * lng
  - zoom: 0-18; used with center.
  - selectedId: Marker id to highlight and zoom to.
  - height: Pixels, default 360.
• NumberInput(label, value, min? (static), max? (static), step? (static))
  - Description: Numeric input.
• Paper(child (static), padding? (static), withBorder? (static))
  - Description: Plain padded surface around one child.
  - child: Single child ID.
  - padding: Must be one of: 'xs', 'sm', 'md', 'lg', 'xl'
• Progress(value, label?, color? (static))
  - Description: Horizontal progress bar.
  - value: 0-100.
  - color: Mantine theme color. Must be one of: 'blue', 'cyan', 'teal', 'green', 'yellow', 'orange', 'red', 'pink', 'violet', 'gray'
• RingProgress(value, label?, color? (static), size? (static))
  - Description: Circular progress with a centered label.
  - value: 0-100.
  - color: Mantine theme color. Must be one of: 'blue', 'cyan', 'teal', 'green', 'yellow', 'orange', 'red', 'pink', 'violet', 'gray'
  - size: Pixels, default 120.
• SegmentedControl(value, options (static))
  - Description: Inline single choice.
  - options: Options to pick from.
    List of maps keys:
    * label
    * value
• Select(label, value, options (static), placeholder?)
  - Description: Dropdown; value is the chosen option value.
  - options: Options to pick from.
    List of maps keys:
    * label
    * value
• SimpleGrid(children, cols? (static), spacing? (static))
  - Description: Responsive grid with equal columns.
  - children: Children IDs.
  - cols: Columns on wide screens (1 on phones).
  - spacing: Must be one of: 'xs', 'sm', 'md', 'lg', 'xl'
• Slider(value, label?, min? (static), max? (static), step? (static))
  - Description: Numeric slider.
• Stack(children, gap? (static), align? (static), maxWidth? (static))
  - Description: Vertical layout.
  - children: Children IDs.
  - gap: Must be one of: 'xs', 'sm', 'md', 'lg', 'xl'
  - align: Must be one of: 'start', 'center', 'end', 'stretch'
  - maxWidth: Max width in pixels; omit to fill the full width. Use ~480 for forms, leave dashboards unset.
• Stat(label, value, diff?, trend? (static), icon? (static))
  - Description: Key metric: label, big value, optional change.
  - value: Formatted value, e.g. "$1.2M".
  - diff: Change text, e.g. "+12%".
  - trend: Colors and icons the diff. Must be one of: 'up', 'down', 'flat'
  - icon: Icon name, see Icon.
• Switch(label, value)
  - Description: On/off switch.
• Table(columns (static), rows, caption?)
  - Description: Table; bind rows to a list of objects in the data model.
  - columns: List of maps with keys:
    * key - Row key.
    * label
    * align
  - rows: List of row objects, e.g. $/deals.
• Tabs(tabs (static))
  - Description: Tabbed container; one child per tab.
  - tabs: Tabs.
    List of maps keys:
    * title
    * child - Tab content ID.
• Text(text, size? (static), color? (static), fw? (static))
  - Description: Body text; supports **bold**, *italic*, `code`, [links](https://...) and - lists.
  - size: Must be one of: 'xs', 'sm', 'md', 'lg', 'xl'
  - color: Must be one of: 'blue', 'cyan', 'teal', 'green', 'yellow', 'orange', 'red', 'pink', 'violet', 'gray', 'dimmed'
  - fw: Must be one of: 'normal', 'medium', 'bold'
• TextInput(label, value, placeholder?, description?, required? (static), error?)
  - Description: Single-line text input; bind value to a path.
  - value: Bind with a path, e.g. $/form/name.
  - error: Validation message shown under the field; bind a path such as $/errors/email and leave it empty when valid.
• Textarea(label, value, placeholder?, rows? (static))
  - Description: Multi-line text input.
• Title(text, order? (static))
  - Description: Heading.
