# GPT Image MCP

使用 GPT Image 生成和编辑图像，并查询原任务。

[English](https://github.com/AceDataCloud/OpenAIMCP/blob/main/vscode/README.md)

## 安装与使用

1. 在 VS Code 1.101 或更高版本中，从发布者 **acedatacloud** 安装 [GPT Image MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-gpt-image)。
2. 登录[我的应用](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)，打开通用应用。没有密钥时先创建 API Key，再点图中 **① 复制**。如需独立密钥，点 **② 管理密钥 → 创建**。

   ![Copy the masked application key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

3. 从命令面板运行 **GPT Image MCP: Set Ace Data Cloud API Key**，粘贴裸 Key；VS Code 使用 SecretStorage 保存。
4. 在 **Chat → Agent** 中选择支持工具的模型，打开 **Configure Tools**，启用 **GPT Image MCP**，请它只调用 `gpt_image_list_models` 查看支持的模型。

生成前核对价格。提交一次后保存原任务 ID，用它查询结果。

[服务指南与用量说明](https://platform.acedata.cloud/documents/openai-mcp?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)

## 工具

| 工具 | 用途 |
|---|---|
| `gpt_image_edit` | 编辑参考图像。 |
| `gpt_image_generate` | 按描述生成图像。 |
| `gpt_image_get_task` | 按任务 ID 或 Trace ID 查询结果。 |
| `gpt_image_list_models` | 查看支持的 GPT Image 模型。 |
| `gpt_image_list_tasks` | 列出已有的图像任务。 |

### 手动配置 `mcp.json`

使用 **MCP: Open User Configuration** 或工作区中的 `.vscode/mcp.json`。同一服务只注册一次。

```json
{
  "servers": {
    "openai": {
      "type": "http",
      "url": "https://gpt-image.mcp.acedata.cloud/mcp",
      "headers": {
        "Authorization": "Bearer ${input:acedatacloud_api_token}"
      }
    }
  },
  "inputs": [
    {
      "type": "promptString",
      "id": "acedatacloud_api_token",
      "description": "Ace Data Cloud API Key",
      "password": true
    }
  ]
}
```
