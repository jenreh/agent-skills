# Combining and adding extensions

## When both extensions are active

Each of these topics could land in two places. Use this split:

| Topic | Home |
|---|---|
| Evaluation of LLM and agent behaviour | `evaluation/` |
| Evaluation criteria for trained models | `data-science/evaluation/` |
| Choice of a third-party LLM | Agent page and ADR |
| Own trained or fine-tuned model | Model card, linked from the agent page |
| Cost, latency and observability setup | `operations/` |
| Alert thresholds for trained models | `data-science/monitoring/` |
| General project risks | `architecture/11-risks.md` |
| Agent safety risks | `safety/` |
| Model-specific risks | Model card |

## Adding an extension

Add one reference file with the headings Activation, Folders and ownership, Templates, Update triggers, Audit rules, Release checklist items and Extra constraints; one folder under `templates/`; and one row in the Profiles table. Extensions only add. They never override or repeat a base rule, and link to a topic that already has a home. The audit script needs no change: it reads `<!-- home: folder/ -->` and `<!-- section: key [blocking] [link=folder/] -->` from the templates. `blocking` turns a `TODO` into an error, `link=` requires a link into that folder.
