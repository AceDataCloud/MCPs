# Google Search and Suno for OpenAI Plugins

Both packages connect one hosted MCP using Ace Data Cloud OAuth. After public approval and publication, users can find the display name in the shared ChatGPT and Codex Plugins directory, install the plugin and connect their Ace account. GitHub repository names are only relevant to maintainers. These packages can be previewed from a local Codex catalog while public review is pending.

| Directory name | Package ID | Source | Synchronized repository | Example |
| --- | --- | --- | --- | --- |
| Google Search | `ace-google-serp` | [serp/openai](../serp/openai) | [SerpMCP](https://github.com/AceDataCloud/SerpMCP) | Compare British and German news coverage of the same topic over the past week and cite results from each market. |
| Suno | `ace-suno` | [suno/openai](../suno/openai) | [SunoMCP](https://github.com/AceDataCloud/SunoMCP) | Generate an original instrumental once, then check the original task for completed tracks. |

## Build and preview

From the monorepo root, run the following for either service. Codex CLI 0.172.0 is used in CI. The verifier installs the extracted ZIP in a temporary local marketplace and checks the installed files and enabled state.

```sh
service=serp
out=$(mktemp -d)
python3 .github/actions/openai-plugin/build.py "$service" "$out"
python3 scripts/verify_openai_plugin_install.py "$out"/*.zip
```

Edit the files in `<service>/openai/` in this repository. The build copies the service's existing product artwork from `vscode/icon.png` into the ZIP and includes the license. The packages contain the remote connection and listing metadata. Both use the tools maintained by their existing service. They need no bundled Skill, local executable, directory catalog or personal API key.

The PR workflow attaches a ZIP and SHA-256 checksum for each service. After sync to the service repository, changes to the package or artwork trigger its GitHub Release. Increment the manifest version when changing the ZIP contents, using `YYYY.MDD.build` (for example `2026.1206.1`). Published tags are immutable. A rerun checks existing bytes and resumes interrupted draft uploads. Run the child repository's **Release OpenAI plugin** workflow on `main` to retry. The previous release ZIP remains available.

## Submit each package to OpenAI

1. In the [Plugins portal](https://platform.openai.com/plugins), select the verified Ace organization and check for an existing entry before uploading. Upload each service's ZIP separately. The public listing name and publisher are separate fields.
2. Connect the remote server, complete the domain challenge on the host specified by the portal, and check the saved OAuth configuration. The public endpoint advertises dynamic registration, PKCE S256 and `mcp:access`. The portable transport schema currently omits per-server extensions, so CI validates the transport fields against that schema and the documented OpenAI OAuth extension separately. The uploaded ZIP retains the full extension. [Authentication reference](https://developers.openai.com/plugins/build/plugins#configure-mcp-authentication)
3. Inspect the tools discovered by the portal. These packages connect the existing full servers. SERP exposes web, image, news, video, maps, places and reference tools. Suno also exposes upload, persona, project and editing operations. After deploying the Suno server from this change, verify that the scan picks up the explicit read-only, destructive and open-world hints. Check the project tool’s typed create, edit and removal operations with the reviewer. Confirm search data distribution rights, service branding and metered account entitlements for each submission. [Plugin guidelines](https://developers.openai.com/plugins/plugin-guidelines)
4. Use a dedicated reviewer account to execute the five positive and three negative cases in each manifest. Supply the sign-in details privately and add an accessible recording. Verify the returned source links for SERP and a completed track from the original Suno task. Record reviewer results and actual Ace usage separately from the package checks.
5. Select **Submit for review**. After approval select **Publish plugin** and record each public listing URL. Subsequent eligible hosted tool changes are scanned daily. Upload an updated ZIP on the existing entry for listing, artwork or bundled content changes. [Official submission and update guide](https://developers.openai.com/plugins/deploy/submission)

Existing author-catalog installations of [Google Search](https://github.com/AceDataCloud/Skills/tree/main/platforms/codex/plugins/google-search) and [Suno](https://github.com/AceDataCloud/SunoCodex) keep their previous IDs and installation paths. Users can select the new listings once published. These candidate ZIPs do not migrate existing installs automatically.
