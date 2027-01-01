# Hosted generation MCP token exchange

The 27 hosted services listed in
[`EXCHANGE_SERVERS`](../scripts/sync_oauth.py) can accept a hosted MCP JWT and
legacy API keys on the same public endpoint. Exchange stays off by default.
Existing clients keep their keys until they explicitly reconnect. Local stdio,
discovery, server cards, health probes, OAuth registration and callbacks keep
their original routes and storage.

The account MCP uses PlatformToken. HappyHorse keeps its redirect checks and
revocation tracking. Midjourney keeps its callback and PKCE implementation.
Both use the same exchange protocol at the main HTTP endpoint. Retired services
and packages without hosted credential mappings do not receive the exchange
module. Keep those deployments unchanged.

## Selection at OAuth consent

1. The host registers its redirect and starts authorization with S256 PKCE. New clients should send the exact HTTPS MCP resource ending in `/mcp` at authorization and code redemption. For older clients that omit the resource at authorization, the single-resource server binds the flow to that same canonical `/mcp` resource. The upstream consent still requests `profile:read applications:read applications:write credentials:read credentials:write`.
2. The MCP uses the original OAuth access token to find or create Global Usage and POST once to `/api/v1/credentials/hosted-mcp/`. When issuance is enabled it reads only the ID from the creation response. That response can include a one-time key in either cohort.
3. With the same upstream authorization, GET `/api/v1/credentials/{id}/`. For the matching row, `token_once: true` or a missing, null or empty key selects exchange. Only an unprotected row with a readable API key follows the legacy code redemption path. An inaccessible row, invalid response or failed exchange never results in another creation or fallback to the initial key.
4. For the protected path, Auth signs an MCP JWT (M) from the upstream JWT, credential ID, host client ID and canonical resource. The encrypted, single-use authorization code delivers M with its remaining lifetime. The host sees no API key. A client may omit the resource at token redemption only when the stored authorization code is already bound to this server's canonical `/mcp` resource. Explicitly different resources remain rejected. The SDK checks the external client and PKCE.
5. Direct API keys continue along the legacy path. A JWT on Streamable HTTP must pass the MCP JWT path, even if issuance is paused. A failed JWT never becomes a direct key. On a cache miss the MCP exchanges M for an API JWT (A), using HTTP Basic with its registered service identity. Only A goes to Gateway. An existing key does not become M until the user reconnects.

| JWT | Issuer | Audience | Scope | Maximum lifetime |
|---|---|---|---|---|
| MCP access (M) | MCP origin with trailing slash | MCP URI ending in `/mcp` | `mcp:access` | 15 days |
| API access (A) | Auth origin | `https://api.acedata.cloud/` | `api.invoke` | 1 hour |

## HTTP compatibility

The shared HTTP adapter keeps the SSE discovery resource at the issuer root.
Only original API keys can enter `/sse` and `/messages/`. The SDK validates the
`/mcp` resource on Streamable HTTP. New clients should send this exact resource
on both OAuth steps. Older clients can omit it at authorization and token
redemption, because the server binds a single-resource flow to `/mcp` before
issuing or consuming the protected code. Explicitly different resources remain
rejected.

OpenAI and Grok keep the mounted `/gpt-image/mcp` and `/video/mcp` profiles
on API keys. These endpoints retain the root discovery URL, tool subsets and
existing revocation store. They reject a JWT bearer before any exchange and
cannot redeem a code containing the main endpoint's JWT. A client requiring
a protected credential should reconnect to the service's main `/mcp` resource.
The standalone GPT Image profile continues to use caller-supplied keys.

## API JWT cache

Replicas share a short-lived entry in the existing OAuth Redis instance. The key hashes the complete MCP bearer, service identity, resource and endpoints. The encrypted value binds the API JWT and external client ID to that key. A hit never extends its lifetime. Concurrent misses for the same bearer share one exchange. An abandoned reservation expires after 15 seconds.

The cache deadline is the earliest of 600 seconds from the start of the exchange, the MCP JWT expiry, the API JWT expiry and Auth's reported lifetime. The final five seconds trigger renewal on demand. An unavailable cache or a failed renewal cannot authorize a request using stale data.

A successful MCP revocation replaces the entry with a rejection marker until M expires. An in-flight exchange cannot overwrite this marker. Gateway checks live consent on every API call. Changes made directly in Auth do not notify MCP, so a local tool that never contacts Gateway can see an old grant for up to 600 seconds. Keep Auth revocation available while draining an endpoint.

## Activation and rollback

- Leave both the workload secret and `MCP_TOKEN_EXCHANGE_ENABLED` absent to use the original deployment. Gateway requires Auth verification keys. Auth requires `API_TOKEN_EXCHANGE_ENABLED=true` and a matching client registration in `AUTH_EXCHANGE_CLIENTS_JSON` with the secret digest and exact resource. Keep the existing callback, OAuth client, encrypted Redis and state key. Do not supply an ambient API key.
- Install `MCP_EXCHANGE_WORKLOAD_SECRET` from the secret manager first. Wait for all replicas to accept both forms before enabling new issuance with `MCP_TOKEN_EXCHANGE_ENABLED=true`. The effective cohort follows Platform's stored credential protection, including the existing `api-key-once` flag. Do not broaden that flag as part of this release.
- To pause new exchange issuance, turn off the issuance switch while retaining readers, the secret and Auth registration for outstanding JWTs and codes. Do not remove readers until grants expire or are revoked. Never replay paid tools.
- Use a squash subject beginning with `[hosted-only]` on the parent and each service PR. The parent marker skips whole-repository synchronization. Apply the reviewed files in separate service PRs. Preserve service-owned build workflows and verify that the distribution build and all dependent jobs are skipped. An explicit manual sync or publish is independent of these push guards.
- The image workflows build Linux amd64 containers and annotate each index with its source commit. Verify the merged tree, workflow, pushed image digest and running replicas before enabling issuance. Do not apply legacy cluster scripts or publish client packages to roll out a hosted pilot.

## Development

Edit `shared/oauth.py` for the common provider and `shared/exchange.py` for
the exchange protocol. Edit `shared/profile_oauth.py` for the two mounted
profiles. Run `python3 scripts/sync_oauth.py` to refresh package
copies. Suno, HappyHorse and Midjourney maintain their own `core/oauth.py` adapters. Verify with
`python3 scripts/sync_oauth.py --check`, `python3 scripts/check_oauth_contract.py`,
`python3 -m unittest`, and `PYTHONPATH=aichat python -m pytest` with the test
dependencies installed. The HTTP tests use local ASGI transports to cover legacy SSE, both mounted
profiles and the independent callbacks. To exercise the exchange suite for an
individual implementation, set `PYTHONPATH` to that package before running
`python3 -m pytest shared/test_exchange.py`.
