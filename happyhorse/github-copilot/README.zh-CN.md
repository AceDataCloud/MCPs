# HappyHorse

![HappyHorse](assets/icon.png)

通过 HappyHorse 将文字或静态参考图转为视频。 [English](README.md)

## 本地测试

对比本地短片首尾画面。自带循环样例通过，替换为结尾跳变的短片可复现失败。 [脚本及样例](skills/happyhorse-video/SKILL.md)只需 Python 和 FFmpeg。

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install happyhorse@acedatacloud
```

安装 Python 3.10+ 和 [uv](https://docs.astral.sh/uv/)，在启动 Copilot 的环境中设置应用密钥 `ACEDATACLOUD_HAPPYHORSE_API_TOKEN`。用 `happyhorse_list_models` 查看可用操作。请求处理媒体时，所选输入会发到 Ace Data Cloud，可能消耗 Credits。[应用密钥](https://platform.acedata.cloud/console/applications) · [工具和工作流](skills/happyhorse-video/SKILL.md) · [正式发行](https://github.com/AceDataCloud/HappyHorseMCP/releases)

旧合集用户先用 `copilot plugin uninstall happyhorse-by-ace-data-cloud@ace-data-cloud` 移除旧包，再安装短 ID。原应用密钥可继续使用。
