# Agent Attributes

**Let an agent discover what matters before it loads the details.**

An agent investigating a slow download needs to find the gateway, the
measurement procedure and the fact that another workload shares the route.
It can do useful work without learning who owns that workload or where its
files live.

Agent Attributes is a small, optional extension to
[Open Knowledge Format 0.3](https://github.com/open-knowledge-format/open-knowledge-format/blob/dfef2d1572aba0f9a1b7d305f6cf02836b62cce1/SPEC.md).
It works with an ordinary guide, a runbook or an
[Agent Object](https://github.com/gyori-andris/everything2agent).
The convention is text. The Python example is optional.

| Question | Where the answer lives |
| --- | --- |
| What do we know, where did it come from and when was it checked? | OKF |
| Who keeps responsibility for the question? | Agent Objects |
| What should appear in discovery, and what should I open next? | Agent Attributes |

## One file, two independent conventions

```markdown
---
type: Agent Object
title: Edge gateway
description: Ask the gateway which path served a transfer and what evidence is missing.
resource: example://lab/gateway
tags: [routing, delivery]
agent_object:
  version: "0.2"
  id: gateway
x-agent-attributes:
  version: "0.1"
  visibility: reference
---

The gateway represents the shared delivery path.
```

A `reference` publishes a pointer. A `shadow` publishes a separately
written hint. A `hidden` entry publishes nothing. An unmarked document
stays out of the discovery view.

For example, the [synthetic tenant](examples/lab/tenant/OBJECT.md) publishes
only the following details through the discovery tool.

```json
{
  "visibility": "shadow",
  "label": "A restricted workload shares the route",
  "via": "gateway",
  "tags": ["routing"]
}
```

## Try it

From the repository root with Python 3.10 or later, run

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/discover.py examples/lab --tag routing
.venv/bin/python scripts/discover.py examples/lab --tag canary-tag
.venv/bin/python -m unittest discover -s tests -v
```

The first query returns the [gateway](examples/lab/gateway/OBJECT.md),
[transfer checks](examples/lab/gateway/AGENTS.md) and the shadow above.
The second returns `[]` even though the source contains that private tag.
Omit `--tag` to see the full published view. For a narrower task, have the
trusted caller supply the approved files before discovery.

```sh
.venv/bin/python scripts/discover.py examples/lab --only gateway/OBJECT.md gateway/AGENTS.md
```

`--only` accepts one list of bundle-relative file names. Repeating the option
is an error. Directories select no children.
An empty list selects nothing. Omitting the option scans the whole bundle.
Apply audience and alias rules first. A hidden document does not hide its
neighbors. Tags narrow the published results after projection.

**Use a trusted process to generate the view.** Give the agent the JSON and
only the files appropriate to its task. Generic OKF readers, Git, search
tools and agent clients with direct file access can still see the source.
This convention controls discovery. It cannot enforce confidentiality.

## Improve it with experience

Start with the [two replayable cases](evals/cases). When an agent misses a
guide, sees too much, or drops a question between owners, shrink the incident
to a synthetic example and [replay it across both projects](evals/README.md).
Keep a rule only when the comparison supports it.

[Draft 0.1 specification](SPEC.md) · [Example bundle](examples/lab) · [MIT license](LICENSE)
