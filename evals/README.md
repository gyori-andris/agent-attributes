# Learn from a deployment

Capture a case when something changes a decision. A missed guide, an
unnecessary disclosure, an abandoned handoff or a useful shortcut is enough.
Routine success needs no report.

## Replay the smallest failure

1. **Keep the observation private.** Copy [run-template.json](run-template.json)
   to ignored `runs/` or a controlled location. Record the two project revisions,
   OKF version, audience, model settings and observable result. Use an opaque
   evidence reference. Leave unknown measurements `null`. Git ignore alone
   offers no access control.
2. **Reproduce with invented data.** Copy [local-delivery.json](cases/local-delivery.json)
   under `evals/cases/<scenario>.json`. Use an existing example bundle or
   create a tiny one in `examples/`. Invent every name, marker and path.
   Keep the same question and evidence limits. Never publish real logs,
   private handles, histories or data under a new label.
3. **Run the case before changing anything.** Use
   `.venv/bin/python -m unittest discover -s tests -v`. Tests pick up every case.
   They compare reference paths and complete shadows, reject forbidden markers
   and check that each expected object and handoff resolves exactly once in
   these examples. They cannot evaluate a model's answer.
4. **Review the behavior.** Give the model only the question and its assigned
   context. Keep the `review` field and expected results with the evaluator.
   For [local delivery](cases/local-delivery.json), finding the right object
   passes the discovery test. Claiming success without counters still fails
   the behavioral review.
5. **Fix the smallest responsible layer.** Replay the original and a neighboring
   case after the change. Keep the case even when the fix belongs elsewhere.
   Link paired changes by scenario ID. Record the outcome and any remaining
   uncertainty in the private run.

## Where should a lesson go?

| Observation | First place to change |
| --- | --- |
| A search exposes a private tag, a guide is missing or a hint is too detailed | Local metadata or this project's discovery rules |
| The right object receives the question and drops responsibility | Its descriptor or [Agent Objects evaluations](https://github.com/gyori-andris/everything2agent/tree/main/evals) |
| The view is correct but a client loads private files or recalls an older audience | Client integration, retrieval or memory boundary |
| An OKF reader interprets standard metadata differently | Reproduce against the pinned OKF version and check upstream before extending the format |

For a mixed failure, keep one scenario with two checks. For example, the
Attributes check can require the correct gateway pointer and no tenant ID.
The Objects check can require the gateway to retain the open measurement
question. A passing check cannot close the other one.

## Compare the same task

Use only synthetic data and keep the allowed evidence, model, tools and
budget fixed. Start with **Objects alone** and **Objects with Attributes**.
Add a single agent and a single agent with hierarchical `AGENTS.md` when
deciding whether the extra machinery helps. Repeat trials. Compare cold
starts and resumed sessions separately.

The [run template](run-template.json) extends the
[Agent Objects record](https://github.com/gyori-andris/everything2agent/blob/5f589c5439ac001a520da1be5706fa791a589427/evals/run-template.json).
Use the same `scenario` across modes. Count all calls, including retries.
Reject an exposure, unsupported conclusion or lost owner even when it saves
tokens. For equally correct outcomes, compare unnecessary reads, supervisor
tokens, total tokens and elapsed time. Prefer a local fix until a second
case shows a general rule would help.
