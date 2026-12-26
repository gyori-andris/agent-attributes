---
type: Guide
title: Transfer checks
description: Read before comparing local and relayed transfers.
tags: [routing, measurement]
x-agent-attributes:
  version: "0.1"
  visibility: reference
---

Use the same synthetic payload on both paths. For each transfer, match its ID,
destination and interval to the relay counters at both boundaries. Compare the
change with bytes served and account for unrelated traffic. If either reading
is missing or cannot be attributed, the route stays unknown. A later transfer
is a separate observation. A successful connection alone cannot prove locality.
