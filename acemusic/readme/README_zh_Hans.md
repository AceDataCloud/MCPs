# ACE Music MCP 中文指南

通过支持 MCP 的客户端使用 ACE Music 创作歌曲、导入参考音频、翻唱或融合两首曲目。

[连接与首次使用](#连接与首次使用) · [客户端接入](#客户端接入)

## 连接与首次使用

在支持 MCP 的客户端添加远程 Streamable HTTP 服务器 `https://acemusic.mcp.acedata.cloud/mcp`。使用客户端的 OAuth 登录，或在私有设置中配置 `Authorization: Bearer <应用密钥>`。[申请密钥](https://platform.acedata.cloud/console/applications)

本地 stdio 模式使用命令 `uvx`，参数为 `mcp-acemusic`，在客户端的私有环境中设置 `ACEDATACLOUD_API_TOKEN`。连接后先调用 `acemusic_list_models` 或 `acemusic_get_capabilities`。这些操作可以检查连接，无须创建歌曲。

## 歌曲创作与参考素材

创作歌曲时可提供提示词，或填写自定义歌词、风格和标题。导入参考 MP3、翻唱、两首参考融合及歌词创作分别有对应工具。提交成功后保存任务 ID，用 `acemusic_get_task` 查询到终态。翻唱和融合的参考使用个人音轨 ID；查询进度使用任务 ID。遇到部分失败时，以任务返回的状态和可用音轨为准。

MIDI 和视频目前可用于导入和参考生成。图片导入和引用图片生成歌曲暂时返回 HTTP 503，已有图片素材的详情和历史仍可查询。用 `acemusic_upload_asset` 导入 MIDI 或视频，用 `acemusic_get_asset` 查本人素材，或用 `acemusic_list_assets` 分页查历史。导入成功后，将 `response.data.id` 与 `response.data.type` 作为 `asset_id`、`asset_type` 传给 `acemusic_generate_music` 的 v1.1 灵感模式。导入与歌曲生成分别计价，素材读取免费。

## 客户端接入

### FastGPT

[查看插件安装、密钥配置和工作流图文教程](https://github.com/AceDataCloud/MCPs/blob/main/acemusic/fastgpt/README_zh_CN.md)。

### 在 Gemini CLI 中使用 ACE Music

运行 `gemini extensions install https://github.com/AceDataCloud/AceMusicMCP`。在 Gemini CLI 会话中运行 `/mcp auth acemusic`，在浏览器登录 Ace Data Cloud 并授权。返回同一会话，运行 `/mcp list` 确认已连接。 生成后保存任务 ID，查询原任务获取成品。

已有安装可先运行 `gemini extensions list`，找到此仓库对应的已安装名称，然后运行 `gemini extensions update <已安装名称>`，并开启新会话。

### VS Code

[VS Code 专用扩展](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-acemusic)

[全部生态入口](../ECOSYSTEM.md) · [API 与 OpenAPI](https://github.com/AceDataCloud/ACEMusicAPI) · [中文 API 指南](https://docs.acedata.cloud/zh-Hans/guides/acemusic/acemusic_audios.md)
