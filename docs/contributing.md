# Contributing

Every change is tracked by a GitHub issue and made in a pull request that says `Fixes #<n>`.
Each repository has its own rules for people and AI agents in its `AGENTS.md`:

| Repository | Rules |
|---|---|
| echobook (this umbrella repository: plan, chart, guide) | [AGENTS.md](https://github.com/Sepiidae/echobook/blob/main/AGENTS.md) |
| echobook-server | [AGENTS.md](https://github.com/Sepiidae/echobook-server/blob/main/AGENTS.md) |
| echobook-web | [AGENTS.md](https://github.com/Sepiidae/echobook-web/blob/main/AGENTS.md) |
| echobook-clients | [AGENTS.md](https://github.com/Sepiidae/echobook-clients/blob/main/AGENTS.md) |

Design: the [architecture plan](ARCHITECTURE.md) and the decision records (ADRs) in the menu.
Documentation is part of every change: see "Documentation is part of the change" in AGENTS.md.

## Building this site

```sh
pip install -r requirements-docs.txt
python3 scripts/build-docs.py     # assembles .docs-src/ (needs gh and npm; DOCS_OFFLINE=1 skips the network)
mkdocs build --strict             # broken links fail the build
```

It is built and published by the **Documentation** workflow. Component pages come from each
repository's README at its latest release tag (or `main` when it has no release), read through
the GitHub API.

Component repositories can rebuild the site after a release by sending a `component-release`
`repository_dispatch` event to this repository (or by calling the workflow); that needs a token
with write access here, which the maintainer adds as a secret in the component repository. The
site also rebuilds on every push to `main` that touches the docs, and by hand from the Actions tab.
