"""Project opt-in Agent Attributes into a small JSON view for one audience."""

import argparse
import json
import os
from pathlib import Path
import sys
import warnings

from ruamel.yaml import YAML


def frontmatter(stream):
    """Stop at the closing fence. Never parse Markdown content or follow links."""
    limit = 64 * 1024
    first = stream.readline(limit + 1)
    if first.rstrip(b"\r\n") != b"---":
        return {}
    block = bytearray()
    while line := stream.readline(limit - len(block) + 1):
        if line.rstrip(b"\r\n") == b"---":
            with warnings.catch_warnings():
                warnings.simplefilter("error")
                data = YAML(typ="safe", pure=True).load(block.decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError
            return data
        block.extend(line)
        if len(block) > limit:
            break
    raise ValueError


def string(value):
    if not isinstance(value, str) or not value.strip() or value.splitlines() != [value]:
        raise ValueError
    return value


def optional(source, key, default=None):
    value = source.get(key)
    return default if value in (None, "", []) else value


def tags(source):
    values = optional(source, "tags", [])
    if isinstance(values, str):
        values = [values]
    if not isinstance(values, list):
        raise ValueError
    return [string(tag) for tag in values]


def project(data, path):
    attrs = data.get("x-agent-attributes")
    if not isinstance(attrs, dict) or attrs.get("version") != "0.1":
        return None
    if optional(data, "type") is None or optional(data, "status", "stable") != "stable":
        return None
    string(data["type"])
    visibility = attrs.get("visibility")
    if visibility == "reference":
        entry = {
            "visibility": "reference",
            "title": string(data.get("title")),
            "path": string(path),
            "tags": tags(data),
        }
        if optional(data, "description") is not None:
            entry["description"] = string(data["description"])
        return entry
    if visibility == "shadow":
        preview = attrs.get("shadow")
        if not isinstance(preview, dict):
            raise ValueError
        return {
            "visibility": "shadow",
            "label": string(preview.get("label")),
            "via": string(preview.get("via")),
            "tags": tags(preview),
        }
    return None


def raise_error(error):
    raise error


def discover(root, tag=None):
    if root.is_symlink() or not root.is_dir():
        raise ValueError
    entries = []
    for directory, dirs, files in os.walk(root, onerror=raise_error):
        dirs[:] = [name for name in dirs if not name.startswith(".")]
        for name in files:
            if (
                name.startswith(".")
                or not name.endswith(".md")
                or name in {"index.md", "log.md"}
            ):
                continue
            path = Path(directory) / name
            if path.is_symlink() or not path.is_file():
                continue
            with path.open("rb") as stream:
                entry = project(frontmatter(stream), path.relative_to(root).as_posix())
            # Both selection and ordering must depend only on published fields.
            if entry is not None and (tag is None or tag in entry["tags"]):
                entries.append(entry)
    return sorted(entries, key=lambda item: json.dumps(item, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--tag", help="exact match on a published tag")
    args = parser.parse_args()
    try:
        entries = discover(args.bundle, args.tag)
    except Exception:
        # Parser diagnostics may contain private paths or snippets.
        sys.exit("Discovery failed. Check the source bundle privately.")
    print(json.dumps(entries, indent=2))


if __name__ == "__main__":
    main()
