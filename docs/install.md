# Install and deploy

| Way | For | Where |
|---|---|---|
| Docker Compose | One machine, SQLite | [Installing: Docker Compose](guide/installing.md#docker-compose) |
| Kubernetes (Helm) | A cluster | [Installing: Helm](guide/installing.md#kubernetes-helm) and the [chart settings](deploy/helm.md) |
| Packages (deb, rpm, MSI) | The server as a system service | [Installing: packages](guide/installing.md#packages-deb-rpm-msi) |
| Desktop and Android apps | Each device | [The apps](guide/apps.md) |

## Helm repository

```sh
helm repo add echobook https://sepiidae.github.io/echobook
helm repo update
helm install echobook echobook/echobook
```

This site is published to the same address as the Helm repository. The chart index
(`index.yaml`) is kept there untouched by the documentation build.
