# Ace Data Cloud MCP

用一个扩展给 VS Code Chat 选择需要的 Ace 托管服务。[English](README.md)

## 安装与使用

1. 在 VS Code 1.101 或更高版本安装 [Ace Data Cloud MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-toolbox)，核对发布者 **acedatacloud**。
2. 登录[我的应用](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)，打开通用应用。没有 Key 时先创建 API Key，再点击 **① 复制**；如需为 VS Code 单独创建，点击 **② 管理密钥 → 创建**。

   ![通用应用中已脱敏的密钥、复制按钮和管理密钥入口](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

3. 从命令面板运行 **Ace Data Cloud: Choose MCP Services**，先勾选 **Nano Banana**。运行 **Ace Data Cloud: Set Shared API Key** 粘贴裸 Key，密钥由 VS Code SecretStorage 保存。也可以用 **Set Service API Key** 单独设置服务密钥。
4. 在 **Chat → Agent** 选择支持工具的模型，打开 **Configure Tools**，启用 Nano Banana 的 `nanobanana_list_models`，让它列出支持的图像模型。实际生成和编辑是单独的计费请求。

## 工具

Chat 会列出已开启服务的工具。按需选择服务，升级时保留已有选择和密钥。[完整服务清单](README.md#tools)

账号管理工具需单独的[平台 Token](https://platform.acedata.cloud/console/platform-tokens?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)，通过 **Ace Data Cloud: Set Account Platform Token** 设置。按实际账号任务选择所需工具。

### 手动配置 `mcp.json`

也可运行 **MCP: Open User Configuration** 或打开工作区的 `.vscode/mcp.json` 添加 Nano Banana。使用手动配置时，请关闭合集中同一服务的副本。

```json
{
  "servers": {
    "nanobanana": {
      "type": "http",
      "url": "https://nanobanana.mcp.acedata.cloud/mcp",
      "headers": {
        "Authorization": "Bearer ${input:ace_api_key}"
      }
    }
  },
  "inputs": [
    {
      "id": "ace_api_key",
      "type": "promptString",
      "description": "Ace Data Cloud application API key",
      "password": true
    }
  ]
}
```
