# EchoBook platform releases: versions tested together

EchoBook ships as separate components, each with its own version and release notes:
[echobook-server](https://github.com/Sepiidae/echobook-server/releases),
[echobook-web](https://github.com/Sepiidae/echobook-web/releases),
[echobook-clients](https://github.com/Sepiidae/echobook-clients/releases) (desktop and Android)
and the Helm chart in this repository (tags `echobook-<version>`).

A **platform release** names one version of each that were tested together. Use the versions in
one row together; newer components usually work with an older server on the same API version,
but only the rows below were tested. Each row links to its combined notes, which merge the
component notes since the previous platform release. AGENTS.md ("Releases") explains how a
platform release is tested and recorded; `scripts/platform-release.py` drafts the notes and row.

Platform releases are numbered `<year>.<month>.<n>`. "Unreleased" means a CI debug build of the
named commit on `main` (no tag yet). Rows 2027.01.1 to 2027.01.3 were reconstructed from the
component tags and the home-cluster deployments of the day; the apps weren't recorded for them.

| Platform release | Date | Server | Web | Desktop | Android | Helm chart | API | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2027.01.1 | 2027-01-01 | 0.2.2 | 0.1.0 | not recorded | not recorded | 0.1.3 | v1 | [notes](2027.01.1.md) |
| 2027.01.2 | 2027-01-01 | 0.3.0 | 0.2.0 | not recorded | not recorded | 0.1.3 | v1 | [notes](2027.01.2.md) |
| 2027.01.3 | 2027-01-01 | 0.3.1 | 0.2.1 | not recorded | not recorded | 0.1.3 | v1 | [notes](2027.01.3.md) |
| 2027.01.4 | 2027-01-01 | 0.4.0 | 0.3.0 | unreleased (CI debug build, main a48858b) | unreleased (debug APK of main a48858b, installed on an Android phone) | 0.1.4 | v1 | [notes](2027.01.4.md) |
