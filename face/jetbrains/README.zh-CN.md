# Face Transform MCP

[English](README.md)

检测肖像的面部关键点，也可执行人脸变换。

## 安装

在 **Settings → Plugins → Marketplace** 搜索 **Face Transform MCP**，核对发布者 Ace Data Cloud。[市场查询](https://plugins.jetbrains.com/plugin/32620)。若未显示当前兼容版本，可在齿轮菜单用 **Install Plugin from Disk** 安装从可信来源取得的该插件 ZIP。

## 连接 AI Assistant（HTTP）

1. 打开 **Settings → Tools → Face Transform MCP**。登录 [Applications](https://platform.acedata.cloud/console/applications?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen)，在 **General application** 复制有本服务权限的应用 Key。若尚无 Key，先创建。
2. 把原始值粘到 **API Token**，点 **Apply** 保存，再点 **Copy HTTP Config**。复制的配置包含凭据，请仅在自己的 IDE 中使用。
3. 打开 **Settings → Tools → AI Assistant → Model Context Protocol (MCP)**，点 **Add**，选 **HTTP**，粘贴配置并保存。确认服务器已连接，在 AI Assistant 聊天中调用下面的工具。

## 第一次调用

先请 AI Assistant 调用 `face_get_usage_guide`，确认服务器能响应。此步不发起收费操作。

确认服务权限和当前价格后，只提交一次。请用 `face_detect_keypoints`，参数为 `{"image_url": "<YOUR_HTTPS_PORTRAIT_URL>"}`。将占位符换成有权使用的肖像地址，显示返回的面部关键点。

### 本地 STDIO 连接

若需要本地运行，先安装 [uv](https://docs.astral.sh/uv/)，确认 IDE 能找到 `uvx`。在配置页保存凭据后，点 **Copy STDIO Config**。在 AI Assistant 的 **Add** 对话框选 **STDIO** 并粘贴。该配置启动 `mcp-face-transform`。两种连接方式选一种即可。

## 凭据和排错

登录 [Applications](https://platform.acedata.cloud/console/applications?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen)，复制 **General application** 的应用 Key。如果还没有 Key，请先创建。通过 **Manage Keys → Create** 可以另建专用 Key，检查有效期、用量上限和 **Allowed APIs**，以及[当前价格](https://platform.acedata.cloud/models?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen)。

![在应用卡片复制 Key 或管理凭据](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

工具列表为空时，检查 AI Assistant 中服务器状态并刷新工具。401 时检查凭据和过期时间。403 时检查该凭据的服务权限。连接配置含凭据，请勿提交到项目或分享。

[插件源码](https://github.com/AceDataCloud/FaceMCP) · [PyPI](https://pypi.org/project/mcp-face-transform/)

[服务说明](https://platform.acedata.cloud/services/8efa1d83-9b75-4562-b44a-af95ce563d05?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen) · [服务工具与配置](../README.md) · [JetBrains MCP](https://www.jetbrains.com/help/ai-assistant/mcp.html#connect-to-an-mcp-server)

MIT
