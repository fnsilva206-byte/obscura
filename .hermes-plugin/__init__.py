"""Hermes Agent plugin for Obscura: registers the skills under skills/."""

import os
import re
from pathlib import Path


def _skills_dir() -> str:
    """Find skills/ for a git-clone install (../skills) or a flattened one (./skills)."""
    here = os.path.dirname(os.path.realpath(__file__))
    candidates = (
        os.path.realpath(os.path.join(here, "..", "skills")),
        os.path.realpath(os.path.join(here, "skills")),
    )
    for cand in candidates:
        if os.path.isfile(os.path.join(cand, "obscura", "SKILL.md")):
            return cand
    raise RuntimeError(
        "obscura plugin: cannot find the skills/ tree "
        f"(looked at {candidates}). Reinstall with "
        "`hermes plugins install h4ckf0r0day/obscura`."
    )


def _frontmatter_value(content: str, key: str) -> str:
    """Return a single-line ``key: value`` scalar from SKILL.md frontmatter."""
    match = re.match(r"^---\n([\s\S]*?)\n---\n", content)
    if not match:
        return ""
    for line in match.group(1).splitlines():
        name, sep, value = line.partition(":")
        if sep and name.strip() == key:
            return value.strip().strip("\"'")
    return ""


def register(ctx):
    skills_dir = _skills_dir()
    for name in sorted(os.listdir(skills_dir)):
        skill_md = os.path.join(skills_dir, name, "SKILL.md")
        if os.path.isfile(skill_md):
            with open(skill_md, encoding="utf-8") as f:
                description = _frontmatter_value(f.read(), "description")
            # register_skill needs a pathlib.Path; a str disables the plugin.
            ctx.register_skill(name, Path(skill_md), description=description)
