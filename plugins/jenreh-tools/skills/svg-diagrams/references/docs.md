# Diagrams in project documentation

- The file goes to `docs/diagrams/`, unless the project already keeps its diagrams elsewhere.
- Embed it where the text explains the topic: `![alt text](../diagrams/NAME.svg)`. The alt text says what the picture tells, not "diagram of".
- In `docs/`, use a relative path. In a README of a public repository that is published as a package, use the full `https://raw.githubusercontent.com/OWNER/REPO/BRANCH/docs/diagrams/NAME.svg` URL, or PyPI doesn't show the image.
- Embed the source, not an export. It follows the reader's light or dark mode and shows the same on GitHub, PyPI and a docs site. That is also why Mermaid, PlantUML and ASCII art have no place in these docs.
- If you replace a Mermaid block, delete it. Keep the text around it if it says more than the picture.
- `python3 ${CLAUDE_SKILL_DIR}/scripts/diagram.py check docs/diagrams/NAME.svg --docs docs` also makes sure that a page embeds the file.
- When code changes, update the diagrams that show it in the same change.
