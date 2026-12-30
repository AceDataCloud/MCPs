# Hosted Suno MCP token exchange

Suno is the first hosted server with credential-based routing. The Account server, local stdio and other services keep their existing flows. The public server address, discovery, health, server card, direct API keys, SSE transport and existing OAuth registration store remain in place.

## Selection at OAuth consent

1. The host registers its redirect and starts authorization with S256 PKCE. Send the exact HTTPS MCP resource ending in `/mcp` at authorization and code redemption. The upstream consent still requests `profile:read applications:read applications:write credentials:read credentials:write`.
2. The MCP uses the original OAuth access token to find or create Global Usage and POST once to `/api/v1/credentials/hosted-mcp/`. When issuance is enabled it reads only the ID from the creation response. That response can include a one-time key in either cohort.
3. With the same upstream authorization, GET `/api/v1/credentials/{id}/`. For the matching row, `token_once: true` or a missing, null or empty key selects exchange. Only an unprotected row with a readable API key follows the legacy code redemption path. An inaccessible row, invalid response or failed exchange never results in another creation or fallback to the initial key.
4. For the protected path, Auth signs an MCP JWT (M) from the upstream JWT, credential ID, host client ID and resource. The encrypted, single-use authorization code delivers M with its remaining lifetime. The host sees no API key. Legacy clients that omit the resource can redeem legacy codes only. The SDK checks the external client and PKCE.
5. Direct API keys continue along the legacy path. A JWT on Streamable HTTP must pass the MCP JWT path, even if issuance is paused. A failed JWT never becomes a direct key. On a cache miss the MCP exchanges M for an API JWT (A), using HTTP Basic with its registered service identity. Only A goes to Gateway. An existing key does not become M until the user reconnects.

| JWT | Issuer | Audience | Scope | Maximum lifetime |
|---|---|---|---|---|
| MCP access (M) | MCP origin with trailing slash | MCP URI ending in `/mcp` | `mcp:access` | 15 days |
| API access (A) | Auth origin | `https://api.acedata.cloud/` | `api.invoke` | 1 hour |

## API JWT cache

Replicas share a short-lived entry in the existing OAuth Redis instance. The key hashes the complete MCP bearer, service identity, resource and endpoints. The encrypted value binds the API JWT and external client ID to that key. A hit never extends its lifetime. Concurrent misses for the same bearer share one exchange. An abandoned reservation expires after 15 seconds.

The cache deadline is the earliest of 60 seconds from the start of the exchange, the MCP JWT expiry, the API JWT expiry and Auth's reported lifetime. The final five seconds trigger renewal on demand. An unavailable cache or a failed renewal cannot authorize a request using stale data.

A successful MCP revocation replaces the entry with a rejection marker until M expires. An in-flight exchange cannot overwrite this marker. Gateway checks live consent on every API call. Changes made directly in Auth do not notify MCP, so a local tool that never contacts Gateway can see an old grant for up to 60 seconds. Keep Auth revocation available while draining an endpoint.

## Activation and rollback

- Leave both the workload secret and `MCP_TOKEN_EXCHANGE_ENABLED` absent to use the original deployment. Gateway requires Auth verification keys. Auth requires `API_TOKEN_EXCHANGE_ENABLED=true` and a matching client registration in `AUTH_EXCHANGE_CLIENTS_JSON` with the secret digest and exact resource. Keep the existing callback, OAuth client, encrypted Redis and state key. Do not supply an ambient API key.
- Install `MCP_EXCHANGE_WORKLOAD_SECRET` from the secret manager first. Wait for all replicas to accept both forms before enabling new issuance with `MCP_TOKEN_EXCHANGE_ENABLED=true`. The effective cohort follows Platform's stored credential protection, including the existing `api-key-once` flag. Do not broaden that flag as part of this release.
- To pause new exchange issuance, turn off the issuance switch while retaining readers, the secret and Auth registration for outstanding JWTs and codes. Do not remove readers until grants expire or are revoked. Never replay paid tools.
- This hosted-only change uses a merge subject containing `[hosted-only]`. The sync job preserves the downstream image workflow. The Suno distribution workflow skips public releases for that subject.

## Development

Suno owns its OAuth adapter. Edit `shared/exchange.py` and run `python3 scripts/sync_oauth.py` to update the Suno package. Run `python3 scripts/sync_oauth.py --check`, `python3 scripts/check_oauth_contract.py`, `python3 -m unittest` and `PYTHONPATH=suno python -m pytest` with the Suno test dependencies installed.
