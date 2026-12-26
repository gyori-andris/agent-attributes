# Agent Attributes — draft 0.1

Agent Attributes adds a single optional mapping, `x-agent-attributes`, to an
[OKF 0.3 concept](https://github.com/open-knowledge-format/open-knowledge-format/blob/dfef2d1572aba0f9a1b7d305f6cf02836b62cce1/SPEC.md).
It describes the first view of one concept for one intended audience. Anyone
with the raw bundle can read the original. Decide who may receive the view
outside this convention.

## Declaration

Use `type`, `title`, `description`, `resource` and `tags` as defined by OKF.
Keep provenance, verification, freshness and supersession in OKF as well.
A concept may also have an independent
[`agent_object` mapping](https://github.com/gyori-andris/everything2agent/blob/5f589c5439ac001a520da1be5706fa791a589427/SPEC.md).
Neither extension requires the other.

The following block belongs inside the frontmatter of a concept whose own
name, path and tags should remain private.

```yaml
x-agent-attributes:
  version: "0.1"
  visibility: shadow
  shadow:
    label: A restricted workload shares the route
    via: gateway
    tags: [routing]
```

The version is a quoted string. Visibility is one of three values. The output
is an allowlist. Each emitted entry includes its visibility.

| Visibility | Other fields in the discovery view |
| --- | --- |
| `reference` | Required OKF `title` and bundle-relative file `path`, optional OKF `description`, OKF `tags` |
| `shadow` | Required `shadow.label` and `shadow.via`, optional `shadow.tags`, flattened into the entry |
| `hidden` | No entry |

Use single-line, nonblank strings for displayed text and tags. Missing tags
produce an empty array. A scalar tag is a single item, including any commas.
Review the path of a reference as carefully as its title. The shadow's label,
handoff address and tags are separate public statements. Never derive them by
truncating private values. Even the number of shadows is visible. Use `hidden`
when existence itself is sensitive.

`via` is a safe contact or object handle for a scoped question. It need not
identify the private subject. When it cannot be resolved uniquely, retain the
question with the caller. A tag, a contact and a link grant no permissions.

## Discovery order

1. Select the trusted source revision and intended audience. Before opening
   concepts, apply every explicit containment restriction to the subject
   across its aliases. Withhold it if the scope is uncertain. Excluding a
   branch excludes its descendants, including shadows. A concept's own
   visibility covers only its entry. Directory proximity, tags and links
   imply no containment policy. Never invent a shadow for a reference.
2. Consider OKF concepts only. Skip unmarked concepts, unsupported extension
   versions, unknown visibility values and hidden entries. The reference
   view includes only `stable` concepts, the OKF default. A replacement must
   qualify independently. Never follow `superseded_by` to bypass this check.
3. Build the allowed fields first. Match a tag by exact, case-sensitive equality
   against the resulting tags. Compute ordering, counts and snippets only from
   published fields. No body text, internal identifier, relationship, source,
   path of a shadow or unrecognized key may enter the view.
4. Present references on demand. Check task relevance and access separately
   before opening one. For a shadow, send the smallest useful question via
   the indicated contact. An empty view means no visible matches.
5. On a change of source revision, audience or task, rebuild the view before
   reusing it. Do not copy wider views into narrower caches, logs or agent
   memories. Check current evidence separately before acting.

Malformed published fields must never trigger a fallback to raw metadata.
The example CLI rejects the run without partial output or source diagnostics
on malformed YAML or invalid required preview fields. Unknown keys are ignored.
Tools editing concepts must preserve unfamiliar fields.

## Navigating instructions

An [`AGENTS.md`](examples/lab/gateway/AGENTS.md) can opt in directly as a
`Guide`. Give it a one-sentence description that says when to open it. For
clients with a fixed format, leave their files untouched and point to them
from an ordinary OKF guide with a relative Markdown link. A guide can point
to `SKILL.md`, `CLAUDE.md` or a test procedure without making each an object.

Native instruction loading and precedence still apply. Keep mandatory rules
in the places each client already reads. Check auto-loaded files, ordinary
`index.md` files, search results and summaries separately. A public guide
must not undo the boundary in its prose or links.

## Compatibility boundary

The [reference tool](scripts/discover.py) projects frontmatter into JSON.
It walks a trusted, stationary local bundle, skips dot paths, symbolic links
and the reserved `index.md` and `log.md`, and limits a header to 64 KiB.
The optional `--only` list narrows the walk to previously approved file
paths. The caller resolves identities and audience restrictions first.
It never expands links, executes instructions or rewrites source files.
It makes no assertions about freshness, trust or access. Validate raw bundles
with the [upstream validator](https://github.com/open-knowledge-format/open-knowledge-format/blob/dfef2d1572aba0f9a1b7d305f6cf02836b62cce1/skills/okf-generate/scripts/validate.py).

For each new OKF release, check the pinned spec above against upstream,
validate the fixture, run the disclosure cases, and verify that removing this
extension leaves the original Agent Object intact. Prefer an equivalent
standard field once it preserves the same behavior. Test old and new readers
before migrating. If the two disagree, withhold the entry until reviewed.
Future OKF versions require a new compatibility check.
