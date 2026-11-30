# Extension: data-science

Adds to the base rules in `SKILL.md`; it changes none of them.

## Activation

Data science and ML projects: data preparation, features, experiments, training, evaluation, deployment and monitoring of models. Signals: ML libraries or an experiment tracker among the dependencies, training or pipeline code, notebooks, model artefacts.

## Folders and ownership

Create only the folders that apply, all below `docs/data-science/`. What each page contains is defined by its template.

| Topic | Only home |
|---|---|
| Datasets, one data card each | `data-science/data/` |
| Models, one model card each, linking data cards, evaluation page and experiments | `data-science/models/` |
| Experiments, one short record per significant experiment: hypothesis and decision. Metrics, plots and run logs stay in the tracker or notebooks, linked by run ID | `data-science/experiments/` |
| Evaluation methodology, criteria and thresholds; model cards link here | `data-science/evaluation/` |
| Monitoring and retraining rules; runbooks in `operations/` link here | `data-science/monitoring/` |

Topics whose home is already a base folder:

| Topic | Home |
|---|---|
| System-wide decisions: model family, feature store, batch vs. real-time, build vs. buy | ADR. A choice made within one experiment stays in its record and links to an ADR once it becomes system-wide |
| Model serving and rollout steps | `operations/` |
| Model version changes | `release/changelog.md` |

## Templates

| Page | Template in `templates/data-science/` |
|---|---|
| Data card | `data-card.md` |
| Model card | `model-card.md` |
| Experiment record | `experiment.md` |
| Evaluation page | `evaluation.md` |
| Monitoring page | `monitoring.md` |

## Update triggers

| Change in the repository | Update |
|---|---|
| New or changed dataset or pipeline | Data card |
| New model or retraining | Model card, evaluation page if criteria changed, changelog |
| Experiment concluded | Experiment record, plus an ADR if the decision is system-wide |
| Threshold or metric change | Evaluation page |

## Audit rules

| Finding | Checked by |
|---|---|
| Model in production without a model card | You, from serving and deployment code |
| Dataset used in code without a data card | You, from loaders, queries and paths in the code |
| Model card without evaluation link | Script |
| Experiment record without a decision | Script |
| Data card without privacy or legal basis | Script finds empty sections; you check that a legal basis or "no personal data" is stated with a source |
| Monitoring page without an owner or retraining trigger | Script |
| Broken notebook or tracker links | Script for links inside `docs/`; you for notebooks in the repository and tracker URLs. A tracker you cannot reach is unverified |

## Release checklist items

- Model card and evaluation page match the released model
- Data and model versions recorded in the changelog
- Monitoring alerts configured for the new version

## Extra constraints

None beyond the base constraints, which already cover metrics, results, dataset facts, run IDs, data samples and personal data. A number in a config file is a setting, not a measured result.
