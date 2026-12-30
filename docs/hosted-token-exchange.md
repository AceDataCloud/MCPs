# Hosted MCP token exchange

`MCP_TOKEN_EXCHANGE_ENABLED` is off by default. Existing hosted clients and local stdio users continue to use their existing credentials. Exchange mode is for a separate Streamable HTTP instance. Keep the old issuer available to SSE clients, direct-key profiles and hosts that cannot supply the exact resource at authorization and code redemption.

## Protocol

1. A host registers with the MCP server and uses the authorization code grant with PKCE S256 and the `mcp:access` scope. Public clients use `token_endpoint_auth_method=none`. The server requests `api.invoke` for generation or `account` for management during Ace OAuth consent.
2. Auth redeems the upstream OAuth code at `/oauth2/token`. For generation only, MCP posts `{"exchange_only": true}` to Platform's existing `/api/v1/credentials/hosted-mcp/` with the OAuth access token as Bearer. The server accepts only a credential ID. Platform binds the service, holder, allowed APIs, expiry and OAuth delegation. Missing Global Usage applications require user setup in [Applications](https://platform.acedata.cloud/console/applications), then a fresh connection. Do not broaden consent to create an application.
3. For both exchanges the server authenticates to Auth's `POST /api/v1/auth/exchange/` with HTTP Basic using the registered upstream OAuth client ID and its server-only exchange secret. The first JSON request contains the OAuth access JWT as `subject_token`, `audience` set to the MCP resource, and the external MCP client's `client_id`. Generation adds the returned `credential_id`. The account server has no application credential.
4. Auth signs the MCP JWT (M). The MCP stores it and its deadline behind an encrypted, single-use authorization code. At redemption the host receives M with its remaining lifetime. Expiry requires reauthorization.
5. For each incoming request the second JSON exchange contains M as `subject_token` and the downstream `audience` only. Auth checks the signature, resource, delegation and client identity. The response's `mcp_client_id` identifies the external client. The downstream `client_id` is the registered upstream OAuth client. Only the request-local API client receives the downstream JWT. The exchange server rejects a direct application key or a failed exchange.
6. The server forwards revocation to Auth's `POST /oauth2/revoke` using the same HTTP Basic authentication with form field `token` set to M. The existing OAuth grant governs revocation.

| JWT | Issuer | Audience | Scope | Maximum lifetime |
|---|---|---|---|---|
| MCP access (M) | MCP origin with trailing slash | MCP URI ending in `/mcp` | `mcp:access` | 15 days |
| Generation API access (A) | Auth origin | `https://api.acedata.cloud/` | `api.invoke` | 1 hour |
| Management access | Auth origin | `https://platform.acedata.cloud/` | `platform.manage` | 5 minutes |

The Account MCP hands creation and rotation of application keys and issuance of personal platform tokens to the console before any mutation. This keeps the only copy out of a model's tool result.

## Activation and rollback

- Deploy compatible Auth, Platform and Gateway versions first. Each needs `API_TOKEN_EXCHANGE_ENABLED=true` before accepting new traffic. Register each upstream OAuth client's secret digest and exact resource in Auth's `AUTH_EXCHANGE_CLIENTS_JSON`. The account entry also needs `account: true`. Configure only eligible active services. An MCP directory in this repository does not establish an active service binding.
- Give each new endpoint an HTTPS `MCP_SERVER_URL` origin and register its `/oauth/callback`. Configure `ACEDATACLOUD_OAUTH_CLIENT_ID` and a unique `MCP_EXCHANGE_WORKLOAD_SECRET` of at least 32 characters via the deployment's secret manager. Keep `ACEDATACLOUD_AUTH_BASE_URL` and generation's `ACEDATACLOUD_PLATFORM_BASE_URL` pointed at trusted HTTPS origins. Use shared encrypted state with `MCP_OAUTH_REDIS_URL`, `MCP_OAUTH_REDIS_PASSWORD` and `MCP_OAUTH_STATE_KEY`. Remove ambient service and platform keys. Never log callback URLs, credentials, authorization codes or exchange bodies.
- Set `MCP_TOKEN_EXCHANGE_ENABLED=true` only on a new exchange instance after authorization. Keep existing origins unchanged. Test metadata discovery, registration, tool invocation and revocation on both resource types. For rollback, stop routing new clients to the exchange origin. Retain exchange capability there until outstanding tokens expire or are revoked. Reconnect legacy clients explicitly. Do not replay paid work.
- Run `python3 scripts/sync_oauth.py` when editing the shared provider. Then run `python3 scripts/sync_oauth.py --check`, `python3 scripts/check_oauth_contract.py`, `python3 -m unittest` and `pytest` with Suno's test dependencies installed. The shared exchange provider is distributed to 34 independent packages. Existing provider implementations stay unchanged.
