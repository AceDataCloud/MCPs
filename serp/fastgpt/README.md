# Google Search for FastGPT

Search Google from a workflow and use the returned titles, snippets and URLs immediately.

[简体中文](https://github.com/AceDataCloud/MCPs/blob/main/serp/fastgpt/README_zh_CN.md) · [Service and pricing](https://platform.acedata.cloud/services/a9af5926-e8d8-4c5e-bdef-bbebf19cdbc3?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)

## Install the plugin

1. In FastGPT, open **Workspace → System Tools → Install tools → Install from Marketplace**. Search for **Ace Data Cloud Google Search** (`acedataGoogleSearch`), check that the author is **Ace Data Cloud**, and select **Install**. [Open Marketplace](https://cloud.fastgpt.io/config/tool/marketplace)
2. Team installation requires a commercial license, the **Allow team plugin uploads** setting, and a team admin or owner. A system admin can also install the plugin centrally. For local installation, download the `.pkg` and `SHA256SUMS` from the [author release](https://github.com/AceDataCloud/MCPs/releases/tag/fastgpt-serp-v0.1.7), choose **Install from local**, upload the package and confirm the import. [FastGPT installation guide](https://github.com/labring/FastGPT/blob/777de52c2c8d6cacf7373547ceeb65e599282172/document/content/plugin/team-installation.mdx)

## Get an API key and connect

1. Sign in to [Ace Data Cloud Applications](https://platform.acedata.cloud/console/applications?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen), open **General Application**, and check access to the [Google Search service](https://platform.acedata.cloud/services/a9af5926-e8d8-4c5e-bdef-bbebf19cdbc3?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen).
2. Use **①** in the screenshot to copy the General application's API key, or open **② Manage Keys** to copy an existing key. If you restrict **Allowed APIs**, enable `/serp/google` for this example.

![Copy an application key or open Manage Keys in the Ace console](assets/get-api-key-en.png)

3. Open the installed plugin’s settings. Paste the raw key into **Ace Data Cloud API key** and save. Omit the `Bearer` prefix. Team and system installations store their credentials separately.

## Run your first workflow

In **Studio → Create Agent → Workflow**, start with **Process starts**. From **System Tools**, add **Ace Data Cloud Google Search**, activate it with the configured **System secret**, and connect **Process starts → Ace Data Cloud Google Search → Basic / Assigned Reply**. Set the tool fields as follows:

| Field | First-run value |
|---|---|
| Query | site:fastgpt.io plugin development |
| Search type | search |
| Results to show | 3 |
| Page | 1 |

Leave country, language, time range, and image size empty for the first run. In **Assigned Reply**, insert the tool's **items**, **returnedCount**, **costCredits**, and **traceId** outputs with the variable picker. Choose **Save Only**, then **Run Preview** once and open a URL in items. A web item includes title, URL, and snippet. This API is synchronous: there is no task ID or polling step.

From 0.1.4, Maps returns the Maps result list and Places returns the Places list. Images keep their full-size URL, separate thumbnail, and dimensions. News can include a date, and videos can include a duration. Web results may also include `answerBox`, `knowledgeGraph`, and `relatedSearches`.

The API may return more items than requested for some search types; the plugin shows at most **Results to show** and reports the full **API result count** separately. Check the Ace Data Cloud request record and Credits charge for this one query.

The screenshots below show an installed plugin and **one new FastGPT-hosted call** in Run Preview.

![Installed plugin with Normal status and Configured system key](assets/fastgpt-installed-configured.png)

![New FastGPT-hosted call and its result](assets/fastgpt-host-result.png)

**Optional — separate integration key:** After the first workflow, use **Manage Keys → Create** for an independently revocable key. Review expiration, usage limits and allowed APIs. See the [detailed key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en&utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen).

## Test from the command line

[examples/search.json](https://github.com/AceDataCloud/MCPs/blob/main/serp/fastgpt/examples/search.json) contains no credentials. Create a local .secrets.local.json with {"apiKey":"YOUR_OWN_KEY"} and run:

~~~sh
pnpm install --frozen-lockfile
pnpm exec fastgpt-plugin debug . --run --input-file examples/search.json --secrets-file .secrets.local.json
pnpm exec fastgpt-plugin build --entry . --output ./dist
pnpm exec fastgpt-plugin check --entry . --output ./dist
pnpm exec fastgpt-plugin pack --entry . --dist ./dist --output ./out
~~~

The secret file is ignored by Git. Never publish it or a screenshot of it.

## Other search types

Change **Search type** to images, news, maps, places, or videos. For images, **imageUrl** is the full-size result; avoid using the tiny thumbnail for final media. **Image size** applies only to images; use large or a megapixel minimum for full-screen images. **Time range** applies only to web search and news. Country and language codes are optional localization controls. Each invocation is a separate billable search.

## Destination links

Enable **Resolve links** (`resolveLinks: true` in JSON input) when you need destination webpage URLs instead of Google redirects in result links. It defaults to off and sends the public `resolve_links` parameter to the API. Links are resolved in parallel with at most 2 seconds of waiting per page; timed-out or unresolvable entries retain their original links. The plugin preserves these URLs in `items[].url`; open the source itself before citing a claim. See the [Google SERP API guide](https://platform.acedata.cloud/documents/serp-google?lang=en&utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen).

## Troubleshooting

| What you see | What to do |
|---|---|
| 401 / 403 | Check the complete API key, expiration, Google Search access, Allowed APIs, and balance. |
| 400 | Check query, search type, page, and that time range/image size match the chosen type. |
| No items | Try a broader query or another country/language. The API may validly return an empty list. |
| 429 | Wait and reduce concurrency. |
| Timeout or 5xx | Check request history before retrying an uncertain paid search; give support the trace ID, never your key. |

The plugin sends the query, selected filters, and credential to api.acedata.cloud. Calls follow [current service pricing](https://platform.acedata.cloud/services/a9af5926-e8d8-4c5e-bdef-bbebf19cdbc3?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen). [Privacy](https://github.com/AceDataCloud/MCPs/blob/main/serp/fastgpt/PRIVACY.md) · [Source and support](https://github.com/AceDataCloud/MCPs/issues).
