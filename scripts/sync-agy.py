#!/usr/bin/env python3
"""Generate Antigravity CLI (.agents/) skills and subagents from .claude/.

Single source of truth: edit prompts in .claude/agents/ and .claude/commands/,
then run this script to regenerate .agents/agents/ and .agents/skills/.

Pass --check to verify .agents/ is up to date without modifying files.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLAUDE_AGENTS_DIR = ROOT / ".claude" / "agents"
CLAUDE_COMMANDS_DIR = ROOT / ".claude" / "commands"
AGY_AGENTS_DIR = ROOT / ".agents" / "agents"
AGY_SKILLS_DIR = ROOT / ".agents" / "skills"

AGY_SUBAGENT_TOOLS = (
    "[read_file, edit_file, write_file, run_command, manage_task, search_web]"
)

# Commands whose single argument is an audit slug (<slug>).
SLUG_COMMANDS = {
    "audit-execute",
    "audit-expand",
    "audit-extract-from-logs",
    "audit-find-blindspots",
    "audit-init",
    "audit-validate",
}

# Commands whose single argument is an ecosystem name (<name>).
ECOSYSTEM_COMMANDS = {
    "audit-ecosystem-activate",
    "audit-ecosystem-update",
}

# Exact body replacements for commands with multi-part or free-form $ARGUMENTS.
FREEFORM_ARGUMENTS_REPLACEMENTS: dict[str, list[tuple[str, str]]] = {
    "audit": [
        (
            "the property described in `$ARGUMENTS`",
            "the property described in the user's arguments",
        ),
        (
            "If `$ARGUMENTS` is empty,",
            "If no arguments were provided,",
        ),
        (
            "the one `$ARGUMENTS` names,",
            "the one the user's arguments name,",
        ),
        (
            "If `$ARGUMENTS` gives a repo URL instead,",
            "If the user's arguments give a repo URL instead,",
        ),
        (
            "`$ARGUMENTS` is a free-form description.",
            "The user's arguments are a free-form description.",
        ),
        (
            "(unless `$ARGUMENTS` asks for tests to be audited)",
            "(unless the user's arguments ask for tests to be audited)",
        ),
    ],
    "audit-context": [
        (
            "`$ARGUMENTS` is a directory name under `targets/`, or a repo URL to clone first.",
            "The argument passed to this command is a directory name under `targets/`, or a repo URL to clone first.",
        ),
    ],
    "audit-ecosystem-new": [
        (
            "`$ARGUMENTS` is the name, then optionally repo URLs or a plain description of the system.",
            "The arguments passed to this command are the name, then optionally repo URLs or a plain description of the system.",
        ),
        (
            "If `$ARGUMENTS` gives no URLs and `targets/<name>/` already holds repos,",
            "If the arguments give no URLs and `targets/<name>/` already holds repos,",
        ),
    ],
    "audit-variant-sweep": [
        (
            "`$ARGUMENTS` is `<slug> <issue-file>`:",
            "The arguments passed to this command are `<slug> <issue-file>`:",
        ),
    ],
}


def _unquote_yaml_scalar(raw: str) -> str:
    """Unquote a single-line YAML scalar if quoted."""
    if len(raw) >= 2 and raw[0] == '"' and raw[-1] == '"':
        inner = raw[1:-1]
        return re.sub(r'\\(["\\])', r"\1", inner)
    if len(raw) >= 2 and raw[0] == "'" and raw[-1] == "'":
        return raw[1:-1].replace("''", "'")
    return raw


def parse_frontmatter(text: str, source: Path) -> tuple[dict[str, str], str]:
    """Parse simple key: value YAML frontmatter and return (fields, body)."""
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, flags=re.DOTALL)
    if not match:
        raise ValueError(f"{source}: missing YAML frontmatter")
    raw_meta, body = match.group(1), match.group(2)
    meta: dict[str, str] = {}
    for line in raw_meta.splitlines():
        if not line.strip():
            continue
        if ":" not in line:
            raise ValueError(f"{source}: unsupported frontmatter line: {line!r}")
        key, val = line.split(":", 1)
        meta[key.strip()] = _unquote_yaml_scalar(val.strip())
    return meta, body


_YAML_LITERALS = {"true", "false", "null", "yes", "no", "on", "off", "~"}
_YAML_NUMBER_RE = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$")


def yaml_scalar(value: str) -> str:
    """Emit a single-line YAML scalar safely (double-quoting only if needed)."""
    if not value:
        return '""'
    needs_quote = (
        value != value.strip()
        or "\n" in value
        or "\r" in value
        or value.lower() in _YAML_LITERALS
        or bool(_YAML_NUMBER_RE.match(value))
        or value[0] in "-?:,[]{}#&*!|>'\"%@`"
        or ": " in value
        or " #" in value
        or value.endswith(":")
    )
    if needs_quote:
        escaped = (
            value.replace("\\", "\\\\")
            .replace('"', '\\"')
            .replace("\n", "\\n")
            .replace("\r", "\\r")
        )
        return f'"{escaped}"'
    return value


def convert_agent(source: Path) -> str:
    meta, body = parse_frontmatter(source.read_text(encoding="utf-8"), source)
    name = meta.get("name") or source.stem
    description = meta.get("description")
    if not description:
        raise ValueError(f"{source}: missing description in frontmatter")

    body = body.replace("(using `find` / `Glob`)", "(using `find`)")

    frontmatter = (
        "---\n"
        f"name: {yaml_scalar(name)}\n"
        f"description: {yaml_scalar(description)}\n"
        "subagent: true\n"
        "mainAgent: false\n"
        f"tools: {AGY_SUBAGENT_TOOLS}\n"
        "---\n"
    )
    return frontmatter + body


def convert_command(source: Path) -> str:
    name = source.stem
    meta, body = parse_frontmatter(source.read_text(encoding="utf-8"), source)
    description = meta.get("description")
    if not description:
        raise ValueError(f"{source}: missing description in frontmatter")

    # Rewrite cross-references to other commands from .claude/commands/<c>.md to .agents/skills/<c>/SKILL.md
    body = re.sub(
        r"\.claude/commands/([a-z0-9-]+)\.md",
        r".agents/skills/\1/SKILL.md",
        body,
    )
    body = body.replace(
        "(or `audit-context.md` for a hand-cloned target)",
        "(or `.agents/skills/audit-context/SKILL.md` for a hand-cloned target)",
    )

    # Rewrite Claude-specific tool names to Antigravity equivalents
    body = body.replace("via the Agent tool", "via `invoke_subagent`")
    body = body.replace(
        "You have Read, Grep, and Bash tools available.",
        "You have file-reading and shell tools (`read_file`, `run_command`) available.",
    )

    # Rewrite $ARGUMENTS placeholders for Antigravity skills
    if name in SLUG_COMMANDS:
        body = body.replace("$ARGUMENTS", "<slug>")
    elif name in ECOSYSTEM_COMMANDS:
        body = body.replace("$ARGUMENTS", "<name>")
    elif name in FREEFORM_ARGUMENTS_REPLACEMENTS:
        for old, new in FREEFORM_ARGUMENTS_REPLACEMENTS[name]:
            if old not in body:
                raise ValueError(f"{source}: expected pattern not found: {old!r}")
            body = body.replace(old, new)

    if "$ARGUMENTS" in body:
        raise ValueError(f"{source}: leftover $ARGUMENTS after conversion")
    for forbidden in (".claude/commands/", "via the Agent tool", "Read, Grep, and Bash"):
        if forbidden in body:
            raise ValueError(f"{source}: leftover Claude-specific reference {forbidden!r}")

    frontmatter = (
        "---\n"
        f"name: {yaml_scalar(name)}\n"
        f"description: {yaml_scalar(description)}\n"
        "---\n"
    )
    return frontmatter + body


def build_expected_files() -> dict[Path, str]:
    expected: dict[Path, str] = {}
    for src in sorted(CLAUDE_AGENTS_DIR.glob("*.md")):
        dst = AGY_AGENTS_DIR / src.name
        expected[dst] = convert_agent(src)
    for src in sorted(CLAUDE_COMMANDS_DIR.glob("*.md")):
        dst = AGY_SKILLS_DIR / src.stem / "SKILL.md"
        expected[dst] = convert_command(src)
    return expected


def existing_generated_files() -> set[Path]:
    found: set[Path] = set()
    if AGY_AGENTS_DIR.exists():
        found.update(AGY_AGENTS_DIR.glob("*.md"))
    if AGY_SKILLS_DIR.exists():
        found.update(AGY_SKILLS_DIR.glob("*/SKILL.md"))
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit non-zero if .agents/ is out of sync with .claude/.",
    )
    args = parser.parse_args()

    expected = build_expected_files()
    existing = existing_generated_files()
    stale = sorted(existing - set(expected))

    if args.check:
        problems: list[str] = []
        for path, content in sorted(expected.items()):
            rel = path.relative_to(ROOT)
            if not path.exists():
                problems.append(f"missing: {rel}")
            elif path.read_text(encoding="utf-8") != content:
                problems.append(f"out of sync: {rel}")
        for path in stale:
            problems.append(f"stale: {path.relative_to(ROOT)}")
        if problems:
            for problem in problems:
                print(problem, file=sys.stderr)
            print(
                "Run scripts/sync-agy.py to regenerate .agents/ from .claude/.",
                file=sys.stderr,
            )
            return 1
        print(f"OK: {len(expected)} files in .agents/ are in sync with .claude/.")
        return 0

    for path in stale:
        path.unlink()
        if path.parent != AGY_AGENTS_DIR and not any(path.parent.iterdir()):
            path.parent.rmdir()

    for path, content in sorted(expected.items()):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    print(f"Synced {len(expected)} files to .agents/ from .claude/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
