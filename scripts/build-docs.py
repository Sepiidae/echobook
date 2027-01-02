#!/usr/bin/env python3
"""Assemble the documentation site source in .docs-src/ (then run `mkdocs build --strict`).

Puts together: docs/ of this repository, MANIFESTO.md, the Helm chart README, each component's
README (server, web, clients) and the server's openapi/v1.json with a locally served Redoc.

Components are read-only: each repository is read through the GitHub API at its latest release
tag, or at `main` when it has no release (override with COMPONENT_REF=main). Nothing is checked
out or executed. Redoc comes from the npm package `redoc` (MIT), installed by `npm pack` into a
temporary directory and copied into the site, so the page loads nothing from a CDN.

Environment (all optional): GH_TOKEN (raises API limits), COMPONENT_REF (`latest` or `main`),
REDOC_VERSION, DOCS_OFFLINE=1 (skip all network access; placeholders are written instead).
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / ".docs-src"
ORG = "Sepiidae"
REDOC_VERSION = os.environ.get("REDOC_VERSION", "2.2.0")
REF_MODE = os.environ.get("COMPONENT_REF", "latest")
OFFLINE = os.environ.get("DOCS_OFFLINE") == "1"

COMPONENTS = [
    ("server", "echobook-server", "Server", "The REST API: library, uploads, metadata, storage, users, sharing, backups."),
    ("web", "echobook-web", "Web client", "The website you use to upload, review and manage the library, and to read and listen."),
    ("clients", "echobook-clients", "Desktop and Android apps", "Read, listen and read along on Windows, macOS, Linux and Android, offline too."),
]


def gh(path, raw=False):
    cmd = ["gh", "api", path]
    if raw:
        cmd[2:2] = ["-H", "Accept: application/vnd.github.raw"]
    return subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=120).stdout


def ref_for(repo):
    if REF_MODE == "main":
        return "main"
    try:
        return json.loads(gh(f"repos/{ORG}/{repo}/releases/latest"))["tag_name"]
    except Exception:
        return "main"


def absolutize(text, repo, ref, base=""):
    """Make relative links and images in a fetched README point at GitHub, so strict builds pass."""
    def fix(m):
        bang, label, url = m.group(1), m.group(2), m.group(3)
        if re.match(r"^([a-z][a-z0-9+.-]*:|#|//)", url):
            return m.group(0)
        path = os.path.normpath(os.path.join(base, url.split("#")[0])).lstrip("./")
        frag = "#" + url.split("#", 1)[1] if "#" in url else ""
        host = "raw.githubusercontent.com" if bang else "github.com"
        mid = "" if bang else "/blob"
        return f"{bang}[{label}](https://{host}/{ORG}/{repo}{mid}/{ref}/{path}{frag})"
    return re.sub(r"(!?)\[([^\]]*)\]\(([^)\s]+)\)", fix, text)


def write(rel, text):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "docs", OUT)

    # Manifesto and the Helm chart README live outside docs/; relink pages that point at them.
    write("manifesto.md", (ROOT / "MANIFESTO.md").read_text(encoding="utf-8"))
    chart = (ROOT / "deploy/helm/echobook/README.md").read_text(encoding="utf-8")
    write("deploy/helm.md", absolutize(chart, "echobook", "main", "deploy/helm/echobook"))
    blob = f"https://github.com/{ORG}/echobook/blob/main"
    for f in OUT.rglob("*.md"):
        t = f.read_text(encoding="utf-8")
        n = t.replace("../../MANIFESTO.md", "../manifesto.md")
        n = n.replace("../../deploy/helm/echobook/README.md", "../deploy/helm.md")
        n = n.replace("../../deploy/helm/echobook/values.yaml", f"{blob}/deploy/helm/echobook/values.yaml")
        if n != t:
            f.write_text(n, encoding="utf-8")

    refs = {}
    for slug, repo, title, _ in COMPONENTS:
        ref = ref_for(repo) if not OFFLINE else "main"
        refs[slug] = ref
        try:
            if OFFLINE:
                raise RuntimeError("offline")
            body = absolutize(gh(f"repos/{ORG}/{repo}/contents/README.md?ref={ref}", raw=True), repo, ref)
            body = re.sub(r"\A# .*\n", "", body)  # the page has its own title
        except Exception:
            body = f"The README could not be fetched at build time. Read it on [GitHub](https://github.com/{ORG}/{repo}#readme)."
        write(f"components/{slug}.md", (
            f"# {title}\n\n"
            f"*From the [{repo}](https://github.com/{ORG}/{repo}) README at `{ref}`, "
            f"fetched when this site was built. "
            f"[Releases](https://github.com/{ORG}/{repo}/releases) · "
            f"[AGENTS.md](https://github.com/{ORG}/{repo}/blob/{ref}/AGENTS.md)*\n\n{body}\n"))

    # API reference: the server's OpenAPI document and a local Redoc.
    ref = refs["server"]
    api = OUT / "api"
    api.mkdir()
    try:
        if OFFLINE:
            raise RuntimeError("offline")
        spec = gh(f"repos/{ORG}/echobook-server/contents/openapi/v1.json?ref={ref}", raw=True)
        json.loads(spec)
    except Exception as e:
        print(f"warning: openapi/v1.json not fetched ({e}); API page will say so", file=sys.stderr)
        spec = None
    have_redoc = False
    if spec and not OFFLINE:
        (api / "v1.json").write_text(spec, encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            try:
                subprocess.run(["npm", "pack", f"redoc@{REDOC_VERSION}", "--silent"], cwd=tmp, check=True, capture_output=True, timeout=300)
                subprocess.run(["tar", "-xzf", f"redoc-{REDOC_VERSION}.tgz", "-C", tmp], cwd=tmp, check=True)
                shutil.copy(Path(tmp) / "package/bundles/redoc.standalone.js", api / "redoc.standalone.js")
                shutil.copy(Path(tmp) / "package/LICENSE", api / "REDOC-LICENSE.txt")
                have_redoc = True
            except Exception as e:
                print(f"warning: Redoc not installed ({e})", file=sys.stderr)
    if have_redoc:
        (api / "index.html").write_text(
            '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>EchoBook API reference</title></head><body>'
            '<p style="font-family:sans-serif;margin:.5rem"><a href="../">Back to the documentation</a></p>'
            '<redoc spec-url="v1.json"></redoc>'
            '<script src="redoc.standalone.js"></script></body></html>\n', encoding="utf-8")
        status = f"The API reference is generated from the server's `openapi/v1.json` at `{ref}`. [Open the API reference](api/index.html)."
    else:
        (api / "index.html").write_text('<!doctype html><html lang="en"><title>API reference</title><p>Not available in this build.</p></html>\n', encoding="utf-8")
        status = f"The API reference was not available in this build. Read [openapi/v1.json](https://github.com/{ORG}/echobook-server/blob/{ref}/openapi/v1.json) on GitHub."
    page = (ROOT / "docs/api.md").read_text(encoding="utf-8") if (ROOT / "docs/api.md").exists() else "# API reference\n\n@STATUS@\n"
    write("api.md", page.replace("@STATUS@", status))
    print(f"assembled {OUT} (components: {refs})")


if __name__ == "__main__":
    main()
