# Structure diagrams

Boxes, zones and arrows. The numbers come from the reference diagrams, so a new diagram fits next to the others.

## Canvas and grid

- Width 760 for a normal page. `office.md` has the sizes for Word and slides. Use 800 to 960 for four or more columns. Height as needed, mostly 230 to 500.
- 24 px margin to the first box, 40 px if the boxes sit in a zone. Leave 24 px or more at the bottom.
- Boxes in one row have the same height and the same y. Boxes in one column have the same width and the same center.
- Box height 52 to 70: 56 for a title and one line. Add 17 for each further line.
- Box width 130 to 220. A box that serves the whole row spans the full width.
- Gap between boxes in a row: 10 to 20 without an arrow, 48 or more with an arrow, 90 or more if the arrow has a label.
- Gap between rows: 32 to 48 with an arrow.
- Titles need about 8 px per character, other text 6.5, code 7.3. Leave 8 px on each side.

Example for 760 px with three columns: x 40, 270 and 500, width 220, centers 150, 380 and 610.

## Elements

A box. The title baseline is 24 below the top, the second line 19 lower, each further line 17 lower. For a taller box, move the text down so that it stays centered.

```xml
<rect class="box" x="40" y="24" width="220" height="56" rx="9" filter="url(#lift)"/>
<text x="150" y="48" class="title" text-anchor="middle">YAML files</text>
<text x="150" y="67" text-anchor="middle">config.yaml and profiles</text>
```

The main box: dark, with a gold rule of 28 px centered on its top edge (x is the center minus 14, y is the top plus 1). Every structure has one, for the subject of the diagram or, among states, the normal working state. Use several only if they are the same kind of thing, such as all parts that come from one library.

```xml
<rect class="main" x="40" y="236" width="680" height="56" rx="9" filter="url(#lift)"/>
<path class="rule" d="M366 237 h28"/>
<text x="380" y="260" class="title main-title" text-anchor="middle">Service registry</text>
<text x="380" y="279" class="main-text" text-anchor="middle">one object per class</text>
```

A refused or failed outcome. `red` on the title is optional.

```xml
<rect class="stop" x="540" y="64" width="200" height="70" rx="9" filter="url(#lift)"/>
<text x="640" y="95" class="title" text-anchor="middle">Login page</text>
<text x="640" y="114" text-anchor="middle">redirect</text>
```

A zone groups boxes that belong together, such as a package, a host or a process. The name is in capitals, 16 px from the left and 22 below the top. The first box starts 34 to 40 below the top of the zone, and 16 px stay free on the other sides. Draw zones before boxes. The same `zone-name` text without a zone is the heading of a column.

```xml
<rect class="zone" x="20" y="108" width="720" height="282" rx="12"/>
<text x="36" y="130" class="zone-name">APPKIT-COMMONS</text>
```

Lines and labels:

```xml
<path class="line" d="M200 80 V148" marker-end="url(#tip)"/>
<path class="line gold" d="M380 204 V236" marker-end="url(#tip-gold)"/>
<path class="line bad" d="M424 99 H540" marker-end="url(#tip-bad)"/>
<path class="line dash" d="M668 300 H530" marker-end="url(#tip)"/>
<path class="line" d="M974 120 H1000 V60 H1030" marker-end="url(#tip)"/>
<text x="392" y="224" class="label">registers every section</text>
<text x="482" y="91" class="label" text-anchor="middle">no session</text>
```

- Gray is the normal relation. Gold marks the path that matters, such as the result, the data or the way to the database. Red with `tip-bad` is a refusal. Dashes mean a response, or something that happens only sometimes.
- `marker-start` with the same tip makes an arrow in both directions.
- The label of a vertical line stands 12 px to its right, that of a horizontal line 8 px above it and centered.
- An arrow that starts or ends at a zone counts for every part in it. If it is true for one part only, connect it to that box.
- To split one source into several rows, draw a trunk and give each branch its own arrow.
- Spread several lines on one box edge by at least 16 px.

Other text classes: `code` for names from the code (`title code` for a title), `num` for gold numbers and keys, `label` also for one closing sentence below the picture. Use `code` where the exact spelling matters, not for every name. Names of modules, packages, tables and states are plain titles.

If colors carry a meaning that the picture doesn't explain, add a legend: a 14 px `main` square with `rx="4"` and a `label` next to it.

## Layouts

**Layers** (`examples/overview.svg`, `examples/packages.svg`): sources on top, the main box in the middle, users below. Dependencies point down.

**Left to right**: who calls, the zone with the parts, and on the right what they use. Good for a system context.

**Rows** (`examples/secret-lookup.svg`): each row is one wide box. Its texts share columns: a gold key on the left, the title in the middle, code on the right with `text-anchor="end"`. Column headings use `zone-name`.

**Columns of cases** (`examples/access.svg`): case, handling, refused outcome. Headings above the columns.

**Timeline** (`examples/startup.svg`): a gold line, numbered `main` circles with radius 15, and one box below each number.

**Lifelines** (`examples/middleware-path.svg`): a head box for each party, and a `line life` down from its center. Messages start and end 4 px beside the lifelines and go down in steps of 26 to 30. If the exchange has decisions, draw a flow instead.

**States**: a box for each state, with what it means as the second line. Put the states that can change in one zone and the final states in another. If every active state can end in every final state, one arrow between the zones is enough.

**Tables of a database**: a box for each table with its purpose, not its columns. An arrow points to the table that the foreign key refers to. Use dashes for a link without a constraint. Group tables by owner in zones.

**Numbers**: the reference diagrams have no charts. If a diagram needs one, draw horizontal bars as `box` rectangles, the one that matters as `main`, with the name on the left and the value as `code` at the end of each bar. Start all bars at zero, use one scale and name the unit in the title or the heading.
