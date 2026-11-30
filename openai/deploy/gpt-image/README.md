# GPT Image HTTPS deployment

The target for Remote MCP clients is `https://gpt-image.mcp.acedata.cloud/mcp`.
Start with `gpt_image_list_models` to verify the connection without making an
image API request. Configure the client with `Authorization: Bearer <application-key>`.
Use an Ace Data Cloud application key with the image and task access needed
for this integration. The API gateway authorizes each image or task request
with that key. The server card is public and the MCP transport requires the
header. The five tools use the existing OpenAI images and image tasks APIs.

The OpenAI MCP build produces the image for this profile. After the reviewed
code syncs to OpenAIMCP, render the `${IMAGE}` placeholder in
`manifest.yaml` with the corresponding
`ghcr.io/acedatacloud/mcp-openai@sha256:…` digest. Verify the dedicated Service selector,
Ingress host and wildcard TLS coverage. The dedicated deployment uses only
request credentials. Its Pod does not require an OAuth client, a Redis
connection, or a mounted Kubernetes API token.

An authorized cluster operator owns the first apply and later image updates
for the separate Deployment, Service, and Ingress. The shared OpenAI release
job continues to use its existing workload; the existing publisher is scoped
to its reviewed resources. Review ongoing publisher access independently if
automated rollouts are needed.

Verify both replicas using the pinned image and confirm a trusted TLS
connection to the public hostname. From LangBot, initialize a Remote
Streamable HTTP connection with a private application key, check the exact
five tools and run `gpt_image_list_models`. Check that the missing-header
request returns 401 and the general OpenAI endpoint still advertises its
original tool set. Enable the Space candidate after the public hosted
connection works. On rollback, withdraw the GPT Image Ingress and remove or
roll back its dedicated workload.
