# Google Search and Suno for OpenAI Plugins

Both packages connect one hosted MCP using Ace Data Cloud OAuth. After public approval and publication, users can find the display name in the shared ChatGPT and Codex Plugins directory, install the plugin and connect their Ace account. GitHub repository names are only relevant to maintainers. Before submission, maintainers can preview each package in a local Codex catalog.

| Directory name | Package ID | Source | Synchronized repository | Example |
| --- | --- | --- | --- | --- |
| Google Search | `ace-google-serp` | [serp/openai](../serp/openai) | [SerpMCP](https://github.com/AceDataCloud/SerpMCP) | Compare British and German news coverage of the same topic over the past week and cite results from each market. |
| Suno | `ace-suno` | [suno/openai](../suno/openai) | [SunoMCP](https://github.com/AceDataCloud/SunoMCP) | Generate an original instrumental once, then check the original task for completed tracks. |

## Package format

Both release ZIPs use OpenAI's portable Agent Plugins format. At the root, `plugin.json` defines the stable ID, package summary and OpenAI listing fields. `mcp.json` configures one hosted server. The ZIP also includes `assets/icon.png`, `README.md` and `LICENSE`. The 30-character limit applies to the directory subtitle. The package summary and long description can each use up to 4,000 characters. [Package specification](https://developers.openai.com/plugins/build/plugins#plugin-structure) · [Public listing fields](https://developers.openai.com/plugins/deploy/submission#listing-metadata)

Stripe's portable package uses the same two root files and supplies separate summary, subtitle and long description fields. Sentry's build copies its remote MCP configuration and README into the portable package root. Both vendors also ship skills for their workflows. OpenAI supports a hosted MCP on its own. Linear's entry in OpenAI's examples illustrates the supported Codex compatibility layout with `.codex-plugin/plugin.json` and `.mcp.json`. [Stripe package](https://github.com/stripe/ai/tree/6a71a48307fbae89b1b8dc414c2e040a9e633606/providers/agent-plugins/plugin) · [Sentry build](https://github.com/getsentry/sentry-for-ai/blob/9e5e851780c97bfe188c5b15382cd373c15127fb/src/plugins/agent-plugin/build.sh) · [Linear example](https://github.com/openai/plugins/tree/981b02c0c44058b595f3b4180002c3ae3c806d40/plugins/linear)

## Build and preview

Run these commands from a standalone service checkout, or from `serp/` or `suno/` in the monorepo. CI uses Codex CLI 0.172.0. The verifier installs the extracted ZIP in a temporary local marketplace and checks the installed files and enabled state.

```sh
out=$(mktemp -d)
python3 openai/ci/build.py . "$out"
python3 openai/ci/verify_install.py "$out"/*.zip
```

Edit the files in `<service>/openai/` in this repository. The build copies the service's existing product artwork from `vscode/icon.png` into the ZIP and includes the service-specific user guide and license. The packages contain the remote connection and listing metadata. Both use the tools maintained by their existing service. They need no bundled Skill, local executable, directory catalog or personal API key.

The ordinary PR CI previews changed services that contain an `openai/plugin.json`. It exports the service tree and installs its ZIP with an isolated Codex profile. [PR checks](../.github/workflows/ci.yaml)

On a push to `MCPs/main`, the existing sync workflow compares the before and after commits, reads the service mappings and copies each changed service directory to its child repository root. For example, `serp/openai/plugin.json` becomes `SerpMCP/openai/plugin.json`. The same copy installs `.github/workflows/openai-plugin.yml` in each child. The bot pushes to the child’s `main`; when a packaged input or its release workflow changes, that child builds, validates, installs and publishes its own ZIP and checksum. A manual sync can target `serp` or `suno` for repair. [Mappings](../sync.yaml) · [Sync workflow](../.github/workflows/sync-to-repos.yml) · [Google Search release workflow](../serp/.github/workflows/openai-plugin.yml) · [Suno release workflow](../suno/.github/workflows/openai-plugin.yml)

Increment the manifest version when changing the ZIP contents, using `YYYY.MDD.build` (for example `2026.1206.1`). Published tags are immutable. A rerun checks existing bytes and resumes interrupted draft uploads. Run the child repository's **Release Google Search for OpenAI** or **Release Suno for OpenAI** workflow on `main` to retry. The previous release ZIP remains available.

## Submit each package to OpenAI

1. In the [Plugins portal](https://platform.openai.com/plugins), select the verified Ace organization and check for an existing entry before uploading. Upload each service's ZIP separately. The public listing name and publisher are separate fields.
2. Connect the remote server, complete the domain challenge on the host specified by the portal, and check the saved OAuth configuration. The public endpoint advertises dynamic registration, PKCE S256 and `mcp:access`. The published 1.0.0 transport schema omits per-server extensions. CI validates the original MCP file against that schema with the documented OpenAI extension enabled for HTTP and checks the OAuth settings and endpoint against this service’s published MCP configuration. [Authentication reference](https://developers.openai.com/plugins/build/plugins#configure-mcp-authentication)
3. Inspect the tools discovered by the portal. These packages connect the existing full servers. SERP exposes web, image, news, video, maps, places and reference tools. Suno also exposes upload, persona, project and editing operations. After deploying the Suno server from this change, verify that the scan picks up the explicit read-only, destructive and open-world hints. Check the project tool’s typed create, edit and removal operations with the reviewer. Confirm search data distribution rights, service branding and metered account entitlements for each submission. [Plugin guidelines](https://developers.openai.com/plugins/plugin-guidelines)
4. Use a dedicated reviewer account to execute the five positive and three negative cases in each manifest. Supply the sign-in details privately and add an accessible recording. Verify the returned source links for SERP and a completed track from the original Suno task. Record reviewer results and actual Ace usage separately from the package checks.
5. Select **Submit for review**. After approval select **Publish plugin** and record each public listing URL. Subsequent eligible hosted tool changes are scanned daily. Upload an updated ZIP on the existing entry for listing, artwork or bundled content changes. [Official submission and update guide](https://developers.openai.com/plugins/deploy/submission)

Existing author-catalog installations of [Google Search](https://github.com/AceDataCloud/Skills/tree/main/platforms/codex/plugins/google-search) and [Suno](https://github.com/AceDataCloud/SunoCodex) keep their previous IDs and installation paths. Users can select the new listings once published. These candidate ZIPs do not migrate existing installs automatically.
