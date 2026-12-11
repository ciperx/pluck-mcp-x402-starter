#!/usr/bin/env python3
"""pluck_agent.py - tiny dependency-free client for Pluck's pay-per-call ecommerce APIs.

Talks to https://plucklive.com over the x402 rail (Base USDC / Tempo MPP) or with a free
evaluation key in the x-pluck-key header.

    export PLUCK_API_KEY=plk1...
    python3 pluck_agent.py domain plucklive.com
    python3 pluck_agent.py markdown https://plucklive.com/for/matcha
    python3 pluck_agent.py hook "Stop buying bitter matcha," --product "Uji Matcha"
    python3 pluck_agent.py shopify https://store.example.com/products/thing
    python3 pluck_agent.py seo https://plucklive.com/agents

Add --json for the raw response body. On HTTP 402 the script prints the x402 challenge
(accepts[], payTo, asset) and exits 402 so an agent runtime with a signer can settle it.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = os.environ.get("PLUCK_BASE", "https://plucklive.com")
KEY = os.environ.get("PLUCK_API_KEY", "").strip()

ENDPOINTS = {
    "markdown": "/api/x402/url-markdown",
    "shopify": "/api/x402/shopify-extract",
    "seo": "/api/x402/seo-meta-audit",
    "hook": "/api/x402/score-hook",
    "domain": "/api/x402/domain-intel",
}


def request(path, params, timeout=60):
    url = BASE + path + "?" + urllib.parse.urlencode(params)
    headers = {"accept": "application/json", "user-agent": "pluck-starter/1.0"}
    if KEY:
        headers["x-pluck-key"] = KEY
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode("utf-8", "replace")


def main():
    ap = argparse.ArgumentParser(description="Call Pluck's ecommerce APIs (x402 / x-pluck-key).")
    ap.add_argument("command", choices=sorted(ENDPOINTS))
    ap.add_argument("target", help="url, domain or hook text depending on the command")
    ap.add_argument("--product", default="", help="product name for `hook`")
    ap.add_argument("--json", action="store_true", help="print the raw JSON body")
    a = ap.parse_args()

    params = {"domain": {"domain": a.target},
              "hook": {"hook": a.target, "product": a.product or a.target}}.get(
                  a.command) or {"url": a.target}

    status, headers, body = request(ENDPOINTS[a.command], params)

    if status == 402:
        print("HTTP 402 Payment Required - x402 challenge:", file=sys.stderr)
        print("  PAYMENT-REQUIRED: " + str(headers.get("PAYMENT-REQUIRED", ""))[:400], file=sys.stderr)
        print(json.dumps(json.loads(body), indent=2)[:2000])
        return 402

    if status != 200:
        print("HTTP %s: %s" % (status, body[:600]), file=sys.stderr)
        return 1

    data = json.loads(body)
    if a.json or not sys.stdout.isatty():
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0

    if a.command == "hook":
        print("score   :", data.get("score"), "/ 3")
        print("verdict :", data.get("verdict"))
        print("engine  :", data.get("engine"), "  latency:", data.get("latencyMs"), "ms")
    elif a.command == "domain":
        print("domain  :", data.get("domain"))
        print("https   :", data.get("httpsReachable"), data.get("httpStatus"))
        print("server  :", data.get("serverHeader"))
        print("A       :", ", ".join(data.get("aRecords") or []))
        print("MX      :", ", ".join(data.get("mxRecords") or []))
    elif a.command == "markdown":
        print("title   :", data.get("title"))
        print("price   :", data.get("price"))
        print("links   :", len(data.get("links") or []))
        print()
        print((data.get("markdown") or "")[:1200])
    else:
        print(json.dumps(data, indent=2, ensure_ascii=False)[:2000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
