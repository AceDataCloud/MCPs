# Ace Data Cloud MCP

[English](README.md)

在 AI Assistant 中查看 Ace 账号余额、用量和应用。

## 安装

在 **Settings → Plugins → Marketplace** 搜索 **Ace Data Cloud MCP**，核对发布者 Ace Data Cloud。[市场查询](https://plugins.jetbrains.com/plugin/32618)。若未显示当前兼容版本，可在齿轮菜单用 **Install Plugin from Disk** 安装从可信来源取得的该插件 ZIP。

## 连接 AI Assistant（HTTP）

1. 打开 **Settings → Tools → Ace Data Cloud MCP**。在 [Account Tokens](https://platform.acedata.cloud/console/platform-tokens?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen) 创建或复制有相应读取权限的 `platform-` 账号管理令牌。
2. 把原始值粘到 **API Token**，点 **Apply** 保存，再点 **Copy HTTP Config**。复制的配置包含凭据，请仅在自己的 IDE 中使用。
3. 打开 **Settings → Tools → AI Assistant → Model Context Protocol (MCP)**，点 **Add**，选 **HTTP**，粘贴配置并保存。确认服务器已连接，在 AI Assistant 聊天中调用下面的工具。

## 第一次调用

先请 AI Assistant 调用 `acedatacloud_get_usage_guide`，确认服务器能响应。此步不发起收费操作。

使用自己的账号读取余额。请用 `acedatacloud_get_balance`，参数为 `{}`。显示我的各应用剩余 Credits。

### 本地 STDIO 连接

若需要本地运行，先安装 [uv](https://docs.astral.sh/uv/)，确认 IDE 能找到 `uvx`。在配置页保存凭据后，点 **Copy STDIO Config**。在 AI Assistant 的 **Add** 对话框选 **STDIO** 并粘贴。该配置启动 `mcp-acedatacloud`。两种连接方式选一种即可。

## 凭据和排错

在 [Account Tokens](https://platform.acedata.cloud/console/platform-tokens?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen) 创建或复制 `platform-` 管理令牌，按需授予读取权限，可在同一页面撤销。

工具列表为空时，检查 AI Assistant 中服务器状态并刷新工具。401 时检查凭据和过期时间。403 时检查该凭据的服务权限。连接配置含凭据，请勿提交到项目或分享。

[插件源码](https://github.com/AceDataCloud/AceDataCloudMCP) · [PyPI](https://pypi.org/project/mcp-acedatacloud/)

[服务说明](https://platform.acedata.cloud/documents/acedatacloud-mcp?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen) · [服务工具与配置](../README.md) · [JetBrains MCP](https://www.jetbrains.com/help/ai-assistant/mcp.html#connect-to-an-mcp-server)

MIT
