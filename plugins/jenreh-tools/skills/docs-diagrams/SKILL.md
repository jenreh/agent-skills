---
name: docs-diagrams
description: Draw the hand-written SVG diagrams for a project's documentation, in one shared look with dark mode (boxes and zones for structures, BPMN swimlanes for flows). MUST be used whenever a diagram, picture, chart or visualization is requested, needed or updated in project docs, a README, an ADR or a docs/ folder, such as architecture, packages, modules, deployment, configuration sources, a login, request, import or release flow, states or tables, even if the user only says "visualize this", "add a picture" or "document how X works", and also to replace Mermaid, PlantUML or ASCII diagrams there. Not for draw.io files, app UI, icons or slides.
license: MIT
allowed-tools: Read Write Edit Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/*)
metadata:
  author: jens-rehpoehler
  version: "1.0"
  jenreh.registry/id: "jenreh:jenreh-tools"
  jenreh.registry/kind: "local"
  jenreh.registry/version: "0.2.0"
  jenreh.registry/source-marketplace: "jenreh/agent-skills"
  jenreh.registry/source-commit: "da6be7a816a54981a67640043310219e3297329b"
  jenreh.registry/source-license: "MIT"
  jenreh.registry/source-path: "plugins/jenreh-tools/skills/docs-diagrams"
  jenreh.registry/source-digest: "9f6980a551bf9c27ea7a7b4b20faa39cb2f9aaafd6e5a877faea4f41e2c25d93"
  jenreh.registry/risk-tier: "standard"
  jenreh.registry/data-classification: "internal"
  jenreh.registry/supported-channels: "beta,stable"
argument-hint: "[what the diagram shows, and the page it belongs to]"
---

# Docs Diagrams

> Skill directory: `${CLAUDE_SKILL_DIR}` (the folder that contains this SKILL.md; use that folder if your agent shows the placeholder unexpanded). Bundled paths below are relative to it.

Every diagram is a plain SVG file in `docs/diagrams/`, written by hand and embedded as an image. All files share one `<style>` and `<defs>` block, so the diagrams of all projects look like one set, follow the reader's light or dark mode, and show the same on GitHub, PyPI and a docs site. That is also why Mermaid, PlantUML and ASCII art have no place in these docs.

If the project has written rules for diagrams (`AGENTS.md`, `CLAUDE.md`, a documentation page), they win over this skill.

## 1. Choose the notation

| The diagram shows | Notation | Read | Closest example to open |
| --- | --- | --- | --- |
| Parts and how they connect: architecture, packages, modules, context, deployment, containers, tables | Structure | `references/structure.md` | `examples/overview.svg`, `examples/packages.svg` |
| Alternatives or a lookup, one row for each | Structure, rows | `references/structure.md` | `examples/secret-lookup.svg` |
| Cases next to each other, with a refused outcome | Structure, columns | `references/structure.md` | `examples/access.svg` |
| Three to five steps in a fixed order, without decisions or actors | Structure, timeline | `references/structure.md` | `examples/startup.svg` |
| What each party passes to the next along one path | Structure, lifelines | `references/structure.md` | `examples/middleware-path.svg` |
| States of one thing | Structure, a box for each state | `references/structure.md` | `examples/packages.svg` |
| Who does what, in which order: login, request, import, approval, release | Flow (BPMN) | `references/flow.md` | `examples/login.svg`, `examples/approval.svg`, `examples/release.svg` |

If someone acts and something can be decided or can fail, it is a flow. Draw it in BPMN, not as boxes with arrows.

Read the one reference you need and open one example before you draw. The reference has the measurements and the elements to copy.

## 2. Collect the facts

Take each box and arrow from the code, not from memory or from an older page. Follow the imports, calls and configuration, and use the names that the code uses. A wrong arrow is worse than no diagram, because readers trust a picture more than text.

Then reduce. A diagram answers one question that you can say in one sentence, and that sentence becomes the `<desc>`. Four to nine boxes are normal, thirteen is the most. If you need more, group parts into one box or draw two diagrams.

In a structure, one part becomes the dark `main` box: the subject of the page, or in a dependency diagram the part that most others point to.

Stay on the level of the question. Merge steps that only make sense together, such as choosing a file and pressing upload. Leave out bookkeeping, such as logging, progress and status records, unless the page is about it. Do show the decision that changes the result, such as "Booking known?", because that is what readers come for.

## 3. Draw

Plan the grid first: list the columns and rows with their x and y values, then the boxes, then the lines between box edges. Most layout errors come from placing boxes one by one.

Create the file with the Write tool, without `<style>` and `<defs>`:

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 300" width="760" height="300" role="img" aria-labelledby="title desc">
  <title id="title">How the parts fit together</title>
  <desc id="desc">One to four sentences that say the same as the picture.</desc>
  <rect class="bg" x=".5" y=".5" width="759" height="299" rx="14"/>
  <!-- your elements -->
</svg>
```

Then let the script insert the shared block. It chooses structure or flow from the classes, and it also repairs a block that was changed:

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/diagram.py style docs/diagrams/NAME.svg
```

Rules for both notations:

- Use only the classes of the reference. No `fill`, `stroke`, `font-*` or `style` attributes, because fixed colors break dark mode.
- Lines are horizontal and vertical only, with absolute `M`, `H` and `V`. They start and end exactly on the edge of a box.
- A line never runs through a box or a text, and two lines never cross. If they would, move a box: put a part next to what it uses, or on the other side of its target. Leave a free channel between rows and columns for lines that turn.
- Titles are one to three words, second lines two to five. Use sentence case and the plain words of the page. Label an arrow only if its meaning isn't clear.
- Fit the canvas to the content. If the last column or row stays empty, make the canvas smaller.
- Text has no wrapping. Break it into several `<text>` elements yourself.
- Escape `&`, `<` and `>` in text.

## 4. Check, then look

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/diagram.py check docs/diagrams/NAME.svg
python3 ${CLAUDE_SKILL_DIR}/scripts/diagram.py render docs/diagrams/NAME.svg --out <temp folder>
```

`check` finds a changed style, text that is too wide, overlaps, diagonal or crossing lines, lines through boxes and empty edges. Fix every error, and look at each warning.

`render` writes a light and a dark PNG. Open both, because the script can't judge whether the picture is balanced and easy to follow. Look for uneven gaps, labels that could belong to two arrows, two lines that lie on each other, large empty areas and a reading direction that jumps. Fix them and render again. Don't leave the PNG files in the project.

If rendering isn't possible, say so instead of calling the diagram verified.

## 5. Embed

- Name the file after its content in lower case with dashes, such as `import-pipeline.svg`.
- Embed it where the text explains the topic: `![alt text](../diagrams/NAME.svg)`. The alt text says what the picture tells, not "diagram of".
- In `docs/`, use a relative path. In a README of a public repository that is published as a package, use the full `https://raw.githubusercontent.com/OWNER/REPO/BRANCH/docs/diagrams/NAME.svg` URL, or PyPI doesn't show the image.
- If you replace a Mermaid block, delete it. Keep the text around it if it says more than the picture.
- `check --docs docs` also makes sure that a page embeds the file.

When code changes, update the diagrams that show it in the same change. For an existing diagram, edit the file and keep its layout. If the project's diagrams have another look, ask before you restyle them.
