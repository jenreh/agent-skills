---
name: svg-diagrams
description: Draw clear, hand-written SVG diagrams in one shared look (boxes and zones for structures, BPMN swimlanes for flows) for any target, such as Word documents, PowerPoint slides, web pages, READMEs and project docs. Use whenever a diagram, picture or visualization is requested or needed to explain architecture, parts and how they connect, a process, a login, request, approval or release flow, a timeline, states or tables, even if the user only says "visualize this", "add a picture" or "I need a diagram for my slides". MUST be used for diagrams in project docs, a README or an ADR, also to replace Mermaid, PlantUML or ASCII diagrams there. Exports a plain SVG and a sharp PNG for Office. Not for draw.io or Mermaid files, data charts, app UI, icons or whole slide layouts.
license: MIT
allowed-tools: Read Write Edit Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/*)
metadata:
  author: jens-rehpoehler
  version: "2.0"
argument-hint: "[what the diagram shows, and where it will be used]"
---

# SVG Diagrams

> Skill directory: `${CLAUDE_SKILL_DIR}` (the folder that contains this SKILL.md; use that folder if your agent shows the placeholder unexpanded). Bundled paths below are relative to it.

Every diagram is one SVG file, written by hand. All files share one `<style>` and `<defs>` block, so they look like one set and follow the reader's light or dark mode. That file is the source. Word, PowerPoint and similar programs get an exported copy of it.

If the project or the user has written rules for diagrams (`AGENTS.md`, `CLAUDE.md`, a documentation page, a corporate design), they win over this skill.

Settle the target first, because it decides the size and the file you deliver:

| Target | Source file | Deliver | Read |
| --- | --- | --- | --- |
| Project docs, README, ADR | `docs/diagrams/NAME.svg` | the source, embedded | `references/docs.md` |
| Word, PowerPoint, other Office files, PDF, email | next to the document, or where the user wants it | the exported SVG or PNG | `references/office.md` |
| Web page | with the page's images | the source, as `<img>` | |
| Not said | the current folder | the source | |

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

Take each box and arrow from the source of truth, not from memory. For software, that is the code: follow the imports, calls and configuration, and use the names that the code uses. For anything else, use the document, the notes or what the user told you, and ask if a connection is unclear. A wrong arrow is worse than no diagram, because readers trust a picture more than text.

Then reduce. A diagram answers one question that you can say in one sentence, and that sentence becomes the `<desc>`. Four to nine boxes are normal, thirteen is the most. If you need more, group parts into one box or draw two diagrams.

In a structure, one part becomes the dark `main` box: the subject of the diagram, or in a dependency diagram the part that most others point to.

Stay on the level of the question. Merge steps that only make sense together, such as choosing a file and pressing upload. Leave out bookkeeping, such as logging, progress and status records, unless the diagram is about it. Do show the decision that changes the result, such as "Booking known?", because that is what readers come for.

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
python3 ${CLAUDE_SKILL_DIR}/scripts/diagram.py style NAME.svg
```

Rules for both notations:

- Use only the classes of the reference. No `fill`, `stroke`, `font-*` or `style` attributes, because fixed colors break dark mode.
- Lines are horizontal and vertical only, with absolute `M`, `H` and `V`. They start and end exactly on the edge of a box.
- A line never runs through a box or a text, and two lines never cross. If they would, move a box: put a part next to what it uses, or on the other side of its target. Leave a free channel between rows and columns for lines that turn.
- Titles are one to three words, second lines two to five. Use sentence case and the plain words of the text around it. Label an arrow only if its meaning isn't clear.
- Fit the canvas to the content. If the last column or row stays empty, make the canvas smaller.
- Text has no wrapping. Break it into several `<text>` elements yourself.
- Escape `&`, `<` and `>` in text.

## 4. Check, then look

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/diagram.py check NAME.svg
python3 ${CLAUDE_SKILL_DIR}/scripts/diagram.py render NAME.svg --out <temp folder>
```

`check` finds a changed style, text that is too wide, overlaps, diagonal or crossing lines, lines through boxes and empty edges. Fix every error, and look at each warning.

`render` writes a light and a dark PNG. Open both, because the script can't judge whether the picture is balanced and easy to follow. Look for uneven gaps, labels that could belong to two arrows, two lines that lie on each other, large empty areas and a reading direction that jumps. Fix them and render again. Don't leave these preview files in the project.

If rendering isn't possible, say so instead of calling the diagram verified.

## 5. Deliver

- Name the file after its content in lower case with dashes, such as `import-pipeline.svg`.
- For project docs, follow `references/docs.md`: where the file goes, how to embed it, and how to check that a page uses it.
- For Word, PowerPoint and other Office files, follow `references/office.md` and export a copy:

  ```bash
  python3 ${CLAUDE_SKILL_DIR}/scripts/diagram.py export NAME.svg --out <folder>
  ```

- Give the user alt text with the file. It says what the picture tells, not "diagram of".
- Keep the source file. To change a diagram, edit the source, keep its layout and export again. If existing diagrams have another look, ask before you restyle them.
