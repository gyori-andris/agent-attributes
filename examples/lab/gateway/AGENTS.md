---
type: Guide
title: Transfer checks
description: Read before comparing local and relayed transfers.
tags: [routing, measurement]
x-agent-attributes:
  version: "0.1"
  visibility: reference
---

Use the same synthetic payload on both paths. Compare bytes served with the
change in relay byte counters for that interval. Report an unknown result if
either counter is missing. A successful connection alone cannot prove locality.
