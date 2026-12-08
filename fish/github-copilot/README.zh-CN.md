# Fish Audio

![Fish Audio](assets/icon.png)

将指定文本合成为语音，使用已有音色并查询原任务音频。 [English](README.md)

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install fish-audio@acedatacloud
```

安装 Python 3.10+ 和 [uv](https://docs.astral.sh/uv/)，在启动 Copilot 的环境中设置应用密钥 `ACEDATACLOUD_FISH_AUDIO_API_TOKEN`。用 `fish_get_usage_guide` 查看可用操作。请求处理媒体时，所选输入会发到 Ace Data Cloud，可能消耗 Credits。[应用密钥](https://platform.acedata.cloud/console/applications) · [工具和工作流](skills/fish-audio/SKILL.md) · [正式发行](https://github.com/AceDataCloud/FishMCP/releases)
