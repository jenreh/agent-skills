---
name: "python-documentation"
description: "Docs-as-code for Python projects: Markdown in docs/, rendered by pypress. Covers use cases, reduced arc42 architecture, ADRs, deployment and operations, release process, changelog and release notes, user guide and glossary, plus agentic AI pages (agents, tools, prompts, evals, safety, API) and data science pages (data cards, model cards, experiment records, model evaluation, monitoring). Use it whenever the user wants to set up, restructure, update or audit project documentation, document a change, diff or pull request, write an ADR or record a design decision, prepare a release or changelog, document an agent, tool, prompt, dataset, model or experiment, or find stale, duplicated or broken docs, even if they only say 'update the docs'. Not for docstrings or code comments alone, a standalone README, or writing unrelated to a project's documentation."
metadata:
  jenreh.registry/id: "jenreh:jenreh-python"
  jenreh.registry/kind: "local"
  jenreh.registry/version: "0.7.0"
  jenreh.registry/source-marketplace: "jenreh/agent-skills"
  jenreh.registry/source-commit: "eb24764cea7639b9015655a8da5b0f46f5840c75"
  jenreh.registry/source-license: "MIT"
  jenreh.registry/source-path: "plugins/jenreh-python/skills/python-documentation"
  jenreh.registry/source-digest: "2a9e7c6f0e4bb1eb2e261c5d1ed752cd336f8ab69e048347e62654a6328dee84"
  jenreh.registry/risk-tier: "standard"
  jenreh.registry/data-classification: "internal"
  jenreh.registry/supported-channels: "beta,stable"
---

# Python Project Documentation

One set of Markdown pages in `docs/`, for developers and end users, for Python 3.12 projects, rendered by pypress. This skill decides where each topic lives and how the pages stay current.

Related skills, do not repeat them: `python-architecture` (slices and layers that the building blocks page describes), `mermaid-skill` (diagram syntax), `create-readme` (the repository README).

## Principles

1. **Docs-as-code.** Pages live in the same repository, change in the same pull request as the code and are reviewed like code.
2. **Single source of truth.** Every topic has exactly one home. Other pages link to it, because copies drift apart.
3. **Lightweight.** No MkDocs, Sphinx, mkdocstrings, mike or git-cliff. The only config file is `docs/pypress.json`.
4. **Versions are Git tags.** No versioned doc sites.
5. **Decisions and reasoning, not raw output.** Link to the tracker, notebook or CI run instead of pasting results or logs.
6. **Short and current beats long and stale.** Create a page or folder only when there is content for it.

## Profiles

The base rules in this file always apply. Extensions add rules on top.

| Profile | Applies to | Read |
|---|---|---|
| `software-agentic` | LLM agents, tools, RAG, workflows. Any project with a public API uses its `api/` rule only | `references/software-agentic.md` |
| `data-science` | Data preparation, features, experiments, training, model deployment and monitoring | `references/data-science.md` |

Find the active profiles before doing anything else:

1. Read `profiles:` in the frontmatter of `docs/index.md`, for example `profiles: [software-agentic]`. `[]` means base only.
2. If it is missing, infer from the existing doc folders, then from code and dependencies. Confirm with the user and record the result there.

Read the reference of every active profile. Its rules apply in all four behaviors below. When both extensions are active, also read `references/extensions.md`.

## Structure

```
docs/
  index.md         home page
  pypress.json     title, nav bar, sidebar
  user/            guide, tutorials, FAQ, troubleshooting
  use-cases/       one page per fachlicher use case
  architecture/    01-goals.md, 03-context.md, 05-building-blocks.md,
                   06-runtime.md, 09-decisions/, 12-glossary.md
  operations/      installation, configuration, deployment, runbooks
  release/         process.md, changelog.md
```

Use numeric prefixes where order matters. Add other arc42 chapters (constraints, quality requirements, `11-risks.md`) only when needed.

## Ownership

Before writing a fact, find its home. If it already lives elsewhere, link to it.

| Topic | Only home | Rule |
|---|---|---|
| Use cases | `use-cases/` | One page per use case |
| Deployment steps | `operations/` | Architecture keeps at most one infrastructure diagram plus a link |
| Design decisions | `architecture/09-decisions/NNNN-title.md` | Context, Decision, Consequences, Status |
| Terms | `architecture/12-glossary.md` | Other pages link, never redefine |
| Release process | `release/process.md` | Includes the release checklist |
| Release notes | `release/changelog.md` | Keep a Changelog headings, one section per version, no copy at the repository root |
| Code reference | Docstrings | Describe only key modules, in `05-building-blocks.md` |

## Templates

Copy the template, then fill it. `<extension>` templates are listed in the extension references.

| Page | Template in `templates/base/` |
|---|---|
| Home, site config | `index.md`, `pypress.json` |
| Use case, ADR | `use-case.md`, `adr.md` |
| Architecture chapters | `goals.md`, `context.md`, `building-blocks.md`, `runtime.md`, `glossary.md` |
| User guide task | `user-task.md` |
| Release process and checklist, changelog | `release-process.md`, `changelog.md` |

Pages without a template (installation, configuration, runbooks, tutorials, FAQ) are plain pages with a `#` title and `##` sections.

