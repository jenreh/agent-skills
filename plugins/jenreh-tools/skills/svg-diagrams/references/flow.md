# Flow diagrams in BPMN

Lanes, events, tasks and gateways. Boxes in a flow have no shadow, no second style and no dark main box.

## Canvas and grid

- Width 920, or 1040 for more than six steps in a row. For Word and slides, stay narrower: see `office.md`. The pool is 16 px from the left and right, 20 px from the top and bottom.
- One lane for each one who acts: a person, an app, a service. Two to four lanes. The user is on top, then the parts in the order in which the call goes down.
- A lane is 104 px high for tasks only, and about 180 px with failures below the tasks. It ends 12 to 24 px below its last element, so a lane without failures is not as high as one with them. Its name fits into its height, about 7 px per character.
- Time runs from left to right. Each step has its own column, also when the lane changes. Columns are 122 to 144 px apart, so 18 to 40 px stay free for lines.
- All tasks of a lane have the same y. Center them in the lane, or 60 px below its top if failures follow.

## Elements

A lane. The name is centered on the height of the lane, at x 34.

```xml
<rect class="pool" x="16" y="20" width="888" height="140"/>
<path class="pool" d="M44 20 V160"/>
<text class="lane" text-anchor="middle" transform="translate(34 90) rotate(-90)">Client</text>
```

Draw in this order: `bg`, lanes, lines, then events, tasks and gateways.

A task is 104 by 56. Its text starts with a verb and has at most about 15 characters per line. One line stands at the center plus 4, two lines at the center minus 3.5 and plus 11.5.

```xml
<rect class="task" x="124" y="66" width="104" height="56" rx="9"/>
<text x="176" y="90.5" class="name" text-anchor="middle">Sign in with</text>
<text x="176" y="105.5" class="name" text-anchor="middle">a password</text>
```

Start and end event, radius 12. The label is 29 below the center, a second line 15 lower. An end event names the result.

```xml
<circle class="shape" cx="78" cy="94" r="12"/>
<text x="78" y="123" text-anchor="middle">Start</text>
<circle class="shape end" cx="680" cy="208" r="12"/>
<text x="680" y="237" text-anchor="middle">Signed in</text>
```

A decision: a diamond that reaches 20 px from its center, with a cross. The question ends with a question mark and stands where no line leaves the diamond. Each exit has a label, `yes` or `no` or the condition.

```xml
<path class="shape" d="M450 188 L470 208 L450 228 L430 208 z"/>
<path class="mark" d="M444.5 202.5 L455.5 213.5 M455.5 202.5 L444.5 213.5"/>
<text x="450" y="241.5" text-anchor="middle">Token still</text>
<text x="450" y="256.5" text-anchor="middle">valid?</text>
<text x="478" y="203" text-anchor="start">yes</text>
```

Steps at the same time: the same diamond with a plus, once to split and once to join. For a center of 276,176:

```xml
<path class="mark" d="M268 176 H284 M276 168 V184"/>
```

A failure that stops the flow: an error event on the lower edge of the task, a red line, and a red end event 48 px below it. For a task whose lower edge is at 176,236:

```xml
<path class="line bad" d="M176 246 V270" marker-end="url(#tip-bad)"/>
<circle class="shape fail" cx="176" cy="236" r="10"/><circle class="shape fail" cx="176" cy="236" r="7.5"/>
<path class="bolt" transform="translate(176 236) scale(.75)" d="M-4 5 L-1.5 -5 L1.5 0.5 L4 -5 L1.5 5 L-1.5 -0.5 z"/>
<circle class="shape end fail" cx="176" cy="284" r="12"/>
<path class="bolt" transform="translate(176 284)" d="M-4 5 L-1.5 -5 L1.5 0.5 L4 -5 L1.5 5 L-1.5 -0.5 z"/>
<text x="176" y="313" text-anchor="middle">Login</text>
<text x="176" y="328" text-anchor="middle">refused</text>
```

Lines all use `class="line"` with `marker-end="url(#tip)"`:

- In a lane: from the right edge of a task to the left edge of the next.
- To another lane: leave the task at its right edge, turn, and enter the next task at the center of its top or bottom edge. Example: `M228 208 H250 V94 H278`.
- A loop back runs through the free space at the top or bottom of the pool, and enters the task from there.

## Decision or failure

Use a gateway if both ways go on, or if the choice is normal. Use an error event if the step refuses or breaks and the flow ends there. A check with an error event needs no gateway behind it.

Show each failure that has its own answer or message, and name that answer: `401`, `File skipped`.
