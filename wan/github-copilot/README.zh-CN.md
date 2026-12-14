# Wan

![Wan](assets/icon.png)

使用 Wan 生成视频并检查媒体流程测试所需的原始素材。 工作流内附可离线运行的原任务回执检查器。 [English](README.md)

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install wan@acedatacloud
```

安装 Python 3.10+ 和 [uv](https://docs.astral.sh/uv/)，在启动 Copilot 的环境中设置应用密钥 `ACEDATACLOUD_WAN_API_TOKEN`。用 `wan_list_models` 和 `wan_list_resolutions` 查看模型和分辨率。选择 `happywan-prime` 或 `wan3.0-video-prime` 时，使用 `wan_generate_video_all_in_one`。请求处理媒体时，所选输入会发到 Ace Data Cloud，可能消耗 Credits。[应用密钥](https://platform.acedata.cloud/console/applications) · [工具和工作流](skills/wan-fixture-review/SKILL.md) · [正式发行](https://github.com/AceDataCloud/WanMCP/releases)

旧合集用户先用 `copilot plugin uninstall wan-by-ace-data-cloud@ace-data-cloud` 移除旧包，再安装短 ID。原应用密钥可继续使用。
新包保留素材回执检查，并增加工作流中列出的生成工具。
