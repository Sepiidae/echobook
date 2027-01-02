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

## Documentation is part of the change

A feature, setting or behaviour change is not done until people can learn how to use it. Every PR
that changes what users, admins or app users see or do must include, in the same PR (or a linked PR
merged before release):

- **User documentation**: how to do the task, in plain language, in the user guide
  ([Sepiidae/echobook `docs/guide/`](https://github.com/Sepiidae/echobook/tree/main/docs/guide)).
  Write for readers, not developers: steps, what they will see, what to do when it goes wrong.
- **Admin documentation**: how to enable, configure, secure, back up and troubleshoot it
  (settings, environment variables, permissions, defaults, limits), in the admin pages of the guide.
- **App documentation**: help where the feature is used: clear labels, a short description or
  help text on the screen, helpful empty states and error messages, and a link to the guide page.
- **Accessibility notes** when the feature affects reading, listening, contrast, text size or
  keyboard/screen-reader use (`docs/guide/accessibility.md`).

Keep "Available now" and "Coming soon" in the README and guide accurate: move items when they
merge and release. A PR without the documentation it needs gets the `docs` follow-up done before
the next release; list any gap under **Known issues** in the release notes. Reviewers (people and
bots) check this like they check tests.

This repository holds the user and admin guide for every component. Changes here must keep
`docs/guide/` in step with what has been released, and each component's release notes link to it.

## Git, CI and releases

- `main` is protected. Work on a branch and open a PR. Merge when the **CI passed** check is green.
- A merged change to `Chart.yaml`'s `version` publishes the chart to
  `https://sepiidae.github.io/echobook` and tags it `echobook-<version>`. Ask the user before
  bumping it. See **Releases** below.

## Releases

These rules bind everyone who makes a release: people, Claude and other bots. Each component
repository's AGENTS.md has the same rules for its own releases.

**Labels.** Every PR carries exactly one release-notes label: `feature`, `bug`, `security`,
`dependencies`, `docs` or `chore`. The **PR label** workflow adds one from the branch name or
title or from the issue the PR fixes, and fails when it can't decide: then add it
(`gh pr edit <n> --add-label docs`). `.github/release.yml` maps the labels to the notes' sections.

**Release notes** (every component release and every chart release) are detailed, in these
sections and this order: Compatibility, Features, Bug fixes, Security, Other changes, Known issues,
Issues closed. Each merged PR is one plain-language line with its PR and issue links
(`- Optional DLNA support on the host network (#33; fixes #32)`); nothing is left out, and
dependency bumps, docs and chore PRs are grouped under Other changes. The notes are built from the
PRs merged between the previous tag and the new one by `scripts/release-notes.py` (the same script
in all four repositories; `gh api` only), then edited for clarity. Compatibility states the API
version, and for the web client and apps the minimum server version (`.github/release-notes.json`).
No @-mentions, secrets, hostnames or personal data.

**Chart releases.** Draft the notes with
`GH_REPO=Sepiidae/echobook scripts/release-notes.py --tag-prefix echobook- --tag echobook-<version> --head main`,
edit them and commit them as `docs/releases/echobook-<version>.md` in the PR that bumps
`Chart.yaml`. Check that CI passed on `main` as a separate step after merging. The Release chart
workflow replaces chart-releaser's one-line body with that file (or with the raw draft if there is
none).

### Platform releases: versions tested together

A **platform release** (`<year>.<month>.<n>`, e.g. 2027.01.4) names the server, web, desktop,
Android and Helm chart versions that were tested together. `docs/releases/COMPATIBILITY.md` lists
them all, newest last; `docs/releases/<platform>.md` has the combined notes of each.

1. **Which versions:** the latest release of each component (the clients may be "unreleased": a CI
   debug build of a named commit on `main`), and the chart version that deploys them.
2. **Tested together how:** each version's CI passed on its tagged commit (check with
   `gh run list -R Sepiidae/<repo> -w ci.yml ...` as a separate step, never assumed); the server and
   web releases were deployed with that chart to the maintainer's home cluster by
   `deploy-home.yml` and its check passed; and the desktop and Android builds were signed in to
   that server and used to read, listen and sync progress. Write down anything that failed under
   the component's Known issues.
3. **Combined notes:** run the **Platform release notes** workflow (Actions, inputs: platform,
   server, web, clients, chart) or locally
   `scripts/platform-release.py --platform <p> --server <v> --web <v> --clients <v|main|sha> --chart <v> --write`.
   It adds the row to `COMPATIBILITY.md` and writes `docs/releases/<platform>.md`: a table of the
   versions and how they were tested, then each component's notes (Compatibility, Features, Bug
   fixes, Security, Other changes, Known issues, Issues closed) since the previous platform
   release, with links qualified by repository. Edit it for clarity, open a PR, merge when CI
   passes.
4. Neither the script nor the workflow tags or publishes anything. Ask the maintainer before any
   tag or release.
