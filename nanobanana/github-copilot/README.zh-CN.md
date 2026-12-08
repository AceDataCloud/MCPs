# Nano Banana

![Nano Banana](assets/icon.png)

通过 Nano Banana 生成图片，或结合参考图和文字指令编辑。 [English](README.md)

## 本地开发用例

使用本地黑白审查蒙版比较编辑前后的图像，报告受保护区域的偏差。用 spill.png 替换正确结果即可复现越界修改。 [离线脚本和样例](skills/nano-banana-image/SKILL.md#offline-repository-workflow)只需 Python 和 Pillow，无需账号。

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install nano-banana@acedatacloud
```

安装 Python 3.10+ 和 [uv](https://docs.astral.sh/uv/)，在启动 Copilot 的环境中设置应用密钥 `ACEDATACLOUD_NANO_BANANA_API_TOKEN`。用 `nanobanana_list_models` 查看可用操作。请求处理媒体时，所选输入会发到 Ace Data Cloud，可能消耗 Credits。[应用密钥](https://platform.acedata.cloud/console/applications) · [工具和工作流](skills/nano-banana-image/SKILL.md) · [正式发行](https://github.com/AceDataCloud/NanoBananaMCP/releases)

旧合集用户先用 `copilot plugin uninstall nano-banana-by-ace-data-cloud@ace-data-cloud` 移除旧包，再安装短 ID。原应用密钥可继续使用。
