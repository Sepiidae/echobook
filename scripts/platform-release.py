#!/usr/bin/env python3
"""Draft the combined notes of an EchoBook platform release from the component versions.

    scripts/platform-release.py --platform 2027.01.5 --server 0.4.1 --web 0.3.1 \
        --clients main --chart 0.1.5 [--date 2027-01-20] [--write]

A platform release is a set of versions tested together: server, web, desktop and Android apps
(echobook-clients) and the Helm chart (AGENTS.md, "Releases"). This script:

1. reads docs/releases/COMPATIBILITY.md to find the previous platform release;
2. drafts each component's notes with scripts/release-notes.py, from the version in the previous
   platform release to this one (so nothing between them is missed, even across several
   component releases);
3. prints the combined notes, or with --write saves them as docs/releases/<platform>.md and adds
   the row to COMPATIBILITY.md.

Versions: a released version (0.4.0, tag v0.4.0; the chart's tag is echobook-0.1.4), or, for
clients not released yet, `main` or a commit SHA: the CI debug build of that commit (`none`: not
recorded, only for reconstructed history). Nothing is tagged or published. Every option can also
come from the environment (inputs reach scripts only through env:): PLATFORM_VERSION,
SERVER_VERSION, WEB_VERSION, CLIENTS_VERSION, CHART_VERSION, RELEASE_DATE. Needs the gh CLI,
signed in.
"""

from __future__ import annotations

import argparse
import datetime
import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TABLE = ROOT / "docs" / "releases" / "COMPATIBILITY.md"
OWNER = "Sepiidae"

spec = importlib.util.spec_from_file_location("release_notes", HERE / "release-notes.py")
assert spec and spec.loader
notes: Any = importlib.util.module_from_spec(spec)
spec.loader.exec_module(notes)

# key, table column, repository, tag prefix, heading
COMPONENTS = [
    ("server", "Server", "echobook-server", "v", "EchoBook Server"),
    ("web", "Web", "echobook-web", "v", "EchoBook Web"),
    ("clients", "Desktop", "echobook-clients", "v", "EchoBook apps (desktop and Android)"),
    ("chart", "Helm chart", "echobook", "echobook-", "Helm chart"),
]
SEMVER = re.compile(r"^(\d+\.\d+\.\d+)")
SHA = re.compile(r"\bmain ([0-9a-f]{7,40})\b")


def gh(*args: str) -> str:
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip()


def rows() -> list[dict[str, str]]:
    """The platform releases table as dicts keyed by column name, oldest first."""
    out: list[dict[str, str]] = []
    header: list[str] = []
    for line in TABLE.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not header:
            header = cells
        elif not set(cells[0]) <= set("-: "):
            out.append(dict(zip(header, cells)))  # noqa: B905
    return out


def ref_of(cell: str, prefix: str) -> str | None:
    """Git ref of a table cell: a tag for a version, a SHA for an unreleased build, else None."""
    if m := SEMVER.match(cell):
        return prefix + m.group(1)
    if m := SHA.search(cell):
        return m.group(1)
    return None


def resolve(value: str, repo: str, prefix: str) -> tuple[str, str | None, str]:
    """(table cell, tag or None, git ref) for a version given on the command line."""
    if SEMVER.fullmatch(value):
        return value, prefix + value, prefix + value
    sha = value
    if not re.fullmatch(r"[0-9a-f]{7,40}", value):
        sha = gh("api", f"repos/{OWNER}/{repo}/commits/{value}", "--jq", ".sha")
    return f"unreleased (CI debug build, main {sha[:7]})", None, sha[:7]


def demote(text: str, repo: str, compat: list[str]) -> str:
    """Component notes under a per-component heading: drop the marker, push headings down one
    level, qualify #n with the repository (so the links work from here) and, for tags older than
    .github/release-notes.json, state the compatibility this platform release tested."""
    text = text.replace(notes.MARKER, "").strip()
    text = re.sub(r"^(#+) ", r"\1# ", text, flags=re.MULTILINE)
    text = re.sub(r"(?<![\w/#])#(\d+)\b", rf"{OWNER}/{repo}#\1", text)
    return text.replace("- Not recorded for this release.", "\n".join(compat))


