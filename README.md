# agent-skills

Canonical, portable [agent skills](https://agentskills.io) shared across **Claude Code**,
**Codex**, and **GitHub Copilot**, published as a plugin marketplace. Projects install the
plugins they need; nothing is copied or linked into the project's repo.

Each skill is a `plugins/<plugin>/skills/<name>/SKILL.md` folder (name + description + markdown, with
optional `scripts/`, `references/`, `assets/`). Skills are tuned for Claude Code
(pre-approved tools, argument hints, pre-filled context, `${CLAUDE_SKILL_DIR}` script
paths) and stay usable in Codex and Copilot, which ignore the Claude-only keys. Codex and
ChatGPT read extra metadata from each skill's `agents/openai.yaml`.

## What's here

```
plugins/<plugin>/        # 9 plugins with 57 skills, agents and MCP servers
.claude-plugin/marketplace.json   # marketplace for Claude Code and GitHub Copilot
assets/jenreh.svg        # shared icon for Codex / ChatGPT
.agents/plugins/marketplace.json  # marketplace for Codex
Taskfile.yml             # task validate | list
docs/cross-agent-skills.md
```

Run `task list` to see every skill and its trigger description. Local MCP servers are pinned
to exact versions; `context7` (in `jenreh-python`) is a remote server.

## Plugin marketplace

Skills are grouped into installable plugins under `plugins/`, usable from **Claude Code**,
**GitHub Copilot** (CLI + VS Code) and **Codex**.
The manifests (`.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`) use the
format shared by Claude Code, the GitHub Copilot CLI, and VS Code's agent plugins — both
tools check `.claude-plugin/` as a fallback manifest location, so **one set of files
serves both ecosystems** with no dual manifests needed.

The same plugins also conform to the vendor-neutral
[Agent Plugins 1.0.0](https://agent-plugins.org) spec, which expects `plugin.json` and
`mcp.json` at the plugin root. Those spec paths are `ln -s` symlinks onto the Claude
files — one file per plugin, no copies, no drift:

```
plugins/jenreh-core/plugin.json -> .claude-plugin/plugin.json
plugins/jenreh-core/mcp.json    -> .mcp.json
```

See [docs/cross-agent-skills.md](docs/cross-agent-skills.md#agent-plugins-100-conformance)
for what each file carries and the one accepted deviation.

**Claude Code:**

```text
/plugin marketplace add gh:jenreh/agent-skills
/plugin install jenreh-agents@jenreh      # pydantic-ai agents, deepeval, tracing
/plugin install jenreh-core@jenreh        # boost, brainstorming, deep-research, …
/plugin install jenreh-design@jenreh      # brand, design-system, frontend-design, …
/plugin install jenreh-graphdb@jenreh     # runic-ogm, runic-migrate
/plugin install jenreh-python@jenreh      # python-architecture, python-coding, docs, TDD, …
/plugin install jenreh-reflex@jenreh      # appkit + reflex skills
/plugin install jenreh-terraform@jenreh   # terraform-*
/plugin install jenreh-tiberio@jenreh     # harmonyhub, homekit, huehub, sonos
/plugin install jenreh-tools@jenreh       # commit-msg, release, docs-diagrams, drawio, …
```

**GitHub Copilot CLI** (and picked up automatically by VS Code's Agent Plugins view):

```text
copilot plugin marketplace add jenreh/agent-skills
copilot plugin install jenreh-agents@jenreh
copilot plugin install jenreh-core@jenreh
copilot plugin install jenreh-design@jenreh
copilot plugin install jenreh-graphdb@jenreh
copilot plugin install jenreh-python@jenreh
copilot plugin install jenreh-reflex@jenreh
copilot plugin install jenreh-terraform@jenreh
copilot plugin install jenreh-tiberio@jenreh
copilot plugin install jenreh-tools@jenreh
```

**Codex / ChatGPT:**

```text
codex plugin marketplace add jenreh/agent-skills
```

Then install plugins from the ChatGPT desktop app. Codex reads
`.agents/plugins/marketplace.json`, the plugin cards from `extensions.com.openai` in each
`plugin.json`, and skill names, icons, and invocation policy from each skill's
`agents/openai.yaml`.

**VS Code** also discovers plugins registered as a marketplace via the
`chat.plugins.marketplaces` setting, or installed locally with `chat.pluginLocations`.

> `jenreh-python` also ships the `code-simplifier` agent (linked for Copilot under
> `com.github.copilot/agents/`) and the remote `context7` MCP server.

Plugin updates are refresh + reinstall (`/plugin marketplace update` or
`copilot plugin update --all`, then reinstall); plugin skills are namespaced, e.g.
`jenreh-core:boost`. Each plugin's `skills/` folder holds real files, so the plugin
directory is self-contained.

## Develop

```bash
task validate   # check the marketplace and plugin manifests (Claude Code CLI)
task list       # list skills + descriptions
```

When you add a plugin or change its version or description, update its
`.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`. List a new plugin in
`.agents/plugins/marketplace.json` too, so Codex finds it.

## License

MIT — see [LICENSE](LICENSE). Individual skills may carry their own license file
(e.g. `frontend-design/LICENSE.txt`); those take precedence for that skill.
