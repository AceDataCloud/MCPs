# Google Search for GitHub Copilot

Review npm dependency upgrades with an offline lockfile comparison, official migration evidence and a targeted regression test. [简体中文](README.zh-CN.md)

## Install

```sh
copilot plugin marketplace add AceDataCloud/SerpMCP
copilot plugin install google-search-by-ace-data-cloud@acedatacloud-serp-copilot
```

Ask Copilot to “compare the before and after examples in the public-docs-evidence skill and show me the direct upgrades.” Python 3.10+ runs this workflow without a key. The example changes `glob` from 8.1.0 to 9.0.0. [Skill and runnable example](skills/public-docs-evidence/SKILL.md)

## Research a real upgrade

Ask “Review the change in my lockfile. Search the public upstream release notes for the breaking change, cite the original source, and point to a call site and test in this repository.”

For live search, install [uv](https://docs.astral.sh/uv/) for its `uvx` command and set `ACEDATACLOUD_SERP_API_TOKEN` to the application API key in the shell that starts Copilot. The public search query is sent to Ace Data Cloud and uses credits. The repository diff stays local. Use `serp_list_search_types` to inspect modes and `serp_google_search` to search. [Application keys](https://platform.acedata.cloud/console/applications) · [Service and pricing](https://platform.acedata.cloud/services/a9af5926-e8d8-4c5e-bdef-bbebf19cdbc3?tab=pricing)

## Existing installations

If you installed `google-search-by-ace-data-cloud@ace-data-cloud`, uninstall that plugin from the old marketplace before installing the repository version. Retain your existing environment key. Check `copilot plugin list` and `copilot mcp list` for one Google Search plugin and one `ace-serp` connection. [Source releases](https://github.com/AceDataCloud/SerpMCP/releases)
