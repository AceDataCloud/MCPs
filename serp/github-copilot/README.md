# Google Search

![Google Search](assets/icon.png)

Review npm dependency upgrades with an offline lockfile comparison, official migration evidence and a targeted regression test. [简体中文](README.zh-CN.md)

## Install

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install google-search@acedatacloud
```

Ask Copilot to “compare the before and after examples in the public-docs-evidence skill and show me the direct upgrades.” Python 3.10+ runs this workflow without a key. The example changes `glob` from 8.1.0 to 9.0.0. [Skill and runnable example](skills/public-docs-evidence/SKILL.md)

## Research a real upgrade

Ask “Review the change in my lockfile. Search the public upstream release notes for the breaking change, cite the original source, and point to a call site and test in this repository.”

For live search, install [uv](https://docs.astral.sh/uv/) for its `uvx` command and set `ACEDATACLOUD_SERP_API_TOKEN` to the application API key in the shell that starts Copilot. The public search query is sent to Ace Data Cloud and uses credits. The repository diff stays local. Use `serp_list_search_types` to inspect modes and `serp_google_search` to search. [Application keys](https://platform.acedata.cloud/console/applications) · [Service and pricing](https://platform.acedata.cloud/services/a9af5926-e8d8-4c5e-bdef-bbebf19cdbc3?tab=pricing)

Maintained by Ace Data Cloud. [Privacy](https://platform.acedata.cloud/privacy) · [Support](mailto:support@acedata.cloud)

## Existing installations

Run `copilot plugin list`. If the old plugin is installed, run `copilot plugin uninstall` with its listed ID (either `google-search-by-ace-data-cloud@acedatacloud-serp-copilot` or `google-search-by-ace-data-cloud@ace-data-cloud`). Keep your existing environment key, then install `google-search@acedatacloud` as shown above. Check `copilot mcp list` for a single `ace-serp` connection.

You can also install from this service repository: add `AceDataCloud/SerpMCP` as a marketplace, then install `google-search@acedatacloud-serp-copilot`. Choose one source per profile. [Releases](https://github.com/AceDataCloud/SerpMCP/releases)
