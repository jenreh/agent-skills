# pypress: rendering, links and navigation

pypress serves the Markdown files in `docs/` as a site. The browser renders them; nothing is converted on disk.

## Preview

```bash
uvx --python 3.14 --from "pypress-toolkit>=1.0.2" pypress docs
```

pypress needs Python 3.14. `uvx` runs it in its own environment, so the documented project stays on 3.12 and gets no new dependency. Add `--index-only` to check that the folder is readable without starting a server.

- `docs/index.md` is the home page. Its `#` heading is the fallback site title.
- `docs/.pypress/` is a cache. It belongs in `.gitignore`.
- If `docs/pypress.json` is missing, pypress creates one and never updates it afterwards. Write it yourself before the first run.

## Navigation

The folder structure is the source of truth and `docs/pypress.json` mirrors it. Start from `templates/base/pypress.json`. A page that is not listed there is invisible in the navigation, so change the file in the same edit as the page.

**Nav bar** (`themeConfig.nav`)

- One entry per top-level folder that has pages, with `activeMatch` set to `^/<folder>/`.
- The link points to the folder's `index.md`, else to its first page.
- Order: User, Use Cases, Architecture, Agents, Tools, Prompts, Evaluation, Safety, API, Data Science, Operations, Release. Put any other folder before Operations.

**Sidebar** (`themeConfig.sidebar`)

- An object with one key per top-level folder, `"/<folder>/"`, and `"/"` for the home page.
- First group: the pages directly in the folder, named like the folder.
- One further group per subfolder, with a readable name ("Decisions", not "09 Decisions").
- Order pages by numeric prefix or ADR number, otherwise in reading order.

**Rules**

- No entry for a folder without pages, and no link to a page that does not exist.
- Page links are root paths without suffix: `user/guide.md` is `/user/guide`, `user/index.md` is `/user/`.
- Edit an existing `pypress.json` in place and keep every key this skill does not manage (logo, footer, social links, styles). If it lacks `nav` or `sidebar`, add them.
- Names are in the project's language.

## Frontmatter

pypress reads `title`, `order`, `outline`, `layout`, `sidebar`, `aside`, `prev`, `next`, `footer` and `pageClass`, and ignores unknown keys such as `type`, `sources` and `profiles`.

- The page title is `title`, else the first `#` heading, else the file name.
- "On this page" lists `##` headings only. Set `outline: [2, 3]` when `###` matters.
- Search covers titles and `##` and `###` headings only, so make headings say what the section holds.

## Links and assets

- Use relative links that end in `.md`, for example `[Glossary](../architecture/12-glossary.md#slice)`. They work in pypress and in the Git web view.
- Anchors are the heading in lower case, punctuation removed, spaces as dashes.
- Links to files outside `docs/` do not resolve in the site. Use the repository's web URL, or the path in backticks.
- Images next to the pages are served; link them relatively.
- Hidden files, folders starting with `_`, `node_modules` and `public` are not read as pages.

## Markdown features

- Diagrams: SVG files in `docs/diagrams/`, drawn with the `docs-diagrams` skill and embedded as images with a relative path. pypress also renders fenced `mermaid` blocks. Use them only if that skill is not installed.
- Notes and warnings: GitHub alerts such as `> [!NOTE]` and `> [!WARNING]`. `:::` containers only render in pypress, so avoid them.
- Raw HTML is rendered. Text in angle brackets such as `<name>` disappears unless it is in backticks.
- Task list checkboxes are not a listed feature. Write checklists so they read well as plain lists.
