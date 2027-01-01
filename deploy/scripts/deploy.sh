#!/usr/bin/env bash
# Deploy (or upgrade) EchoBook with Helm.
#
#   deploy.sh [--server TAG] [--web TAG]
#
# A component without --TAG keeps the tag it is running now (or "edge" on a first install), so
# a server release doesn't change the web client and vice versa.
#
# Environment:
#   KUBECONFIG    cluster credentials (GitHub: the 'home' environment's namespace-scoped deployer)
#   DEPLOY_HOST   public hostname, e.g. echobook.example.com (kept out of the repository)
#   NAMESPACE     default echobook (must already exist: the deployer can't create namespaces)
#   RELEASE       default echobook
#   VALUES        default deploy/environments/homelab.yaml
set -euo pipefail

here="$(cd "$(dirname "$0")/../.." && pwd)"
namespace="${NAMESPACE:-echobook}"
release="${RELEASE:-echobook}"
values="${VALUES:-$here/deploy/environments/homelab.yaml}"
server_tag="" web_tag=""
while [ $# -gt 0 ]; do
  case "$1" in
    --server) server_tag="$2"; shift 2 ;;
    --web) web_tag="$2"; shift 2 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done
: "${DEPLOY_HOST:?set DEPLOY_HOST to the public hostname}"

current_tag() {
  helm get values "$release" -n "$namespace" -o json 2>/dev/null \
    | python3 -c "import json,sys; v=json.load(sys.stdin) or {}; print((v.get('$1') or {}).get('image',{}).get('tag',''))" \
    2>/dev/null || true
}
server_tag="${server_tag:-$(current_tag server)}"; server_tag="${server_tag:-edge}"
web_tag="${web_tag:-$(current_tag web)}"; web_tag="${web_tag:-edge}"

overrides="$(mktemp)"; trap 'rm -f "$overrides"' EXIT
pull() { [ "$1" = edge ] && echo Always || echo IfNotPresent; }
cat > "$overrides" <<YAML
server:
  image: { tag: "$server_tag", pullPolicy: $(pull "$server_tag") }
web:
  image: { tag: "$web_tag", pullPolicy: $(pull "$web_tag") }
ingress:
  host: "$DEPLOY_HOST"
  tls:
    - hosts: ["$DEPLOY_HOST"]
      secretName: ${release}-tls
YAML

echo "deploying server=$server_tag web=$web_tag to namespace $namespace"
helm upgrade --install "$release" "$here/deploy/helm/echobook" \
  --namespace "$namespace" -f "$values" -f "$overrides" \
  --atomic --wait --timeout 10m
kubectl -n "$namespace" rollout status deploy/"$release"-server --timeout 5m
kubectl -n "$namespace" rollout status deploy/"$release"-web --timeout 5m
echo "deployed server=$server_tag web=$web_tag"
