# Hosted generation MCP token exchange

`MCP_TOKEN_EXCHANGE_ENABLED` defaults to off. Existing HTTP clients, local stdio, SSE and direct API keys continue to use their current flow. Account MCP always uses its existing OAuth and PlatformToken flow. It does not use this setting.

## Request flow

1. The host uses OAuth client registration, authorization code and S256 PKCE with the exact MCP resource and `mcp:access`. The MCP uses its existing Ace OAuth consent and callback. Upstream scopes remain `profile:read applications:read applications:write credentials:read credentials:write`.
2. After redeeming the upstream code, MCP uses the OAuth access JWT to find or create the user's Global Usage application. It posts `{}` to the existing Platform `/api/v1/credentials/hosted-mcp/`. Platform binds the service, API permissions and consent. Its creation response includes an API key. Exchange mode reads only `id`. Never log the response or retry creation automatically. A new request can issue another credential. A new application may need funding before Gateway accepts generation.
3. MCP posts to Auth `/api/v1/auth/exchange/` with HTTP Basic using the upstream OAuth client ID and a separate server-only exchange secret. JSON fields are `subject_token` (the OAuth JWT), `audience` (the MCP resource), `client_id` (the external host) and `credential_id` (the ID from Platform).
4. Auth signs the MCP access JWT (M). The MCP stores it with its deadline behind an encrypted, single-use authorization code. The host redeems the code with the same resource and receives M with its remaining lifetime. Expiry requires new consent.
5. On the first authenticated request for M, the MCP sends M as `subject_token` and the API `audience` to the same Auth endpoint. Subsequent requests can reuse A from the encrypted OAuth Redis store. Auth verifies M, the service identity and the underlying consent. Its response identifies the external host in `mcp_client_id` and the upstream client in `client_id`. Only the request-local API client receives A for downstream use. A failed exchange never falls back to an API key.
6. Revocation forwards M in form field `token` to Auth `/oauth2/revoke` with the same Basic credentials. Revoking the underlying consent invalidates M and outstanding A tokens.

| JWT | Issuer | Audience | Scope | Maximum lifetime |
|---|---|---|---|---|
| MCP access (M) | MCP origin with trailing slash | MCP URI ending in `/mcp` | `mcp:access` | 15 days |
| API access (A) | Auth origin | `https://api.acedata.cloud/` | `api.invoke` | 1 hour |

## API JWT cache

Replicas share a short-lived entry in the existing OAuth Redis instance. The key hashes the complete MCP bearer, service identity, resource and endpoints. The encrypted value binds the API JWT and external client ID to that key. A hit never extends its lifetime. Concurrent misses for the same bearer share one exchange. An abandoned reservation expires after 15 seconds.

The cache deadline is the earliest of 60 seconds from the start of the exchange, the MCP JWT expiry, the API JWT expiry and Auth's reported lifetime. The final five seconds trigger renewal on demand. An unavailable cache or a failed renewal cannot authorize a request using stale data.

A successful MCP revocation replaces the entry with a rejection marker until M expires. An in-flight exchange cannot overwrite this marker. Gateway checks live consent on every API call. Changes made directly in Auth do not notify MCP, so a local tool that never contacts Gateway can see an old grant for up to 60 seconds. Keep Auth revocation available while draining an endpoint.

## Activation and rollback

- Keep existing endpoints unchanged. Activation requires `API_TOKEN_EXCHANGE_ENABLED=true` on Auth and the Auth verification keys on Gateway. No Platform change is required. In Auth, register each eligible upstream OAuth client ID with its secret's SHA-256 digest and exact MCP resource in `AUTH_EXCHANGE_CLIENTS_JSON`. Verify the client has an active hosted service binding in Platform.
- Configure the new Streamable HTTP endpoint with an HTTPS `MCP_SERVER_URL` origin, its registered `/oauth/callback`, `ACEDATACLOUD_OAUTH_CLIENT_ID` and a unique `MCP_EXCHANGE_WORKLOAD_SECRET` of at least 32 characters via the secret manager. Use trusted HTTPS origins for `ACEDATACLOUD_AUTH_BASE_URL` and `ACEDATACLOUD_PLATFORM_BASE_URL`. Supply shared encrypted state via `MCP_OAUTH_REDIS_URL`, `MCP_OAUTH_REDIS_PASSWORD` and `MCP_OAUTH_STATE_KEY`. Remove ambient keys and prevent callback URLs, authorization headers and bodies from being logged.
- Only set `MCP_TOKEN_EXCHANGE_ENABLED=true` on the new instance after activation approval. Confirm discovery, PKCE, tool execution and revocation. Keep SSE, direct-key and older clients that omit the resource on the legacy endpoint. For rollback stop onboarding new clients and keep the exchange endpoint available until outstanding grants expire or are revoked. Reconnect legacy clients explicitly. Do not replay paid work.

## Development

Edit the shared source and run `python3 scripts/sync_oauth.py` for the 33 independently distributed generation packages. Run `python3 scripts/sync_oauth.py --check`, `python3 scripts/check_oauth_contract.py`, `python3 -m unittest` and `pytest` with Suno's test dependencies installed. The FastMCP v1 adapter enforces the token endpoint's resource, supports code-only registration and public-client revocation, and advertises only the supported grant.
