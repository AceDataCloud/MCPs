# AceDataCloud MCPs

Use these Model Context Protocol (MCP) servers to connect a compatible client to Ace Data Cloud services. Choose a server below for its tools, connection details and examples.

[Service directory](#servers) · [Connect to a server](#connect-to-a-server) · [Client integrations](#client-integrations)

For operators, see [Hosted MCP token exchange](docs/hosted-token-exchange.md) for the optional OAuth migration and its compatibility checks.

## Servers

| Directory | Standalone Repo | PyPI Package | Category | Documentation |
|---|---|---|---|---|
| `acemusic/` | [AceMusicMCP](https://github.com/AceDataCloud/AceMusicMCP) | [mcp-acemusic](https://pypi.org/project/mcp-acemusic/) | Music | [Documentation](https://platform.acedata.cloud/documents/mcp-acemusic?utm_source=github) |
| `acedatacloud/` | [AceDataCloudMCP](https://github.com/AceDataCloud/AceDataCloudMCP) | [mcp-acedatacloud](https://pypi.org/project/mcp-acedatacloud/) | Account | [Documentation](https://platform.acedata.cloud/documents/acedatacloud-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `claude/` | [ClaudeMCP](https://github.com/AceDataCloud/ClaudeMCP) | [mcp-claude](https://pypi.org/project/mcp-claude/) | Chat | [Documentation](https://platform.acedata.cloud/documents/claude?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `dreamina/` | [DreaminaMCP](https://github.com/AceDataCloud/DreaminaMCP) | [mcp-dreamina](https://pypi.org/project/mcp-dreamina/) | Video | [Documentation](https://platform.acedata.cloud/documents/dreamina?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `face/` | [FaceTransformMCP](https://github.com/AceDataCloud/FaceTransformMCP) | [mcp-face-transform](https://pypi.org/project/mcp-face-transform/) | Vision | [Service details](https://platform.acedata.cloud/services/8efa1d83-9b75-4562-b44a-af95ce563d05?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `fish/` | [FishMCP](https://github.com/AceDataCloud/FishMCP) | [mcp-fish](https://pypi.org/project/mcp-fish/) | Audio | [Documentation](https://platform.acedata.cloud/documents/fish-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `flux/` | [FluxMCP](https://github.com/AceDataCloud/FluxMCP) | [mcp-flux-pro](https://pypi.org/project/mcp-flux-pro/) | Image | [Documentation](https://platform.acedata.cloud/documents/flux-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `hailuo/` | [HailuoMCP](https://github.com/AceDataCloud/HailuoMCP) | [mcp-hailuo](https://pypi.org/project/mcp-hailuo/) | Video | [Documentation](https://platform.acedata.cloud/documents/hailuo-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `happyhorse/` | [HappyHorseMCP](https://github.com/AceDataCloud/HappyHorseMCP) | [mcp-happyhorse](https://pypi.org/project/mcp-happyhorse/) | Video | [Documentation](https://platform.acedata.cloud/documents/happyhorse-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `kling/` | [KlingMCP](https://github.com/AceDataCloud/KlingMCP) | [mcp-kling](https://pypi.org/project/mcp-kling/) | Video | [Documentation](https://platform.acedata.cloud/documents/kling-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `luma/` | [LumaMCP](https://github.com/AceDataCloud/LumaMCP) | [mcp-luma](https://pypi.org/project/mcp-luma/) | Video | [Documentation](https://platform.acedata.cloud/documents/luma-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `maestro/` | [MaestroMCP](https://github.com/AceDataCloud/MaestroMCP) | [mcp-maestro](https://pypi.org/project/mcp-maestro/) | Video Production | [Documentation](https://platform.acedata.cloud/documents/maestro-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `midjourney/` | [MidjourneyMCP](https://github.com/AceDataCloud/MidjourneyMCP) | [mcp-midjourney](https://pypi.org/project/mcp-midjourney/) | Image | [Service details](https://platform.acedata.cloud/services/d87e5e99-b797-4ade-9e73-b896896b0461?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `nanobanana/` | [NanoBananaMCP](https://github.com/AceDataCloud/NanoBananaMCP) | [mcp-nanobanana-pro](https://pypi.org/project/mcp-nanobanana-pro/) | Image | [Documentation](https://platform.acedata.cloud/documents/nano-banana-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `producer/` | [ProducerMCP](https://github.com/AceDataCloud/ProducerMCP) | [mcp-producer](https://pypi.org/project/mcp-producer/) | Music | [Documentation](https://platform.acedata.cloud/documents/producer-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `seedance/` | [SeedanceMCP](https://github.com/AceDataCloud/SeedanceMCP) | [mcp-seedance](https://pypi.org/project/mcp-seedance/) | Video | [Documentation](https://platform.acedata.cloud/documents/seedance-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `qwen-image/` | [QwenImageMCP](https://github.com/AceDataCloud/QwenImageMCP) | [mcp-qwen-image](https://pypi.org/project/mcp-qwen-image/) | Image | [Documentation](https://platform.acedata.cloud/documents/qwen-image-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `seedream/` | [SeedreamMCP](https://github.com/AceDataCloud/SeedreamMCP) | [mcp-seedream-pro](https://pypi.org/project/mcp-seedream-pro/) | Image | [Documentation](https://platform.acedata.cloud/documents/seedream-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `serp/` | [SerpMCP](https://github.com/AceDataCloud/SerpMCP) | [mcp-serp](https://pypi.org/project/mcp-serp/) | Search | [Documentation](https://platform.acedata.cloud/documents/serp-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `shorturl/` | [ShortURLMCP](https://github.com/AceDataCloud/ShortURLMCP) | [mcp-shorturl](https://pypi.org/project/mcp-shorturl/) | Utility | [Documentation](https://platform.acedata.cloud/documents/short-url-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `localization/` | [LocalizationMCP](https://github.com/AceDataCloud/LocalizationMCP) | [mcp-localization](https://pypi.org/project/mcp-localization/) | Utility | [Documentation](https://platform.acedata.cloud/documents/localization/translate?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `suno/` | [SunoMCP](https://github.com/AceDataCloud/SunoMCP) | [mcp-suno](https://pypi.org/project/mcp-suno/) | Music | [Documentation](https://platform.acedata.cloud/documents/suno-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `tripo/` | [TripoMCP](https://github.com/AceDataCloud/TripoMCP) | [mcp-tripo](https://pypi.org/project/mcp-tripo/) | 3D | [Documentation](https://platform.acedata.cloud/documents/tripo-mcp?utm_source=github) |
| `veo/` | [VeoMCP](https://github.com/AceDataCloud/VeoMCP) | [mcp-veo](https://pypi.org/project/mcp-veo/) | Video | [Documentation](https://platform.acedata.cloud/documents/veo-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `wan/` | [WanMCP](https://github.com/AceDataCloud/WanMCP) | [mcp-wan](https://pypi.org/project/mcp-wan/) | Video | [Documentation](https://platform.acedata.cloud/documents/wan-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `aichat/` | [AiChatMCP](https://github.com/AceDataCloud/AiChatMCP) | [mcp-aichat](https://pypi.org/project/mcp-aichat/) | Chat | [Documentation](https://platform.acedata.cloud/documents/aichat-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `hcaptcha/` | [HCaptchaMCP](https://github.com/AceDataCloud/HCaptchaMCP) | [mcp-hcaptcha](https://pypi.org/project/mcp-hcaptcha/) | CAPTCHA | [Service details](https://platform.acedata.cloud/services/018c653e-4f1b-433f-82f9-732ef2767040?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `image2text/` | [Image2TextMCP](https://github.com/AceDataCloud/Image2TextMCP) | [mcp-image2text](https://pypi.org/project/mcp-image2text/) | OCR | [Service details](https://platform.acedata.cloud/services/2aaa7faf-099e-410e-82f3-8d78170f25bb?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `recaptcha/` | [RecaptchaMCP](https://github.com/AceDataCloud/RecaptchaMCP) | [mcp-recaptcha](https://pypi.org/project/mcp-recaptcha/) | CAPTCHA | [Service details](https://platform.acedata.cloud/services/485cc5ca-7f1e-48e5-944e-1fe82b4637e8?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `turnstile/` | [TurnstileMCP](https://github.com/AceDataCloud/TurnstileMCP) | [mcp-turnstile](https://pypi.org/project/mcp-turnstile/) | CAPTCHA | [Documentation](https://platform.acedata.cloud/documents/turnstile?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `discord-bot/` | [DiscordBotMCP](https://github.com/AceDataCloud/DiscordBotMCP) | [mcp-discord-bot](https://pypi.org/project/mcp-discord-bot/) | Messaging | [Documentation](https://platform.acedata.cloud/documents/development_discord_bot?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `glm/` | [GLMMCP](https://github.com/AceDataCloud/GLMMCP) | [mcp-glm](https://pypi.org/project/mcp-glm/) | Chat | [Documentation](https://platform.acedata.cloud/documents/glm-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `grok/` | [GrokMCP](https://github.com/AceDataCloud/GrokMCP) | [mcp-grok](https://pypi.org/project/mcp-grok/) | Video | [Documentation](https://platform.acedata.cloud/documents/grok-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `minimax/` | [MinimaxMCP](https://github.com/AceDataCloud/MinimaxMCP) | [mcp-minimax](https://pypi.org/project/mcp-minimax/) | Chat & Video | [Documentation](https://platform.acedata.cloud/documents/minimax-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `openai/` | [OpenAIMCP](https://github.com/AceDataCloud/OpenAIMCP) | [mcp-openai-pro](https://pypi.org/project/mcp-openai-pro/) | AI APIs | [Documentation](https://platform.acedata.cloud/documents/openai-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| `webextrator/` | [WebExtratorMCP](https://github.com/AceDataCloud/WebExtratorMCP) | [mcp-webextrator](https://pypi.org/project/mcp-webextrator/) | Web & Data | [Documentation](https://platform.acedata.cloud/documents/webextrator-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |

## Connect to a server

Each service README describes its supported connection methods. For the verified hosted servers, add the HTTPS MCP URL and use your client's OAuth flow, or use an API credential only when an explicit Bearer header is needed. Local stdio packages need an API credential even though the server process runs on your machine. [Suno](suno/README.md) shows the full music-generation flow; other READMEs use their own endpoint and tool names.

Two exceptions matter: [AceDataCloudMCP](acedatacloud/README.md) manages the account and uses a **platform token**, while [DiscordBotMCP](discord-bot/README.md) connects to a user's deployed Discord Agent Proxy and uses that proxy's URL and token. Dreamina provides a local stdio package. hCaptcha, Image2Text, reCAPTCHA and Turnstile document local setup.

## Obtain the right credential

For generation/search API keys, follow the illustrated [application-key steps](suno/README.md#api-token-hosted-server): register or sign in, open General Application and copy its API key, then store it in your client. Check service access, limits and balance before your first request.

Trial accounts can submit concurrent requests, subject to balance, key limits and API rate limits. Pending Credits reservations can reduce the available balance. After a timeout, query the original task rather than submitting it again. See [concurrency and Credits reservations](acedatacloud/README.md#concurrency-and-credits-reservations).

The account-management server uses [Account Tokens](https://platform.acedata.cloud/console/platform-tokens?utm_source=github&utm_medium=referral&utm_campaign=evergreen) instead; see its [creation steps](acedatacloud/README.md#explicit-platform-token). Hosted OAuth users follow browser sign-in instead of copying a key. The Discord Agent Proxy uses the URL and token issued by that deployment, as explained in [its prerequisites](discord-bot/README.md#prerequisites).

## Service discovery in the official MCP Registry

Suno, Seedance, HappyHorse and Nano Banana keep their existing independent Registry entries and packages. Each listing uses the product name as its display title. The Registry namespace and repository identify Ace Data Cloud as the publisher. The canonical `scripts/mcp_catalog.json` supplies Registry titles, descriptions, icons and profile metadata. Run `python3 -m scripts.registry_metadata --check` to check the projection, or omit `--check` to refresh it. Website destinations use the existing documentation catalog and current marketing link contract.

The [GPT Image profile](openai/GPT_IMAGE.md) exposes five image and task tools. Its [dedicated MCP Registry entry](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.AceDataCloud%2Fmcp-gpt-image/versions/latest) provides the hosted HTTPS endpoint and the current `mcp-openai-pro --profile gpt-image` stdio configuration.

The official Registry is a metadata directory, not a default LLM provider selector. Its current search matches server names; a display title does not add spaced search aliases. Downstream catalogs may render titles/icons and provide richer search, but their ingestion and actual client installation must be checked separately.

Runtime `initialize.serverInfo.icons` is a separate projection. Only catalog
entries with `runtime_icon` opt in: `"registry"` reuses that service's canonical
Registry asset, while an explicit icon supports a generic server without
borrowing a profile's identity. Run `python3 -m scripts.runtime_metadata`
(`--check` checks drift) and commit the generated `core/server.py` icon edits.
This changes neither server names/tools nor Registry manifests, Smithery server
cards or listing metadata. Valid protocol metadata does not prove that a client
has fetched or rendered the image.

## Client integrations

[Claude plugins](#claude-plugins) · [FastGPT workflow tools](#fastgpt-workflow-tools) · [Gemini CLI](#gemini-cli) · [GitHub Copilot plugins](#github-copilot-plugins) · [Goose](#goose) · [Grok Build](#grok-build) · [LangBot Space](#langbot-space) · [Zed](#zed)

### Claude plugins

Once a plugin is available in the Claude directory, users select it under **Customize → Plugins**, choose **Add**, then authorize Ace under **Connectors**. The plugin supplies the hosted URL. Users can also add that URL directly as a custom connector. [Claude's bundled connector guide](https://claude.com/docs/plugins/overview#bundled-connectors)

For developers installing from our own Claude Code marketplaces, use the corresponding repository and plugin ID.

| Plugin | Add the marketplace in Claude Code | Install the plugin |
| --- | --- | --- |
| [Google Search](serp/claude/README.md) | `/plugin marketplace add AceDataCloud/SerpMCP` | `/plugin install ace-google-serp@acedatacloud-serp` |
| [Suno](suno/claude/README.md) | `/plugin marketplace add AceDataCloud/SunoMCP` | `/plugin install ace-suno@acedatacloud-suno` |
| [ACE Music](acemusic/claude/README.md) | `/plugin marketplace add AceDataCloud/AceMusicMCP` | `/plugin install ace-music@acedatacloud-acemusic` |
| [Fish Audio](fish/claude/README.md) | `/plugin marketplace add AceDataCloud/FishMCP` | `/plugin install ace-fish-audio@acedatacloud-fish` |
| [GPT Image](openai/claude/README.md) | `/plugin marketplace add AceDataCloud/OpenAIMCP` | `/plugin install ace-gpt-image@acedatacloud-openai` |
| [Nano Banana](nanobanana/claude/README.md) | `/plugin marketplace add AceDataCloud/NanoBananaMCP` | `/plugin install ace-nano-banana@acedatacloud-nanobanana` |
| [Midjourney](midjourney/claude/README.md) | `/plugin marketplace add AceDataCloud/MidjourneyMCP` | `/plugin install ace-midjourney@acedatacloud-midjourney` |
| [Seedream](seedream/claude/README.md) | `/plugin marketplace add AceDataCloud/SeedreamMCP` | `/plugin install ace-seedream@acedatacloud-seedream` |
| [Qwen Image](qwen-image/claude/README.md) | `/plugin marketplace add AceDataCloud/QwenImageMCP` | `/plugin install ace-qwen-image@acedatacloud-qwen-image` |
| [HappyHorse](happyhorse/claude/README.md) | `/plugin marketplace add AceDataCloud/HappyHorseMCP` | `/plugin install ace-happyhorse@acedatacloud-happyhorse` |
| [Seedance](seedance/claude/README.md) | `/plugin marketplace add AceDataCloud/SeedanceMCP` | `/plugin install ace-seedance@acedatacloud-seedance` |
| [Wan](wan/claude/README.md) | `/plugin marketplace add AceDataCloud/WanMCP` | `/plugin install ace-wan@acedatacloud-wan` |
| [Kling](kling/claude/README.md) | `/plugin marketplace add AceDataCloud/KlingMCP` | `/plugin install ace-kling@acedatacloud-kling` |
| [MiniMax](minimax/claude/README.md) | `/plugin marketplace add AceDataCloud/MinimaxMCP` | `/plugin install ace-minimax@acedatacloud-minimax` |
| [Veo](veo/claude/README.md) | `/plugin marketplace add AceDataCloud/VeoMCP` | `/plugin install ace-veo@acedatacloud-veo` |
| [Flux](flux/claude/README.md) | `/plugin marketplace add AceDataCloud/FluxMCP` | `/plugin install ace-flux@acedatacloud-flux` |
| [Grok Video](grok/claude/README.md) | `/plugin marketplace add AceDataCloud/GrokMCP` | `/plugin install ace-grok-video@acedatacloud-grok` |
| [Face Transform](face/claude/README.md) | `/plugin marketplace add AceDataCloud/FaceTransformMCP` | `/plugin install ace-face-transform@acedatacloud-face` |

Each plugin loads the service's hosted MCP over OAuth. Edit its files in `<service>/claude/`. Bump the manifest version when changing shipped files, using the VS Code date format (for example, `2026.1206.0` then `2026.1206.1`). The existing sync copies each service directory, including its full release workflow, to its public mirror. On a plugin update, that mirror validates and installs its own plugin, then publishes a verified ZIP to its own GitHub Releases. [Google Search release workflow](serp/.github/workflows/claude-plugin.yml) · [Suno release workflow](suno/.github/workflows/claude-plugin.yml)

Claude Code users can enable marketplace auto-updates or run `claude plugin marketplace update <marketplace>` followed by `claude plugin update <plugin>@<marketplace>`.

The repository registered with `marketplace add` needs `.claude-plugin/marketplace.json` at its root. Each service's copy points to its `./claude` plugin folder, which has its own `.claude-plugin/plugin.json` and `.mcp.json`. Users can also connect to the hosted URL directly as a custom connector. [Claude Code marketplace format](https://code.claude.com/docs/en/plugin-marketplaces)

For Google Search, the [submission fields and production test evidence](.github/claude-directory/google-search.md) cover the connector and paired plugin. The [directory policy](https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy) excludes AI music, speech and video generation unless Anthropic gives written permission. Image generation has a limited design-only exception. The Ace marketplaces distribute the service plugins independently.

For eligible services, check existing submissions in the Ace publishing organization, then submit or reuse the MCP connector. Submit the plugin bundle from the service mirror, branch `main`, folder `claude`, using the same MCP URL. Pair the listings in the developer portal and configure its GitHub push webhook for updates. The first version requires review. Later versions follow the listing's publishing settings. [Developer portal](https://claude.ai/directory/manage) · [Plugin submission](https://claude.com/docs/plugins/submit) · [Connector submission](https://claude.com/docs/connectors/building/submission)

### FastGPT workflow tools

Install a service in **Workspace → System Tools → Install tools → Install from Marketplace**. Search for its name and choose the plugin published by **Ace Data Cloud**. Each guide shows where to get an Ace application key, which tools to connect and how to read the result. [Open FastGPT Marketplace](https://cloud.fastgpt.io/config/tool/marketplace)

| Workflow | Illustrated guides (English and 简体中文) |
| --- | --- |
| Audio | [Suno](suno/fastgpt/README.md) ([中文](suno/fastgpt/README_zh_CN.md)) · [ACE Music](acemusic/fastgpt/README.md) ([中文](acemusic/fastgpt/README_zh_CN.md)) · [Fish Audio](fish/fastgpt/README.md) ([中文](fish/fastgpt/README_zh_CN.md)) |
| Images | [GPT Image](openai/fastgpt/README.md) ([中文](openai/fastgpt/README_zh_CN.md)) · [Nano Banana](nanobanana/fastgpt/README.md) ([中文](nanobanana/fastgpt/README_zh_CN.md)) · [Midjourney](midjourney/fastgpt/README.md) ([中文](midjourney/fastgpt/README_zh_CN.md)) · [Seedream](seedream/fastgpt/README.md) ([中文](seedream/fastgpt/README_zh_CN.md)) · [Qwen Image](qwen-image/fastgpt/README.md) ([中文](qwen-image/fastgpt/README_zh_CN.md)) · [Flux](flux/fastgpt/README.md) ([中文](flux/fastgpt/README_zh_CN.md)) |
| Video | [HappyHorse](happyhorse/fastgpt/README.md) ([中文](happyhorse/fastgpt/README_zh_CN.md)) · [Seedance](seedance/fastgpt/README.md) ([中文](seedance/fastgpt/README_zh_CN.md)) · [Wan](wan/fastgpt/README.md) ([中文](wan/fastgpt/README_zh_CN.md)) · [Kling](kling/fastgpt/README.md) ([中文](kling/fastgpt/README_zh_CN.md)) · [MiniMax](minimax/fastgpt/README.md) ([中文](minimax/fastgpt/README_zh_CN.md)) · [Veo](veo/fastgpt/README.md) ([中文](veo/fastgpt/README_zh_CN.md)) · [Grok Video](grok/fastgpt/README.md) ([中文](grok/fastgpt/README_zh_CN.md)) |
| Search | [Google Search](serp/fastgpt/README.md) ([中文](serp/fastgpt/README_zh_CN.md)) |

Edit the native plugin and its guides under `<service>/fastgpt/`. The service MCP repositories link here. For example, [SunoMCP](https://github.com/AceDataCloud/SunoMCP) distributes the MCP server, while [suno/fastgpt](suno/fastgpt) contains the FastGPT nodes. The [package workflow](.github/workflows/fastgpt.yml) publishes versioned GitHub Releases from this monorepo. Submit each updated version and source revision to the [FastGPT community registry](https://github.com/labring/fastgpt-community-plugins#add-a-community-plugin) for marketplace review.

### Gemini CLI

Install the extension from the public MCP repository for your service. For example, run `gemini extensions install https://github.com/AceDataCloud/SunoMCP`. In a Gemini CLI session, run `/mcp auth suno` to sign in and `/mcp list` to see its tools. Each extension has its own server name and first-use instructions. [Suno](suno/README.md#use-suno-in-gemini-cli) · [Google Search](serp/README.md#use-google-search-in-gemini-cli)

### GitHub Copilot plugins

Register the Ace Data Cloud marketplace once with `copilot plugin marketplace add AceDataCloud/MCPs`, then install the services you use.

| Service | Install in Copilot CLI |
| --- | --- |
| [ACE Music](acemusic/github-copilot/README.md) | `copilot plugin install ace-music@acedatacloud` |
| [Face Transform](face/github-copilot/README.md) | `copilot plugin install face-transform@acedatacloud` |
| [Fish Audio](fish/github-copilot/README.md) | `copilot plugin install fish-audio@acedatacloud` |
| [Flux](flux/github-copilot/README.md) | `copilot plugin install flux@acedatacloud` |
| [Google Search](serp/github-copilot/README.md) | `copilot plugin install google-search@acedatacloud` |
| [GPT Image](openai/github-copilot/README.md) | `copilot plugin install gpt-image@acedatacloud` |
| [Grok Video](grok/github-copilot/README.md) | `copilot plugin install grok-video@acedatacloud` |
| [HappyHorse](happyhorse/github-copilot/README.md) | `copilot plugin install happyhorse@acedatacloud` |
| [Kling](kling/github-copilot/README.md) | `copilot plugin install kling@acedatacloud` |
| [Midjourney](midjourney/github-copilot/README.md) | `copilot plugin install midjourney@acedatacloud` |
| [MiniMax](minimax/github-copilot/README.md) | `copilot plugin install minimax@acedatacloud` |
| [Nano Banana](nanobanana/github-copilot/README.md) | `copilot plugin install nano-banana@acedatacloud` |
| [Qwen Image](qwen-image/github-copilot/README.md) | `copilot plugin install qwen-image@acedatacloud` |
| [Seedance](seedance/github-copilot/README.md) | `copilot plugin install seedance@acedatacloud` |
| [Seedream](seedream/github-copilot/README.md) | `copilot plugin install seedream@acedatacloud` |
| [Suno](suno/github-copilot/README.md) | `copilot plugin install suno@acedatacloud` |
| [Veo](veo/github-copilot/README.md) | `copilot plugin install veo@acedatacloud` |
| [Wan](wan/github-copilot/README.md) | `copilot plugin install wan@acedatacloud` |

Each service owns its `github-copilot/plugin.json`, `service.json` and `skills/`. Run `python3 scripts/sync_copilot_plugins.py` after editing a manifest to regenerate the shared and service marketplace entries and stdio bridges. Each synchronized service repository publishes a versioned ZIP on GitHub Releases.

### Goose

Use the official MCP Registry to install [Veo](veo/goose/README.md), [Google Search](serp/goose/README.md), [Seedream](seedream/goose/README.md), or [Wan](wan/goose/README.md) in Goose. The guides cover the local package and the hosted OAuth extension.

### Grok Build

These 18 service plugins follow the Dify product names. Dify also has a unified model provider (Ace Data Cloud) and a combined tool collection (Ace Media and Tools). Edit each Grok Build guide in the MCP service directory that implements its tools. When a guide changes, copy it to the skill path in its existing marketplace submission.

| Service | Marketplace submission | Skill path inside the submitted plugin |
|---|---|---|
| [ACE Music](acemusic/grok-build/SKILL.md) | [cursor/plugins#1377](https://github.com/cursor/plugins/pull/1377) | `skills/ace-music/SKILL.md` |
| [Face Transform](face/grok-build/SKILL.md) | [cursor/plugins#556](https://github.com/cursor/plugins/pull/556) | `skills/face-transform/SKILL.md` |
| [Fish Audio](fish/grok-build/SKILL.md) | [cursor/plugins#550](https://github.com/cursor/plugins/pull/550) | `skills/fish-audio/SKILL.md` |
| [Flux](flux/grok-build/SKILL.md) | [cursor/plugins#558](https://github.com/cursor/plugins/pull/558) | `skills/flux/SKILL.md` |
| [Google Search](serp/grok-build/SKILL.md) | [cursor/plugins#554](https://github.com/cursor/plugins/pull/554) | `skills/google-search/SKILL.md` |
| [GPT Image](openai/grok-build/SKILL.md) | [cursor/plugins#548](https://github.com/cursor/plugins/pull/548) | `skills/gpt-image/SKILL.md` |
| [Grok Video](grok/grok-build/SKILL.md) | [cursor/plugins#555](https://github.com/cursor/plugins/pull/555) | `skills/grok-video/SKILL.md` |
| [HappyHorse](happyhorse/grok-build/SKILL.md) | [cursor/plugins#552](https://github.com/cursor/plugins/pull/552) | `skills/happy-horse/SKILL.md` |
| [Kling](kling/grok-build/SKILL.md) | [cursor/plugins#561](https://github.com/cursor/plugins/pull/561) | `skills/kling/SKILL.md` |
| [Midjourney](midjourney/grok-build/SKILL.md) | [cursor/plugins#557](https://github.com/cursor/plugins/pull/557) | `skills/midjourney/SKILL.md` |
| [MiniMax](minimax/grok-build/SKILL.md) | [cursor/plugins#559](https://github.com/cursor/plugins/pull/559) | `skills/minimax-h3/SKILL.md` |
| [Nano Banana](nanobanana/grok-build/SKILL.md) | [cursor/plugins#562](https://github.com/cursor/plugins/pull/562) | `skills/nano-banana/SKILL.md` |
| [Qwen Image](qwen-image/grok-build/SKILL.md) | [cursor/plugins#564](https://github.com/cursor/plugins/pull/564) | `skills/qwen-image/SKILL.md` |
| [Seedance](seedance/grok-build/SKILL.md) | [cursor/plugins#549](https://github.com/cursor/plugins/pull/549) | `skills/seedance/SKILL.md` |
| [Seedream](seedream/grok-build/SKILL.md) | [cursor/plugins#551](https://github.com/cursor/plugins/pull/551) | `skills/seedream/SKILL.md` |
| [Suno](suno/grok-build/SKILL.md) | [cursor/plugins#547](https://github.com/cursor/plugins/pull/547) | `skills/suno-music/SKILL.md` |
| [Veo](veo/grok-build/SKILL.md) | [cursor/plugins#553](https://github.com/cursor/plugins/pull/553) | `skills/veo/SKILL.md` |
| [Wan](wan/grok-build/SKILL.md) | [cursor/plugins#560](https://github.com/cursor/plugins/pull/560) | `skills/wan/SKILL.md` |

The plugin manifest and MCP connection settings are maintained in those submissions. The [Grok Build index](https://github.com/AceDataCloud/Skills/blob/main/platforms/grok-build/index.json) tracks marketplace review.

### LangBot Space

Each [LangBot Space listing](langbot/) has a Markdown file named after its existing Space slug. This text is the service’s README in the marketplace. To update a live listing from the connected server, choose **Update existing** in Share to Space, select the existing item, and use that file as its README. Preview the configuration and required inputs before sending it for review. [LangBot sharing guide](https://github.com/langbot-app/LangBot/blob/master/docs/en/usage/mcp/readme.mdx#share-to-langbot-space)

[LangBot MCP candidates](langbot/candidates/README.md) provides native remote setup and draft Space metadata for HappyHorse, Midjourney, Seedream, Wan and GPT Image.

### Zed

[Connect media, search, chat, speech and utility tools in Zed](zed/README.md). Choose from 26 local service configurations and 25 hosted connections. The local GPT Image profile exposes five image tools.

## Publishing

[OpenAI Plugins for Google Search and Suno](docs/openai-plugins.md) includes the packages, local installation checks, and steps for submitting each hosted MCP to the shared ChatGPT and Codex directory.

[Ace Data Cloud Platform MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-acedatacloud) connects VS Code to the Ace Data Cloud management platform for accounts, applications and orders. Its source is in `acedatacloud/vscode/`. Install an individual service extension for media generation or search.

The [independent VS Code publisher](.github/workflows/publish-service-extensions.yml) builds selected service cards from this repository and checks their synchronized mirrors before uploading. The former [AceDataCloud Toolbox MCP](https://github.com/AceDataCloud/VSCodeMCP) is retired.

Each MCP is published to multiple channels automatically on every push to `main`:

| Channel | Status |
|---|---|
| [PyPI](https://pypi.org/) | Active servers published |
| [VS Code Marketplace](https://marketplace.visualstudio.com/) | Active extensions published |
| [JetBrains Marketplace](https://plugins.jetbrains.com/vendor/acedatacloud) | Per-plugin upload and approval; source sync does not imply public availability |
| [Smithery](https://smithery.ai/future) | Curated directory with direct server URLs. Managed connections and the publishing API closed on October 31, 2026. |
| [MCP Registry](https://registry.modelcontextprotocol.io/) | Active servers published |

Connect clients to the HTTPS MCP URL in each service’s documentation. For example, the Suno endpoint is `https://suno.mcp.acedata.cloud/mcp`. The [official MCP Registry](https://registry.modelcontextprotocol.io/) lists published server metadata.

Versioning uses **CalVer** (`YYYY.M.D.BUILD`), auto-generated at publish time.

## How It Works

### Sync Pipeline

PlatformBackend's daily ecosystem CronJob prepares incremental capability PRs
using a pinned Backend source. Existing CI and human review gate each update.
The previous dispatch/Copilot sync workflows are retired.

After a reviewed PR lands, `sync-to-repos.yml` distributes the affected packages
to their standalone repositories for publishing.

### Rules

- This monorepo is the **source of truth**. Do not edit standalone repos directly.
- The mapping between subdirectories and standalone repos is defined in [`sync.yaml`](sync.yaml).
- CI runs lint (`ruff`) and tests (`pytest`, Python 3.10/3.11/3.12) on every push and PR.

## Development

### Shared OAuth

The 24 servers in `SHARED_SERVERS` in [`scripts/sync_oauth.py`](scripts/sync_oauth.py) maintain
their identical OAuth implementation in [`shared/oauth.py`](shared/oauth.py).
Edit that source, then run:

```bash
python3 scripts/sync_oauth.py
python3 scripts/sync_oauth.py --check
python3 -m unittest scripts.test_sync_oauth -v
```

Commit the generated `core/oauth.py` copies together with the shared-source
change. CI rejects stale or manually changed copies; these per-server changes
also trigger the existing test, build, and standalone-repository sync matrices.
The copies are distribution artifacts: each server still runs and builds from
its own directory, with no new dependency or shared service to deploy.

`acedatacloud` keeps its PlatformToken flow. `happyhorse` keeps
its additional redirect validation and revoked-token tracking. `midjourney`
keeps its distinct callback and token exchange implementation. Suno retains its
pilot adapter. Packages in `LEGACY_SERVERS` retain their previous OAuth adapters
where hosted mappings are missing or the service has retired. The sync script only generates
`core/exchange.py` for `EXCHANGE_SERVERS` and checks the complete inventory
before writing. See [hosted exchange](docs/hosted-token-exchange.md) for the
activation order and compatibility boundary.

Hosted OAuth requests use canonical AuthBackend scopes: API-credential servers
request `profile:read`, `applications:read`, `applications:write`,
`credentials:read`, and `credentials:write`. The account-management server
requests the account scopes documented in [its authorization table](acedatacloud/README.md#hosted-oauth),
covering the tools as well as platform-token issuance. Its trusted OAuth
application must be synced by AuthBackend before rollout.

To run shared OAuth behavior tests, install `./suno[test]` in an isolated Python
environment (as the representative self-contained package), then run
`python -m pytest shared/test_oauth.py` from the repository root. Tests mock all
HTTP calls and do not require account credentials.

### Server development

```bash
cd <server>/
pip install -e ".[dev]"
pytest --cov=core --cov=tools
ruff check .
```

## Test discovery

Run `pytest` for shared behavior tests and
`python3 -m unittest` for repository
tooling tests. CI discovers both directories; new tests need no workflow edits.
Each MCP package keeps its existing `pytest` test-discovery configuration.

## Marketing links

The shared key-creation steps live in `scripts/token_onboarding.py`; marked sections are refreshed for each distribution channel, including the VS Code bundle. The same guide is rendered into each JetBrains `plugin.xml` description because Marketplace displays that descriptor rather than the repository README. Edit the surrounding package tutorial in `README.md`, then run `python3 scripts/marketing_readmes.py`.
Keep the service overview, MCP connection instructions and first tool check at the top of a service README. Add client-specific installation steps or links under **Client setup**. The same source generates `README.pypi.md`; the package metadata selects that file.
All active entries in `scripts/mcp_catalog.json` participate, including available
VS Code and JetBrains READMEs. Code examples and MCP/API
protocol URLs are not marketing links and remain unchanged.

Channel rules come from the `links` projection of the single
`PlatformBackend/config/marketing_attribution.json` source. Refresh that generated
snapshot using PlatformBackend's `scripts/export_marketing_contract.py --consumer
mcps --target /path/to/MCPs`. Service destinations stay in the existing MCP catalog.
A new service needs no AuthBackend, frontend or global-contract edit.

Tags use source `github`, `pypi`, `vscode` or `jetbrains_marketplace`,
medium `referral`, campaign `evergreen`, and content
`<service>_mcp_<readme|package|vscode|jetbrains>_<placement>`. A marketplace README
identifies its distribution artifact; UTM labels are not verified HTTP referrers.
CI's discovered unittest suite rejects stale generated files, wrong channels,
and missing package README inclusion. `python3 scripts/marketing_readmes.py --check`
can also be run directly. Package publication follows the existing release workflow.

## Daily capability updates

PlatformBackend `ecosystem.py` is the only scheduled coordinator.
One daily Kubernetes Job reviews Backend docs and API changes with Claude Code,
updates existing files, and creates or updates one reviewable PR per repository.
It never merges PRs or duplicates the Backend guide tree. Normal CI and review
remain required; publication and sub-repository mirroring run after merge.

## Hosted OAuth credential boundaries

Generation MCPs provision through PlatformBackend `/credentials/hosted-mcp/`.
The backend binds API permissions to the verified OAuth client and original grant;
MCP-supplied names or service selectors cannot widen that boundary. A new consent
gets a new credential; the legacy shared `OAuth MCP` credential is never reused.
Account MCP likewise creates a fresh grant-bound platform token. Credentials expire
with the upstream access authorization and require reauthorization; restarting a pod
does not renew them. Backend/Gateway grant readers and Auth migration 0090 must be
deployed first. Existing broad credentials are not automatically revoked by this PR.

## Telemetry

Every MCP server records one structured JSON log event for each tool
invocation. The `mcp_tool_call` event includes the server, tool, request and
client identifiers, transport, authentication mode, outcome, error type and
duration. Arguments, results, access tokens and authorization codes are never
included.

OAuth-enabled servers also record `mcp_oauth` events for authorization,
callback, code exchange, token issue, access validation and revocation. The
AceDataCloud management server records `mcp_upstream_request` events for its
platform API calls and forwards safe `X-MCP-*` correlation headers to the
platform edge.

Telemetry is enabled by default. Set `MCP_TELEMETRY_ENABLED=false` when
running a local server without telemetry. Credential and user identifiers use
truncated HMAC fingerprints. Set `MCP_TELEMETRY_HASH_KEY` or
`ACEDATACLOUD_TELEMETRY_HASH_KEY` to the shared analytics key when cross-service
aggregation is needed.
