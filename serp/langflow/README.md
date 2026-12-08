# Google Search by Ace Data Cloud for Langflow

The standalone Google Search bundle adds one node for web, image, news, map, place and video search. Ace Data Cloud provides this integration; endorsement by Google is not implied. The node uses Langflow's standard search icon.

## Install

Install this package in Langflow's Python environment, then restart Langflow.

```bash
python -m pip install "lfx-acedatacloud-google-search==0.1.11"
lfx extension list
```

Find **Google Search by Ace Data Cloud** in Components. The wheel includes a credential-free flow at `lfx_acedatacloud_google_search/examples/google_search.json`. The [aggregate bundle](https://github.com/AceDataCloud/ModelProviderLangflow) can coexist with the standalone package and uses distinct component IDs. The published aggregate 0.1.10 predates the standalone package's updated parameter validation.

## Connect your application API key

1. Copy your key from the [Applications console](https://platform.acedata.cloud/console/applications?utm_source=pypi&utm_medium=referral&utm_campaign=evergreen), or create one under **Manage Keys**. If the key uses **Allowed APIs**, allow `/serp/google`.
2. In Langflow, open **Settings → Global Variables → Add New**. Create a **Credential** named `ACEDATACLOUD_API_KEY` and save the raw token. Bind the node's **Ace Data Cloud API key** to that Credential.

## Run a search

Enter a **Search query** and choose a **Search type**. The example requests three web results on page one. Set **Country** and **Language** to localize results. In **Additional route parameters**, you can add `image_size` for image search or `range` for web and news search.

The query must contain 1–2048 characters. **Results** and **Page** accept integers from 1 to 100; country and language codes are at most 32 characters. `range` accepts `h`, `d`, `w`, `m`, `y` or the corresponding `qdr:` form. Image sizes are `large`, `medium`, `icon`, `2mp`, `4mp`, `6mp`, `8mp`, `10mp`, `12mp`, `15mp`, `20mp`, `40mp`, and `70mp`, and apply only to image search. Invalid values stop before the request is sent.

Each run sends one `POST /serp/google` request and returns results synchronously as Langflow Data. Web results are under `result.organic`. The response fields for other search types vary by type. Check [current pricing](https://platform.acedata.cloud/models?utm_source=pypi&utm_medium=referral&utm_campaign=evergreen) before running and refer to [Usage History](https://platform.acedata.cloud/console/usages?utm_source=pypi&utm_medium=referral&utm_campaign=evergreen) for usage.

[简体中文](https://github.com/AceDataCloud/ModelProviderLangflow/blob/main/guides/google-search_zh_CN.md)

## Source and releases

Edit `serp/langflow/` in [MCPs](https://github.com/AceDataCloud/MCPs/tree/main/serp/langflow). This directory is mirrored to [SerpMCP](https://github.com/AceDataCloud/SerpMCP/tree/main/langflow). Build from this directory with `python -m build`. For an Agent using MCP Tools, connect the [hosted MCP server](https://serp.mcp.acedata.cloud/mcp).
