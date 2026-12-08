# ACE Music

![ACE Music](assets/icon.png)

使用 ACE Music 创作歌曲或歌词、处理翻唱与混音，管理参考素材并查询原任务。 [English](README.md)

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install ace-music@acedatacloud
```

安装 Python 3.10+ 和 [uv](https://docs.astral.sh/uv/)，在启动 Copilot 的环境中设置应用密钥 `ACEDATACLOUD_ACEMUSIC_API_TOKEN`。用 `acemusic_get_capabilities` 查看可用操作。请求处理媒体时，所选输入会发到 Ace Data Cloud，可能消耗 Credits。[应用密钥](https://platform.acedata.cloud/console/applications) · [工具和工作流](skills/ace-music/SKILL.md) · [正式发行](https://github.com/AceDataCloud/AceMusicMCP/releases)

旧合集用户先用 `copilot plugin uninstall ace-music-by-ace-data-cloud@ace-data-cloud` 移除旧包，再安装短 ID。原应用密钥可继续使用。
