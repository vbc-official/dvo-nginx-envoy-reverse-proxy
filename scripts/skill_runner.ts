import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
