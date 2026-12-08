# Google Search

![Google Search](assets/icon.png)

用 npm 锁文件核对升级前后的直接依赖，再结合上游迁移文档，定位需要修改的调用点和回归测试。[English](README.md)

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install google-search@acedatacloud
```

安装后可以让 Copilot 比较插件自带的两份 lockfile，确认 `glob` 从 8.1.0 升到 9.0.0。这一步只需 Python 3.10+。在真实项目中，指定要比较的锁文件和目标版本，让 Copilot 引用官方迁移说明并指出受影响的本地代码。[可运行示例](skills/public-docs-evidence/SKILL.md)

联网检索需要安装 [uv](https://docs.astral.sh/uv/) 并在启动 Copilot 的私有环境设置 `ACEDATACLOUD_SERP_API_TOKEN`。通过 `serp_list_search_types` 查看可用类型。调用 `serp_google_search` 时，公开包名、版本和查询词会发给 Ace 并按搜索计费。[应用密钥](https://platform.acedata.cloud/console/applications)

本插件由 Ace Data Cloud 维护。[隐私政策](https://platform.acedata.cloud/privacy) · [支持](mailto:support@acedata.cloud)

运行 `copilot plugin list` 查看已安装的旧 ID。若为 `google-search-by-ace-data-cloud@acedatacloud-serp-copilot` 或 `google-search-by-ace-data-cloud@ace-data-cloud`，使用 `copilot plugin uninstall` 加该 ID 卸载。保留原环境密钥，再按上面的命令安装 `google-search@acedatacloud`。运行 `copilot mcp list` 核对只有一个 `ace-serp` 连接。

也可单独添加 `AceDataCloud/SerpMCP` 市场，再安装 `google-search@acedatacloud-serp-copilot`。同一配置选一个来源即可。[独立发行](https://github.com/AceDataCloud/SerpMCP/releases)
