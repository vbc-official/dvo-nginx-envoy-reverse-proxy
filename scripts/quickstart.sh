#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="133"
SKILL_SLUG="dvo-nginx-envoy-reverse-proxy"
REPO_URL="https://github.com/vbc-official/dvo-nginx-envoy-reverse-proxy.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Proxy Engine" "Nginx (open-source/Plus) or Envoy Proxy version and deployment mode."
  printf '  - %s: %s\n' "Upstream Topology" "Backend host/port or Unix socket, protocol (HTTP/1.1, HTTP/2, gRPC, WebSocket)."
  printf '  - %s: %s\n' "TLS & Domain Config" "Server names, certificate/key paths, and HSTS/OCSP requirements."
  printf '  - %s: %s\n' "Traffic & Abuse Profile" "Max body size, request timeouts, and rate-limit thresholds per IP or route."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Validated Nginx or Envoy configuration with TLS 1.3 and HTTP/2"
  printf '%s\n' "2. [ ] Upstream keepalive pooling and explicit timeout/buffer settings"
  printf '%s\n' "3. [ ] Rate-limiting rules on sensitive endpoints and security headers"
  printf '%s\n' "4. [ ] Zero-error config test (nginx -t / envoy --mode validate) and live curl verification"
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
