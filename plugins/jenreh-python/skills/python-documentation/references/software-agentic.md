# Extension: software-agentic

Adds to the base rules in `SKILL.md`; it changes none of them.

## Activation

Software projects and agentic AI projects (LLM agents, tools, RAG, workflows), for example Python apps built with Reflex. Signals: an LLM or agent SDK among the dependencies, prompt files, tool definitions, eval suites.

A plain software project without agents uses only the `api/` rule, and only if it exposes an interface. It does not need the profile for anything else.

## Folders and ownership

Create only the folders that apply. What each page contains is defined by its template.

| Topic | Only home |
|---|---|
| Agent or workflow, one page each | `agents/` |
| Tool or integration the agents or app can call, one page each | `tools/` |
| Prompt and context design, versions | `prompts/`. The prompt text in the code is the source of truth: explain intent and changes, never copy the text |
| Eval sets, judging, thresholds, regression tests | `evaluation/` |
| Guardrails, permissions, human oversight, safety risks | `safety/` |
| Public interfaces and contracts, only if exposed | `api/` |

Topics whose home is already a base folder:

| Topic | Home |
|---|---|
| Model and provider choice, build vs. buy, RAG vs. fine-tuning, framework and orchestration choice | ADR in `architecture/09-decisions/` |
| Agent runtime flows | Flow diagrams (`docs-diagrams` skill) in `architecture/06-runtime.md`, linked from the agent page |
| Cost, latency and observability setup | `operations/`, linked from the agent page |

## Templates

| Page | Template in `templates/software-agentic/` |
|---|---|
| Agent or workflow | `agent.md` |
| Tool or integration | `tool.md` |
| Prompt | `prompt.md` |
| Evaluation | `evaluation.md` |
| Safety and risk | `safety.md` |

`api/` pages have no template: describe the interface and its contract, and link to the schema in the repository.

## Update triggers

| Change in the repository | Update |
|---|---|
| New or changed agent, tool or prompt | Its page, changelog |
| New tool with write access | `tools/` page, `safety/` page, and an ADR if it changes the permission model |
| Model or provider change | ADR, agent page, changelog |
| Eval or threshold change | `evaluation/` page |
| New or changed public interface | `api/` page, changelog |

## Audit rules

| Finding | Checked by |
|---|---|
| Agent without linked use case, owner or evaluation | Script |
| Tool with side effects but no permission or approval description | Script finds empty sections; you check that the text answers the question |
| Prompt changed in code without a prompt page update | Script lists candidates from `sources`; you confirm, and look for prompts without a page |
| Agent using a tool that has no `tools/` page | You, by comparing tool registrations in the code with the pages |
| Irreversible action without a documented confirmation step | You: every irreversible action in the code must appear under confirmation on the safety page |
| Agent reading external content without prompt-injection or data-leak consideration | You: every such agent must be covered on the safety page |

## Release checklist items

- Evals run and thresholds met
- Prompt, model and tool versions recorded in the changelog
- Safety page reviewed if permissions changed

## Extra constraints

None beyond the base constraints.
