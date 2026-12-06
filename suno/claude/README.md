# Suno

Create songs, write lyrics, extend tracks and retrieve finished audio from Claude. Ace Data Cloud maintains this plugin and operates its remote MCP server at `https://suno.mcp.acedata.cloud/mcp`. Your prompts, lyrics and any reference audio you supply go to the Suno service through your Ace account.

## Connect in Claude chat or Cowork

When **Suno** is available in your plugin directory, open **Customize → Plugins**, select the plugin and choose **Add**. Open the plugin's **Connectors** section, select its connector and sign in to your Ace account. On managed plans, an organization owner may need to add the connector before members can connect. [Claude's bundled connector guide](https://claude.com/docs/plugins/overview#bundled-connectors)

To use the hosted tools directly, add `https://suno.mcp.acedata.cloud/mcp` as a custom connector and select **Connect**. To test a released plugin ZIP, use **Customize → Plugins → Add → Upload plugin**, then connect from its plugin page. [Custom connector guide](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp) · [Plugin releases](https://github.com/AceDataCloud/SunoMCP/releases)

## Install from the Ace marketplace in Claude Code

```text
/plugin marketplace add AceDataCloud/SunoMCP
/plugin install ace-suno@acedatacloud-suno
```

Open `/mcp`, select this plugin's Suno server and sign in to your Ace account through the OAuth prompt. If you previously installed Suno from the `acedatacloud-skills` marketplace or configured the same server manually, keep one connection enabled to avoid duplicate tools.

## Try it

- “List the available Suno models and their lyric limits.” This calls `suno_list_models`, a local reference lookup that uses no music generation credits.
- “Generate one 30-second instrumental jazz track and give me the task ID.” Generation uses credits. Keep the returned task ID.
- “Check this Suno task ID and give me the finished audio when it is ready.” Use `suno_get_task` with the original ID. Submitting the prompt again creates another billable task.

[Suno pricing](https://platform.acedata.cloud/services/f2b646d8-3cfd-46ef-969a-1ea9eebde329?tab=pricing&utm_source=claude&utm_medium=referral&utm_campaign=evergreen) · [Usage history](https://platform.acedata.cloud/console/usages?utm_source=claude&utm_medium=referral&utm_campaign=evergreen) · [Privacy](https://platform.acedata.cloud/privacy) · [Support](https://github.com/AceDataCloud/SunoMCP/issues)
