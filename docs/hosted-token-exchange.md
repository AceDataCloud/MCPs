# Hosted MCP token exchange

This is an opt-in mode for a separate Streamable HTTP deployment. The default stays off. Existing endpoints, local stdio packages and customer-provided API keys keep their existing behavior. The setting is independent of the platform's `api-key-once` storage flag.

## Connection choices

| Connection | What the user supplies | Behavior |
|---|---|---|
| Existing local stdio | Their own saved service key or account management token | Keep the credential in the client's private environment. No server identity or exchange secret goes in a plugin. |
| Existing hosted endpoint | Previously configured key or supported OAuth flow | Keep this endpoint available during migration. Direct-key profiles and legacy SSE stay here. |
| New hosted endpoint | Browser consent through an OAuth-capable MCP client | Use the exact registered HTTPS URL ending in `/mcp`. Reauthorize when consent expires. The client never receives the downstream credential. |

Use a new origin for the new endpoint. A host that cannot send a resource indicator at authorization and code redemption must stay on the existing client path until it supports this flow. Do not switch an established origin in place. Keep the old origin during the published compatibility window and measure active versions before retirement.

## Required integration

1. Register a dedicated issuer origin and redirect URI `<origin>/oauth/callback` for each service. Configure the Auth server's client eligibility and the Platform workload-to-resource binding before accepting traffic. The upstream client belongs to the MCP service. The client that registers through MCP discovery is a separate identity.
2. The MCP speaks OAuth authorization code with PKCE S256 to the client and requests `api.invoke` from Auth. The Account MCP requests `account` instead. For generation, complete Global application setup in the console before consent if required.
3. The callback passes the verified upstream grant to Platform's `POST /api/v1/credentials/mcp-grants/`. A resource-bound opaque subject and its deadline travel through an encrypted one-use code in the versioned Redis namespace. The client receives only that subject. An expired authorization requires fresh consent. No refresh tokens are issued.
4. On each authenticated request Platform verifies the subject, expected MCP resource, parent grant, client and workload on `POST /internal/oauth2/token`. The server accepts the effective scope and downstream audience for its own role only. Generation calls use `api.invoke` at the API gateway. Account calls use `platform.manage` at the management API, under the parent consent and current permissions. The short-lived downstream credential is request-local. A missing exchange never falls back to a direct key.
5. Revocation calls `POST /internal/oauth2/revoke`. The platform owns invalidation across all replicas. Do not log callback URLs, authorization codes, headers, form bodies, or tokens at ingress or in tracing. The exchange HTTP launcher disables Uvicorn access logs.

The Account MCP hands creation and rotation of application keys and creation of personal platform tokens to the console before making any change. Users finish the action there and save the sole copy. The account list and detail tools continue masking credential values.

## Deployment configuration

| Setting | Purpose |
|---|---|
| `MCP_TOKEN_EXCHANGE_ENABLED` | Unset, empty, false or 0 keeps legacy behavior. True or 1 enables the dedicated provider on a new instance. Invalid settings stop startup. |
| `MCP_SERVER_URL` | Public HTTPS issuer origin without path. Resource is that origin plus `/mcp`. |
| `ACEDATACLOUD_OAUTH_CLIENT_ID` | Registered upstream service client. |
| `MCP_EXCHANGE_WORKLOAD_SECRET` | Per-workload secret of at least 32 characters injected by the deployment's secret manager. Never distribute it to clients. |
| `MCP_EXCHANGE_INTERNAL_ORIGIN` | Trusted internal HTTPS origin for token exchange and revocation. Defaults to the Platform origin. Restrict access to these routes by network and service identity. |
| `MCP_EXCHANGE_PLATFORM_ORIGIN` | Trusted Platform origin for grant creation. Defaults to `https://platform.acedata.cloud`. |
| `MCP_OAUTH_REDIS_URL`, `MCP_OAUTH_REDIS_PASSWORD`, `MCP_OAUTH_STATE_KEY` | Shared Redis configuration and encryption key for replicas of one resource. Keep state keys separate from the workload secret. |

Remove ambient API or platform keys from exchange deployments. The service refuses to start with a configured ambient credential, a mismatched downstream API origin or missing shared state. Use a dedicated secret per resource, server-side binding and fixed destinations. A manifest or source directory alone does not enable a resource. Verify registration before considering digitalhuman, hcaptcha, image2text, recaptcha or turnstile, and keep retired services disabled.

## Verification and rollback

Run `python3 scripts/sync_oauth.py` after editing the shared sources, then `python3 scripts/sync_oauth.py --check`, `python3 scripts/check_oauth_contract.py`, `python3 -m unittest` and `pytest` with the Suno test dependencies installed. The synchronizer copies the exchange provider to all generation and account packages. It leaves the four local legacy OAuth implementations intact.

Before routing real users, verify discovery, PKCE, cross-replica callbacks, tool listing, an authorized tool call, expiry, revocation and usage attribution against the compatible backend. Verify traffic to the existing endpoint independently. During rollback stop introducing new clients to the new origin and retain enough exchange-capable replicas to serve or revoke issued authorizations. A legacy deployment cannot redeem a new subject. Direct users back through the old connection setup when appropriate. Do not replay generation calls.
