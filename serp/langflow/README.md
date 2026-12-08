# Google Search by Ace Data Cloud for Langflow

The standalone Google Search bundle adds one node for web, image, news, map, place and video search. Ace Data Cloud provides this integration; endorsement by Google is not implied. The node uses Langflow's standard search icon.

## Install

Install this package in Langflow's Python environment, then restart Langflow.

```bash
python -m pip install "lfx-acedatacloud-google-search==0.1.12"
lfx extension list
```

Find **Google Search by Ace Data Cloud** in Components. The wheel includes a credential-free flow at `lfx_acedatacloud_google_search/examples/google_search.json`. The [aggregate bundle](https://github.com/AceDataCloud/ModelProviderLangflow) can coexist with the standalone package and uses distinct component IDs. The published aggregate 0.1.10 predates the standalone package's updated parameter validation.

## Connect your application API key

1. Sign in to the [Applications console](https://platform.acedata.cloud/console/applications?utm_source=pypi&utm_medium=referral&utm_campaign=evergreen). Open **General Application** and copy its API key, or copy an existing key under **Manage Keys**. If the key uses **Allowed APIs**, allow `/serp/google`.

![Copy the General application API key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

2. In Langflow, open **Settings → Global Variables → Add New**. Create a **Credential** named `ACEDATACLOUD_API_KEY` and save the raw token without `Bearer`. Bind the node's **Ace Data Cloud API key** to that Credential.

## Run a search

Enter a **Search query** and choose a **Search type**. The example requests three web results on page one. Leave **Additional route parameters** empty for the first run.

Each run sends one `POST /serp/google` request and returns results synchronously as Langflow Data. Web results are under `result.organic`. The response fields for other search types vary by type. Check [current pricing](https://platform.acedata.cloud/services/a9af5926-e8d8-4c5e-bdef-bbebf19cdbc3?tab=pricing&utm_source=pypi&utm_medium=referral&utm_campaign=evergreen) before running and refer to [Usage History](https://platform.acedata.cloud/console/usages?utm_source=pypi&utm_medium=referral&utm_campaign=evergreen) for usage.

**Optional — separate integration key:** After the first search, use **Manage Keys → Create** for an independently revocable key and review expiration, usage limits and allowed APIs. See the [detailed key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en&utm_source=pypi&utm_medium=referral&utm_campaign=evergreen) and [Google SERP API guide](https://platform.acedata.cloud/documents/serp-google?lang=en&utm_source=pypi&utm_medium=referral&utm_campaign=evergreen).

## Search parameters

Set **Country** and **Language** to localize results. In **Additional route parameters**, you can add `image_size` for image search or `range` for web and news search.

When you need destination webpage URLs, set **Additional route parameters** to `{"resolve_links": true}`. This optional boolean defaults to `false`. The API resolves Google redirects in result `link` fields in parallel, waiting at most 2 seconds per page; unresolved or timed-out links remain unchanged. Open the source itself before citing a claim.

The query must contain 1–2048 characters. **Results** and **Page** accept integers from 1 to 100; country and language codes are at most 32 characters. `range` accepts `h`, `d`, `w`, `m`, `y` or the corresponding `qdr:` form. Image sizes are `large`, `medium`, `icon`, `2mp`, `4mp`, `6mp`, `8mp`, `10mp`, `12mp`, `15mp`, `20mp`, `40mp`, and `70mp`, and apply only to image search. Invalid values stop before the request is sent.

[简体中文](https://github.com/AceDataCloud/ModelProviderLangflow/blob/main/guides/google-search_zh_CN.md)

## Source and releases

Edit `serp/langflow/` in [MCPs](https://github.com/AceDataCloud/MCPs/tree/main/serp/langflow). This directory is mirrored to [SerpMCP](https://github.com/AceDataCloud/SerpMCP/tree/main/langflow). Build from this directory with `python -m build`. For an Agent using MCP Tools, connect the [hosted MCP server](https://serp.mcp.acedata.cloud/mcp).
