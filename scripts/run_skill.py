#!/usr/bin/env python3
"""Python runner and input validator for dvo-nginx-envoy-reverse-proxy."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "133",
  "slug": "dvo-nginx-envoy-reverse-proxy",
  "title": "Nginx and Envoy Reverse Proxy Tuning, HTTP/2, and TLS 1.3",
  "description": "Configures high-performance Nginx and Envoy reverse proxies with TLS 1.3, HTTP/2, upstream keepalive pooling, rate limiting, compression, and security headers.",
  "category": "Cloud, DevOps & Platform",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Proxy Engine",
      "detail": "Nginx (open-source/Plus) or Envoy Proxy version and deployment mode."
    },
    {
      "field": "Upstream Topology",
      "detail": "Backend host/port or Unix socket, protocol (HTTP/1.1, HTTP/2, gRPC, WebSocket)."
    },
    {
      "field": "TLS & Domain Config",
      "detail": "Server names, certificate/key paths, and HSTS/OCSP requirements."
    },
    {
      "field": "Traffic & Abuse Profile",
      "detail": "Max body size, request timeouts, and rate-limit thresholds per IP or route."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Configure Worker, Socket, and Timeout Baselines",
      "actions": [
        "Set worker_processes auto, worker_connections, and keepalive_timeout in Nginx (or listener/cluster circuit breakers in Envoy).",
        "Define explicit client_body_timeout, client_header_timeout, and proxy_read_timeout bounds."
      ]
    },
    {
      "stepTitle": "Tune Upstream Keepalive and Load Balancing",
      "actions": [
        "In Nginx, define an upstream block with keepalive 32+; set proxy_http_version 1.1 and proxy_set_header Connection '' for HTTP.",
        "Configure passive or active healthchecks and retry policies on idempotent methods."
      ]
    },
    {
      "stepTitle": "Harden TLS 1.3, HTTP/2, and Security Headers",
      "actions": [
        "Enable ssl_protocols TLSv1.2 TLSv1.3, strong cipher suites, ssl_session_cache, and OCSP stapling.",
        "Add Strict-Transport-Security, X-Content-Type-Options, Referrer-Policy, and strip Server version tokens."
      ]
    },
    {
      "stepTitle": "Enable Compression, Caching, and Rate Limiting",
      "actions": [
        "Configure gzip/brotli compression for text/JSON/SVG/JS while excluding already-compressed media.",
        "Add limit_req_zone / limit_req (or Envoy local/global rate limit) on auth and expensive API endpoints."
      ]
    },
    {
      "stepTitle": "Test Syntax, TLS Handshake, and Reload Gracefully",
      "actions": [
        "Run nginx -t (or envoy --mode validate) before reloading.",
        "Verify HTTP/2, TLS 1.3, security headers, and upstream keepalive reuse with curl -I --http2 and ss/netstat."
      ]
    }
  ],
  "rules": [
    "Nginx upstream keepalive requires both proxy_http_version 1.1 AND proxy_set_header Connection '' (except on WebSocket routes).",
    "Buffer sizing: set client_max_body_size explicitly (e.g., 10m-50m for uploads) rather than leaving default 1m.",
    "Always set proxy_set_header X-Forwarded-For, X-Forwarded-Proto, and Host so backends generate correct URLs and logs."
  ],
  "pitfalls": [
    "Adding proxy_set_header in a location block without repeating parent server-block headers, which silently drops inherited proxy_set_header directives in Nginx.",
    "Forgetting Upgrade and Connection 'upgrade' headers on WebSocket endpoints.",
    "Enabling gzip on dynamic authenticated responses alongside BREACH-sensitive secrets without care."
  ],
  "checklist": [
    "Validated Nginx or Envoy configuration with TLS 1.3 and HTTP/2",
    "Upstream keepalive pooling and explicit timeout/buffer settings",
    "Rate-limiting rules on sensitive endpoints and security headers",
    "Zero-error config test (nginx -t / envoy --mode validate) and live curl verification"
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
