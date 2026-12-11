# Pluck MCP + x402 Starter Kit

A minimal, runnable starter for calling **Pluck**'s ecommerce / TikTok-Shopper APIs from an agent:
URL → Markdown extraction, Shopify product extraction, SEO & AI-readiness audit, TikTok 3-second
hook scoring, and domain intel — over the x402 pay-per-call rail (Base USDC / Tempo MPP) or the
free 30-day evaluation key.

Built as an open-source example for a Pluck Taskmarket bounty.

## What is Pluck?

- Product site: https://plucklive.com
- Agents & payment developer hub: https://plucklive.com/agents
- Hosted MCP server (23 read-only tools, streamable HTTP): `https://plucklive.com/api/mcp`
- OpenAPI spec: https://plucklive.com/openapi.json
- Machine-readable overview: https://plucklive.com/llms.txt
- x402 discovery document: https://plucklive.com/.well-known/x402

## 1. Install the MCP server (Claude Code / Cursor / any MCP client)

```bash
claude mcp add --transport http pluck https://plucklive.com/api/mcp
```

With an evaluation key (recommended, otherwise you get 3 anonymous calls/day):

```bash
curl -s -X POST https://plucklive.com/api/keys/free \
  -H 'content-type: application/json' \
  -d '{"email":"you@yourdomain.com"}'
# -> {"ok":true,"apiKey":"plk1...","header":"x-pluck-key","worksOn":["/api/v1/*","/api/x402/*","/api/mcp"]}

claude mcp add --transport http pluck https://plucklive.com/api/mcp \
  --header "x-pluck-key: $PLUCK_API_KEY"
```

`mcp.json` in this repo is the same config in portable JSON form:

```json
{
  "mcpServers": {
    "pluck": {
      "url": "https://plucklive.com/api/mcp",
      "headers": { "x-pluck-key": "${PLUCK_API_KEY}" }
    }
  }
}
```

## 2. Run the script (no dependencies, Python 3.8+ stdlib only)

```bash
export PLUCK_API_KEY=plk1...        # from step 1
python3 pluck_agent.py domain plucklive.com
python3 pluck_agent.py markdown https://plucklive.com/for/matcha
python3 pluck_agent.py hook "Stop buying bitter matcha," --product "Uji Matcha"
python3 pluck_agent.py shopify <shopify-product-url>
python3 pluck_agent.py seo https://plucklive.com/agents
```

Add `--json` to print the raw response body instead of a human summary.

## 3. Live sample output (captured from plucklive.com on 2026-12-11)

`python3 pluck_agent.py hook "Stop buying bitter matcha," --product "Uji Matcha" --json`

```json
{"score":1.69,"verdict":"strong","probabilities":{"0":0.084,"1":0.307,"2":0.448,"3":0.161},"engine":"gemini-decision-1","latencyMs":189}
```

`python3 pluck_agent.py domain plucklive.com --json`

```json
{"domain":"plucklive.com","httpsReachable":true,"httpStatus":200,"finalUrl":"https://plucklive.com/","serverHeader":"Vercel","dnsProvider":"2-can.njalla.in","aRecords":["76.76.21.21"],"mxRecords":["mail.plucklive.com"]}
```

`python3 pluck_agent.py markdown https://plucklive.com/for/matcha --json` → full clean Markdown
plus `title`, `description`, `price`, `links` and `jsonLd` keys (see `samples/url-markdown.json`).

Full responses are checked in under `samples/`:

| file | endpoint |
| --- | --- |
| `samples/url-markdown.json` | `/api/x402/url-markdown` |
| `samples/score-hook.json` | `/api/x402/score-hook` |
| `samples/domain-intel.json` | `/api/x402/domain-intel` |
| `samples/x402-402-challenge.json` | a real `402 Payment Required` body + headers |

## 4. How the x402 payment rail works here

The `/api/x402/*` endpoints are usable three ways, in this order of convenience:

1. **Evaluation key** — `x-pluck-key` header (10 `/api/v1/*` + 3 standard x402 calls/day, 30 days).
2. **x402 v2** — Base mainnet USDC (`eip155:8453`, asset `0x8335...2913`), Coinbase CDP
   facilitator at `https://api.cdp.coinbase.com/platform/v2/x402`. An unpaid request returns
   `402` with a JSON `resource` + `accepts[]` challenge (see `samples/x402-402-challenge.json`);
   the caller signs the payment and replays the request with a `PAYMENT-SIGNATURE` header, and the
   response carries `PAYMENT-RESPONSE` with the settlement receipt.
3. **Tempo MPP** — same machine flow on the Tempo rail (OUSD / USDC.e).

`pluck_agent.py` does not sign payments — it surfaces the challenge so an agent runtime with a
signer can complete it. Wire your signer into `request()` and it becomes fully autonomous.

## 5. Endpoint reference used here

| endpoint | method | params | what you get |
| --- | --- | --- | --- |
| `/api/x402/url-markdown` | GET | `url` | clean Markdown, headings, price, links, JSON-LD |
| `/api/x402/shopify-extract` | GET | `url` | price, currency, variants, stock, images, facts |
| `/api/x402/seo-meta-audit` | GET | `url` | 0–100 SEO + AI/GEO readiness score, robots/llms.txt |
| `/api/x402/score-hook` | GET | `hook`, `product` | 0–3 hook score + viral verdict |
| `/api/x402/score-hooks-batch` | POST | `hooks[]` | ranked hooks, one pass |
| `/api/x402/domain-intel` | GET | `domain` | DNS/MX/SPF/DMARC/NS + HTTPS security intel |

## License

MIT — see `LICENSE`.
