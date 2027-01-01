# 1. Split into server, web and native-client repositories

Date: 2027-01-01 · Status: accepted

## Context
EchoBook has a Python API, a Python web UI and Rust desktop/mobile apps. They have different
toolchains, release rhythms and scaling needs.

## Decision
Four repositories: `echobook` (plan, ADRs, Helm chart), `echobook-server`, `echobook-web`,
`echobook-clients` (desktop and mobile in one Rust workspace sharing `echobook-core`).
The OpenAPI document published by the server is the only contract between them. `/api/v1` changes
are additive only, and `GET /api/v1/meta` tells clients whether they are compatible.

## Consequences
Each part upgrades independently, and small fixes ship small. Cross-repo features need one linked
issue per repo. API breaking changes need a new API version.
