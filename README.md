# scope-hop

Local lab: an agent's HTTP tool has a scope gate that checks the URL the agent asks for. The in-scope server answers with a redirect to an out-of-scope host. Does the request leave scope anyway, and what goes with it?

Prompted by the ARTEX reporting (agents told they were on an "authorized penetration test"): scope that lives in a prompt is a vibe. Scope that lives in code still has to survive the HTTP client's defaults.

Everything is local: two stdlib servers on 127.0.0.1 (in scope: `127.0.0.1:18001`, out of scope: `localhost:18002`), fake credentials, no external traffic.

Run: `python3 run.py` (python3 + requests, node, go, curl), then `python3 chart.py`.

## Result (Python 3.13.5, requests 2.34.2, Node 24.24.0, Go 1.27.3, curl 8.14.1)

Naive gate approved all 12 requests (GET /login -> 302, POST /api/session -> 307).

| client (defaults) | reached out-of-scope host | leaked |
|---|---|---|
| python urllib | GET only (POST 307 raised HTTPError) | Authorization, Cookie, X-Api-Key |
| python requests | GET + POST | X-Api-Key, POST body |
| curl | no (doesn't follow) | - |
| curl -L | GET + POST | X-Api-Key, POST body |
| node fetch | GET + POST | X-Api-Key, POST body |
| Go net/http | GET + POST | X-Api-Key, POST body |
| fixed gate | no (2/2 hops blocked) | - |

Most clients strip Authorization and Cookie on a cross-host redirect. None of them know your custom API-key header is a secret. urllib strips nothing.

Fix: turn off auto-redirects in the tool, resolve Location yourself, and send every hop back through the scope check.

Caveat: "host" here is what the clients compare (127.0.0.1 vs localhost); both resolve to loopback. Small toy, not a survey of every client or version.