- Keep the frontmatter `type`. List in `sources` the code paths the page describes, relative to the repository root. The audit uses them to find stale pages.
- Keep every `<!-- section: ... -->` marker directly below its heading. Headings may be translated, markers and frontmatter keys may not. The audit reads required sections from these markers.
- Delete the `<!-- guide: ... -->` and `<!-- home: ... -->` comments.
- A required section that does not apply says so in the project's language ("None"), with a short reason where it helps.

## Constraints

- Never invent features, metrics, results, dataset facts, run IDs, commands or file contents. Take them from the repository or ask. Otherwise write `TODO` and say what is missing.
- Document what the code does today. When the request, a commit message or a docstring promises more than the code does, say so on every page that describes the behaviour, not only in your reply, and do not list it in the changelog as delivered.
- A conclusion you drew is not a fact you read. Two matching version strings do not prove that one file feeds the other: write `TODO: confirm ...` on each page that relies on it.
- Never copy secrets, personal data, raw data or data samples into the docs. Name a setting or environment variable, not its value. This holds when the source file contains the value.
- Write concise, plain text in the project's language. German domain terms are fine when the glossary defines them. Keep a Changelog headings stay in English.

## All behaviors

1. Read `docs/index.md`, `docs/pypress.json` and the active extension references first.
2. Before writing (bootstrap, update, release), list the planned file changes, one line each (create, edit, move, delete, with the reason), and wait for approval. If the user already told you to apply without asking, show the list and continue.
3. Make small, reviewable edits. Leave unaffected text as it is.
4. Adding, renaming, moving or deleting a page changes `docs/pypress.json` in the same edit. Rules: `references/pypress.md`.
5. After writing, run the audit script and report what is still open.

## Bootstrap

1. Inspect the repository: package layout, entry points, dependencies, configuration, CI and deployment files, existing docs and changelog.
2. Propose the active profiles.
3. Plan starter pages only for things that exist. No deployment found means no deployment page; mention it as a gap instead. No domain terms yet means no glossary.
4. With existing docs, map each file to its home and propose moves. Never overwrite or delete without approval. This includes a root `CHANGELOG.md`, which belongs in `release/changelog.md`.
5. After approval, write the pages and `docs/pypress.json`, and add `docs/.pypress/` to `.gitignore`.

## Update after a change

1. Get the change: the pull request description, or the diff of the branch against its base plus uncommitted and untracked files.
2. Match it against the base triggers and those of each active extension.
3. Read the affected pages, plan the edits, then apply them. If nothing documented changed (refactoring, tests, formatting), say so and edit nothing.

| Change in the repository | Update |
|---|---|
| User-visible behaviour | `user/` page, use case, changelog |
| Configuration option or environment variable | `operations/` configuration |
| Deployment or infrastructure | `operations/`, and the infrastructure diagram if the topology changed |
| Architecture or key dependency decision | New ADR |
| Key module added, removed or reshaped | `05-building-blocks.md` |
| Runtime flow | `06-runtime.md` |
| New or changed domain term | `12-glossary.md` |
| Release steps or release workflow | `release/process.md` |

Changelog entries for unreleased work go under `## [Unreleased]`. Record an ADR only for a decision someone made; if the reasoning is unknown, ask or mark it `TODO` with status Proposed.

## Audit

Audit reads and reports. Change nothing unless the user asks.

1. Run the script from the repository root (Python 3.12 or newer, standard library only, read-only):

   ```bash
   uv run --no-project --python 3.12 <skill-dir>/scripts/audit_docs.py docs
   ```

   It prints `path:line rule-id message` and exits with 0 (clean), 1 (findings) or 2 (input error). `section-todo` and `stale-candidate` are notes that do not fail the run. It checks links and anchors, `pypress.json`, required sections, ADR names, changelog headings and copies, use cases no user page links to, and stale candidates.
2. Do the checks that need judgement, comparing pages with the code:
   - the same content in more than one place
   - domain terms used but not defined in the glossary
   - each stale candidate: did the change affect what the page says?
   - code changes without page updates where a page has no `sources`
   - use cases whose user page links to them but does not actually explain the task
   - the audit rules of each active extension
3. Report one list: file, rule, what is wrong, suggested fix. Merge script and judgement findings, errors first. Anything you could not check, such as an external link behind a login, is listed as unverified, not as passed.

## Release

1. Find the last tag (`git describe --tags --abbrev=0`) and read the commits since it. If there is no tag, say so and use the full history.
2. Write the version section in `release/changelog.md` in terms a user understands, grouped under Added, Changed, Deprecated, Removed, Fixed and Security. Merge what is already under Unreleased. Leave out internal noise; do not paste the commit log.
3. Follow `release/process.md`. If it is missing, propose it from the template and what the repository shows.
4. Make sure the checklist holds the items of every active extension, then report each item as met, not met or unknown, with the evidence. Unknown is the honest answer when you cannot verify it.
5. Suggest the version bump (major for breaking changes, minor for features, patch for fixes) and give the reason. Never tag, commit or push unless asked.

## Reference files

| Task | Read |
|---|---|
| Create, move or link pages, edit navigation, add diagrams, preview the site | `references/pypress.md` |
| Agents, tools, prompts, evals, safety, API | `references/software-agentic.md` |
| Datasets, models, experiments, model evaluation, monitoring | `references/data-science.md` |
| Split topics when both extensions are active, or add a new extension | `references/extensions.md` |
