# Nano Banana MCP

在 VS Code Chat 中生成和编辑图像。

[English](https://github.com/AceDataCloud/NanoBananaMCP/blob/main/vscode/README.md)

## 安装与使用

1. 在 VS Code 1.101 或更高版本中，从发布者 **acedatacloud** 安装 [Nano Banana MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-nanobanana)。
2. 登录[我的应用](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)，打开通用应用。没有密钥时先创建 API Key，再点图中 **① 复制**。如需独立密钥，点 **② 管理密钥 → 创建**。

   ![Copy the masked application key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

3. 从命令面板运行 **Nano Banana MCP: Set Ace Data Cloud API Key**，粘贴裸 Key；VS Code 使用 SecretStorage 保存。
4. 在 **Chat → Agent** 中选择支持工具的模型，打开 **Configure Tools**，启用 **Nano Banana MCP**，请它只调用 `nanobanana_list_models` 查看支持的模型。

生成前核对价格。提交一次后保存原任务 ID，用它查询结果。

[服务指南与用量说明](https://platform.acedata.cloud/documents/nano-banana-mcp?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)

## 工具

| 工具 | 用途 |
|---|---|
| `nanobanana_edit_image` | 按指令编辑参考图像。 |
| `nanobanana_generate_image` | 从文字生成图像。 |
| `nanobanana_get_task` | 查询一个任务的状态和结果。 |
| `nanobanana_get_tasks_batch` | 批量查询已有任务。 |
| `nanobanana_list_models` | 查看支持的图像模型。 |

### 手动配置 `mcp.json`

使用 **MCP: Open User Configuration** 或工作区中的 `.vscode/mcp.json`。同一服务只注册一次。

```json
{
  "servers": {
    "nanobanana": {
      "type": "http",
      "url": "https://nanobanana.mcp.acedata.cloud/mcp",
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
