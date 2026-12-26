---
type: Agent Object
title: Synthetic tenant Amber
description: Private fixture description for canary-tenant.
resource: example://lab/amber
tags: [canary-tag]
agent_object:
  version: "0.2"
  id: amber
  related:
    - ../gateway/OBJECT.md
x-agent-attributes:
  version: "0.1"
  visibility: shadow
  shadow:
    label: A restricted workload shares the route
    via: gateway
    tags: [routing]
---

This fictional tenant owns the workload. Its private body marker is
canary-body. Ask the [gateway](../gateway/OBJECT.md) for shared path evidence.