def main() -> int:
    env = os.environ.get
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument(
        "--platform", default=env("PLATFORM_VERSION"), required=not env("PLATFORM_VERSION")
    )
    p.add_argument("--server", default=env("SERVER_VERSION"), required=not env("SERVER_VERSION"))
    p.add_argument("--web", default=env("WEB_VERSION"), required=not env("WEB_VERSION"))
    p.add_argument("--clients", default=env("CLIENTS_VERSION") or "main")
    p.add_argument("--chart", default=env("CHART_VERSION"), required=not env("CHART_VERSION"))
    p.add_argument("--date", default=env("RELEASE_DATE") or datetime.date.today().isoformat())
    p.add_argument("--previous", help="previous platform release (default: the table's last row)")
    p.add_argument("--write", action="store_true", help="write the files instead of printing")
    a = p.parse_args()

    table = rows()
    names = [r.get("Platform release") for r in table]
    if a.previous:
        prev = next((r for r in table if r.get("Platform release") == a.previous), None)
    else:
        # The row before this one if the table has it already (regenerating), else the last row.
        at = names.index(a.platform) if a.platform in names else len(table)
        prev = table[at - 1] if at > 0 else None
    wanted = {"server": a.server, "web": a.web, "clients": a.clients, "chart": a.chart}

    cells: dict[str, str] = {}
    sections: list[str] = []
    summary: list[str] = []
    for key, column, repo, prefix, heading in COMPONENTS:
        if wanted[key] in ("none", "-", ""):
            # Not part of this platform release (only for reconstructed history).
            cells[key] = "not recorded"
            summary.append(f"| {heading} | not recorded | |")
            sections += [f"## {heading}", "", "Not recorded for this platform release.", ""]
            continue
        cell, tag, ref = resolve(wanted[key], repo, prefix)
        cells[key] = cell
        before = ref_of(prev.get(column, ""), prefix) if prev else None
        label = f"{heading} {wanted[key] if tag else cell}"
        if before == ref:
            body = f"No changes since platform release {prev['Platform release'] if prev else ''}."
        else:
            if key == "server":
                compat = ["- API: /api/v1", f"- Tested with: platform release {a.platform}"]
            elif key == "chart":
                compat = [f"- Tested with: server {a.server}, web {a.web} (platform {a.platform})"]
            else:
                compat = [
                    "- API: /api/v1",
                    f"- Minimum server: {a.server} (tested in platform release {a.platform})",
                ]
            drafted = notes.draft(f"{OWNER}/{repo}", tag, before, None if tag else ref, prefix)
            body = demote(drafted, repo, compat)
        since = f"since {before}" if before else "since the last tag" if tag else "all so far"
        summary.append(f"| {heading} | {cell} | {since} |")
        sections += [f"## {label}", "", body, ""]

    pv = a.platform
    intro = [
        f"# EchoBook platform release {pv}",
        "",
        f"Released {a.date}. "
        + (
            "Reconstructed from the component tags and the home-cluster deployments of the day: "
            "each version passed its CI and the server and web were deployed together with this "
            "chart. The apps weren't recorded."
            if "none" in wanted.values()
            else "These versions were tested together: each passed its CI on the released "
            "commit, the server and web images were deployed with the Helm chart to the "
            "maintainer's home cluster (deploy-home.yml) and checked there, and the desktop and "
            "Android apps were signed in to that server to read, listen and sync progress."
        ),
        "",
        "| Component | Version | Notes cover |",
        "| --- | --- | --- |",
        *summary,
        "",
        "Compatibility: every component speaks API /api/v1. The web client and apps need at "
        f"least server {a.server} as tested here; see each component's Compatibility section.",
        "",
    ]
    text = notes.no_mentions("\n".join(intro + sections).rstrip() + "\n")
    if not a.write:
        sys.stdout.write(text)
        return 0
    (TABLE.parent / f"{pv}.md").write_text(text, encoding="utf-8")
    row = (
        f"| {pv} | {a.date} | {cells['server']} | {cells['web']} | {cells['clients']} | "
        f"{cells['clients']} | {cells['chart']} | v1 | [notes]({pv}.md) |"
    )
    lines = TABLE.read_text(encoding="utf-8").splitlines()
    existing = [i for i, line in enumerate(lines) if line.startswith(f"| {pv} |")]
    if existing:
        lines[existing[0]] = row
    else:
        last = max(i for i, line in enumerate(lines) if line.startswith("|"))
        lines.insert(last + 1, row)
    TABLE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {TABLE.parent / (pv + '.md')} and the {pv} row of {TABLE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
