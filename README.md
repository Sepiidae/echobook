# EchoBook

A self-hosted library manager for **ebooks and audiobooks**. Upload your books and audio. EchoBook
extracts the metadata and covers, you review and approve them, and the books are filed as
`repo / author / series / book`. Then read and listen from the web, desktop or phone, with progress
kept in sync and books available offline.

**Why we build it:** read [the EchoBook Manifesto](MANIFESTO.md). In short, EchoBook gives you a great reading experience, a great listening experience, and the two together, wherever your books come from.

This is the umbrella repository: the plan, architecture decisions and deployment files.

| Repository | What |
|---|---|
| [echobook-server](https://github.com/Sepiidae/echobook-server) | REST API (Python, FastAPI) |
| [echobook-web](https://github.com/Sepiidae/echobook-web) | Web client (Python, NiceGUI, Material). The only client that writes |
| [echobook-clients](https://github.com/Sepiidae/echobook-clients) | Desktop and mobile apps (Rust, egui, Material 3). Read-only, with offline cache |

- **Documentation:** <https://sepiidae.github.io/echobook/>: user and admin guides, components, API reference and releases.
- **User guide:** [docs/guide/](docs/guide/README.md): install, set up, upload, read, listen, read along, share and back up.
- **Plan:** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- **Decisions:** [docs/adr/](docs/adr/)

## Deploy

```sh
# Docker Compose (SQLite)
echo "ECHOBOOK_SECRET_KEY=$(openssl rand -hex 32)" > deploy/.env
docker compose -f deploy/docker-compose.yml --env-file deploy/.env up -d

# Kubernetes
helm repo add echobook https://sepiidae.github.io/echobook   # after the first chart release
helm install echobook echobook/echobook
# or from a checkout:
helm install echobook deploy/helm/echobook
```

The server also ships as deb, rpm and MSI packages. See [Installing EchoBook](docs/guide/installing.md) for every option.

## License

MIT. See [LICENSE](LICENSE).
