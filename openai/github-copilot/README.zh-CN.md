# GPT Image

![GPT Image](assets/icon.png)

使用 GPT Image 生成图片、编辑参考图，并按原任务 ID 取回结果。 [English](README.md)

## 本地开发用例

在打包 UI 图标前，检查透明背景、可见内容和四边留白。样例的最小留白为 4 像素，要求 5 像素时应失败。 [离线脚本和样例](skills/gpt-image/SKILL.md#offline-repository-workflow)只需 Python 和 Pillow，无需账号。

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install gpt-image@acedatacloud
```

安装 Python 3.10+ 和 [uv](https://docs.astral.sh/uv/)，在启动 Copilot 的环境中设置应用密钥 `ACEDATACLOUD_GPT_IMAGE_API_TOKEN`。用 `openai_list_image_models` 查看可用操作。请求处理媒体时，所选输入会发到 Ace Data Cloud，可能消耗 Credits。[应用密钥](https://platform.acedata.cloud/console/applications) · [工具和工作流](skills/gpt-image/SKILL.md) · [正式发行](https://github.com/AceDataCloud/OpenAIMCP/releases)

旧合集用户先用 `copilot plugin uninstall gpt-image-by-ace-data-cloud@ace-data-cloud` 移除旧包，再安装短 ID。原应用密钥可继续使用。
