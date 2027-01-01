# Instructions for AI agents (Claude Code, Codex, Copilot, Cursor and others)

This is the **EchoBook umbrella repository**: the architecture plan (`docs/ARCHITECTURE.md`),
architecture decision records (`docs/adr/`), the Helm chart (`deploy/helm/echobook`) and the
Docker Compose file (`deploy/docker-compose.yml`). Repository: <https://github.com/Sepiidae/echobook>.
Use the `gh` CLI. `CLAUDE.md` points here.

The code lives in three other repositories. Each has its own AGENTS.md:
[echobook-server](https://github.com/Sepiidae/echobook-server) (Python API),
[echobook-web](https://github.com/Sepiidae/echobook-web) (Python web client, the only one that writes),
[echobook-clients](https://github.com/Sepiidae/echobook-clients) (Rust desktop and mobile, read-only).

## Track every change with a GitHub issue

1. Find or create the issue: `gh issue list -R Sepiidae/echobook --state open --search "<keywords>"`, else
   `gh issue create -R Sepiidae/echobook --title "<what will change>" --label <bug|enhancement|documentation> --body "<what, why, acceptance criteria>"`.
   Cross-repository epics live here, with one linked issue per affected repository.
2. Comment on the issue with decisions and test results. Put `Fixes #<n>` / `Refs #<n>` in every
   commit and PR.

## Rules

- **Plan changes go through an ADR.** Any change to a boundary in `docs/ARCHITECTURE.md` (what talks
  to what, the API contract, the database support matrix, where feature gates live, licensing) needs
  a new numbered ADR in `docs/adr/`, and then the plan is updated to match.
- **Helm chart:** `helm lint deploy/helm/echobook` and `helm template` must pass. Bump `version` in
  `Chart.yaml` for every chart change, and `appVersion` when it should deploy new server/web images.
  Keep the rule that more than one server replica needs an external database.
- **Use the cluster's defaults.** Shared values files (e.g. `deploy/environments/homelab.yaml`) must not
  name an ingress class, a storage class, or controller-specific annotations (nginx or Traefik).
  Clusters differ: leave those unset so the cluster's default IngressClass and StorageClass apply, and
  pass anything cluster-specific (hostname, cert-manager issuer) from the deploy environment. CI checks this.
- Never commit real hostnames, secrets or anyone's data in values files or examples.

## Git, CI and releases

- `main` is protected. Work on a branch and open a PR. Merge when the **CI passed** check is green.
- A merged change to `Chart.yaml`'s `version` publishes the chart to
  `https://sepiidae.github.io/echobook/charts`. Ask the user before bumping it.
