---
type: Agent Object
title: Edge gateway
description: Ask the gateway which path served a transfer and what evidence is missing.
resource: example://lab/gateway
tags: [routing, delivery]
agent_object:
  version: "0.2"
  id: gateway
  context:
    - ./AGENTS.md
x-agent-attributes:
  version: "0.1"
  visibility: reference
---

The gateway represents the shared delivery path. It can compare local and
relayed transfers without inspecting a tenant's content. It remains responsible
for explaining the route when a measurement is missing. Return the smallest
unresolved question to the caller.

Read the [transfer checks](./AGENTS.md) for a measurement request.
