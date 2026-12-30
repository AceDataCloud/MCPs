# Hosted MCP token exchange

This is an opt-in mode for a separate Streamable HTTP deployment. The default stays off. Existing endpoints, local stdio packages and customer-provided API keys keep their existing behavior. The setting is independent of the platform's `api-key-once` storage flag.

## Connection choices

| Connection | What the user supplies | Behavior |
|---|---|---|
| Existing local stdio | Their own saved service key or account management token | Keep the credential in the client's private environment. No server identity or exchange secret goes in a plugin. |
| Existing hosted endpoint | Previously configured key or supported OAuth flow | Keep this endpoint available during migration. Direct-key profiles and legacy SSE stay here. |
| New hosted endpoint | Browser consent through an OAuth-capable MCP client | Use the exact registered HTTPS URL ending in `/mcp`. Reauthorize when the MCP access token or consent expires. The client never receives the downstream credential. |

Use a new origin for the new endpoint. A host that cannot send a resource indicator at authorization and code redemption must stay on the existing client path until it supports this flow. Do not switch an established origin in place. Keep the old origin during the published compatibility window and measure active versions before retirement.

## Required integration

1. Register a dedicated issuer origin and redirect URI `<origin>/oauth/callback` for each service. Configure the Auth server's client eligibility and its workload-to-resource binding before accepting traffic. The upstream client belongs to the MCP service. The client that registers through MCP discovery is a separate identity.
2. The MCP accepts dynamic client registration at `/register` with the authorization code grant and the `mcp:access` scope. Redirect URIs must use HTTPS, HTTP on loopback, or a reverse-domain native scheme. Public clients use `token_endpoint_auth_method=none` and omit the client secret at `/token` and `/revoke`. The MCP speaks OAuth authorization code with PKCE S256 to the client and requests `api.invoke` from Auth. The Account MCP requests `account` instead. For generation, complete Global application setup in the console before consent if required.
3. Auth redeems the upstream code at `/oauth2/token`. The MCP callback sends the resulting OAuth access JWT as a Bearer to Auth's `POST /api/v1/auth/exchange/`, with the workload credential in `X-Ace-Workload`. The JSON body contains `audience` equal to this deployment's exact MCP resource URI and `client_id` equal to the external MCP client. Auth signs the MCP JWT (M) for the public issuer `<origin>/` and audience `<origin>/mcp`. Only Auth possesses the signing key.
4. The MCP parks M and the deadline under an encrypted, one-use authorization code in a separate Redis namespace. The client presents the code, PKCE verifier and exact resource at the existing MCP token endpoint. It receives M with its **remaining lifetime**, capped by the original expiry and at most 15 days. No refresh token is issued. Reauthorize after expiry.
5. On each authenticated request the MCP sends M as a Bearer to the same Auth exchange endpoint, with the same workload header. The only JSON field is the requested downstream `audience`. Auth verifies M, the original consent, issuer, resource and workload. It issues a downstream access JWT only for the service's permitted role. MCP uses the verified response's `mcp_client_id` for the outer client and keeps the downstream JWT in the current request's context. Its `client_id` names the registered workload. Tool requests cannot select a different audience.
6. Auth handles `POST /oauth2/revoke` with the workload header and a form field `token` containing M. Never log callback URLs, codes, headers, form bodies or tokens at ingress or in tracing. The exchange HTTP launcher disables Uvicorn access logs.

| JWT | Issuer | Audience | Scope | Maximum lifetime |
|---|---|---|---|---|
| MCP access (M) | MCP origin with trailing slash | MCP URI ending in `/mcp` | `mcp:access` | 15 days |
| Generation API access (A) | Auth origin | `https://api.acedata.cloud/` | `api.invoke` | 1 hour |
| Management access | Auth origin | `https://platform.acedata.cloud/` | `platform.manage` | 5 minutes |

All three are compact, three-segment JWTs with JOSE type `at+jwt`. The MCP checks Auth's response format and deadline. Authentication and authorization of the incoming JWT require a successful exchange with Auth on every request. The server fails closed when Auth refuses or is unavailable. No upstream login JWT or downstream access JWT reaches the MCP client. No direct-key fallback is enabled on this endpoint.

The Account MCP hands creation and rotation of application keys and creation of personal platform tokens to the console before making any change. Users finish the action there and save the sole copy. The account list and detail tools continue masking credential values.

## Deployment configuration

| Setting | Purpose |
|---|---|
| `MCP_TOKEN_EXCHANGE_ENABLED` | Unset, empty, false or 0 keeps legacy behavior. True or 1 enables the dedicated provider on a new instance. Invalid settings stop startup. |
| `MCP_SERVER_URL` | Public HTTPS issuer origin without path. Resource is that origin plus `/mcp`. |
| `ACEDATACLOUD_OAUTH_CLIENT_ID` | Registered upstream service client. |
| `MCP_EXCHANGE_WORKLOAD_SECRET` | Per-workload secret of at least 32 characters injected by the deployment's secret manager. Never distribute it to clients. |
| `ACEDATACLOUD_AUTH_BASE_URL` | Trusted Auth HTTPS origin for OAuth authorization, code redemption, both exchanges and revocation. Defaults to `https://auth.acedata.cloud`. |
| `MCP_OAUTH_REDIS_URL`, `MCP_OAUTH_REDIS_PASSWORD`, `MCP_OAUTH_STATE_KEY` | Shared Redis configuration and encryption key for replicas of one resource. Keep state keys separate from the workload secret. |

Remove ambient API or platform keys from exchange deployments. The service refuses to start with a configured ambient credential, a mismatched downstream API origin or missing shared state. Use a dedicated secret per resource, server-side binding and fixed destinations. A manifest or source directory alone does not enable a resource. Verify registration before considering digitalhuman, hcaptcha, image2text, recaptcha or turnstile, and keep retired services disabled.

## Verification and rollback

Run `python3 scripts/sync_oauth.py` after editing the shared sources, then `python3 scripts/sync_oauth.py --check`, `python3 scripts/check_oauth_contract.py`, `python3 -m unittest` and `pytest` with the Suno test dependencies installed. The synchronizer copies the exchange provider to all generation and account packages. It leaves the four local legacy OAuth implementations intact.

Before routing real users, verify discovery, PKCE, cross-replica callbacks, tool listing, an authorized tool call, expiry, revocation and usage attribution against the compatible backend. Verify traffic to the existing endpoint independently. During rollback stop introducing new clients to the new origin and retain enough exchange-capable replicas to serve or revoke issued authorizations. A legacy deployment cannot redeem a new MCP JWT. Direct users back through the old connection setup when appropriate. Do not replay generation calls.
