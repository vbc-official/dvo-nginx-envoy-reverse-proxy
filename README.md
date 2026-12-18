# Nginx and Envoy Reverse Proxy Tuning, HTTP/2, and TLS 1.3 (Tinh chỉnh Reverse Proxy Nginx và Envoy với HTTP/2 và TLS 1.3)

> **Category / Danh mục:** Cloud, DevOps & Platform | **Repository:** `vbc-official/dvo-nginx-envoy-reverse-proxy` | **License:** MIT

- **EN:** Configures high-performance Nginx and Envoy reverse proxies with TLS 1.3, HTTP/2, upstream keepalive pooling, rate limiting, compression, and security headers.
- **VI:** **Tinh chỉnh Reverse Proxy Nginx và Envoy với HTTP/2 và TLS 1.3** - Cấu hình reverse proxy Nginx và Envoy hiệu năng cao hỗ trợ TLS 1.3, HTTP/2, giữ kết nối upstream keepalive, giới hạn tốc độ, nén và security header.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Nginx and Envoy Reverse Proxy Tuning, HTTP/2, and TLS 1.3** (**Tinh chỉnh Reverse Proxy Nginx và Envoy với HTTP/2 và TLS 1.3**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Terminating TLS and routing HTTP/gRPC traffic in front of Node, Python, Go, or microservice backends.
- High tail latency or port exhaustion occurs between the proxy and upstreams due to missing keepalive connections.
- Hardening SSL Labs / security posture with modern ciphers, OCSP stapling, HSTS, and request rate limiting.

**Sample Prompts (EN / VI):**
- *"Use `dvo-nginx-envoy-reverse-proxy` to execute Nginx and Envoy Reverse Proxy Tuning, HTTP/2, and TLS 1.3 for my current project."*
- *"Áp dụng skill `dvo-nginx-envoy-reverse-proxy` (Tinh chỉnh Reverse Proxy Nginx và Envoy với HTTP/2 và TLS 1.3) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Nginx and Envoy Reverse Proxy Tuning, HTTP/2, and TLS 1.3."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Enable upstream HTTP/1.1 keepalive connection pooling so the proxy reuses TCP sockets instead of opening a new handshake per request.
- Terminate TLS 1.2/1.3 at the edge with AEAD ciphers, HTTP/2, and explicit timeouts to prevent slowloris exhaustion.
- Separate static asset caching, API proxying, and WebSocket upgrade paths with tailored buffer and timeout settings.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Proxy Engine** | Nginx (open-source/Plus) or Envoy Proxy version and deployment mode. |
| **Upstream Topology** | Backend host/port or Unix socket, protocol (HTTP/1.1, HTTP/2, gRPC, WebSocket). |
| **TLS & Domain Config** | Server names, certificate/key paths, and HSTS/OCSP requirements. |
| **Traffic & Abuse Profile** | Max body size, request timeouts, and rate-limit thresholds per IP or route. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Proxy Engine": "<Nginx (open-source/Plus) or Envoy Proxy version >",
  "Upstream Topology": "<Backend host/port or Unix socket, protocol (HTTP>",
  "TLS & Domain Config": "<Server names, certificate/key paths, and HSTS/OC>",
  "Traffic & Abuse Profile": "<Max body size, request timeouts, and rate-limit >"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Configure Worker, Socket, and Timeout Baselines
  - Set worker_processes auto, worker_connections, and keepalive_timeout in Nginx (or listener/cluster circuit breakers in Envoy).
  - Define explicit client_body_timeout, client_header_timeout, and proxy_read_timeout bounds.

### Step 2: Tune Upstream Keepalive and Load Balancing
  - In Nginx, define an upstream block with keepalive 32+; set proxy_http_version 1.1 and proxy_set_header Connection '' for HTTP.
  - Configure passive or active healthchecks and retry policies on idempotent methods.

### Step 3: Harden TLS 1.3, HTTP/2, and Security Headers
  - Enable ssl_protocols TLSv1.2 TLSv1.3, strong cipher suites, ssl_session_cache, and OCSP stapling.
  - Add Strict-Transport-Security, X-Content-Type-Options, Referrer-Policy, and strip Server version tokens.

### Step 4: Enable Compression, Caching, and Rate Limiting
  - Configure gzip/brotli compression for text/JSON/SVG/JS while excluding already-compressed media.
  - Add limit_req_zone / limit_req (or Envoy local/global rate limit) on auth and expensive API endpoints.

### Step 5: Test Syntax, TLS Handshake, and Reload Gracefully
  - Run nginx -t (or envoy --mode validate) before reloading.
  - Verify HTTP/2, TLS 1.3, security headers, and upstream keepalive reuse with curl -I --http2 and ss/netstat.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Nginx upstream keepalive requires both proxy_http_version 1.1 AND proxy_set_header Connection '' (except on WebSocket routes).
- Buffer sizing: set client_max_body_size explicitly (e.g., 10m-50m for uploads) rather than leaving default 1m.
- Always set proxy_set_header X-Forwarded-For, X-Forwarded-Proto, and Host so backends generate correct URLs and logs.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Adding proxy_set_header in a location block without repeating parent server-block headers, which silently drops inherited proxy_set_header directives in Nginx.
- [!] Forgetting Upgrade and Connection 'upgrade' headers on WebSocket endpoints.
- [!] Enabling gzip on dynamic authenticated responses alongside BREACH-sensitive secrets without care.

### Verification Checklist
- [ ] Validated Nginx or Envoy configuration with TLS 1.3 and HTTP/2
- [ ] Upstream keepalive pooling and explicit timeout/buffer settings
- [ ] Rate-limiting rules on sensitive endpoints and security headers
- [ ] Zero-error config test (nginx -t / envoy --mode validate) and live curl verification

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/dvo-nginx-envoy-reverse-proxy.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\dvo-nginx-envoy-reverse-proxy` (Windows) or `~/.gemini/config/plugins/dvo-nginx-envoy-reverse-proxy` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/dvo-nginx-envoy-reverse-proxy/` into `.agents/skills/dvo-nginx-envoy-reverse-proxy` or `.claude/skills/dvo-nginx-envoy-reverse-proxy`.

### Repository Layout / Cấu trúc tệp
```text
dvo-nginx-envoy-reverse-proxy/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/dvo-nginx-envoy-reverse-proxy/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
