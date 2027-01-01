# ACE Music for FastGPT

用一段创作想法或歌词生成歌曲，再用任务 ID 取回完成的音轨。

[English](https://github.com/AceDataCloud/MCPs/blob/main/acemusic/fastgpt/README.md) · [服务与价格](https://platform.acedata.cloud/services/024e09b4-52cf-5e98-a91a-efedf43104c4?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)

## 安装插件

1. 在 FastGPT 的 **工作台 → 系统工具 → + 安装工具 → 从插件市场安装** 中，搜索 **ACE Music 音乐**（`acedataAceMusic`），核对作者为 **Ace Data Cloud** 后选择安装。[打开插件市场](https://cloud.fastgpt.io/config/tool/marketplace)
2. 团队安装需要商业版授权、系统管理员开启“允许团队上传插件”，并由团队管理员或所有者操作。也可请系统管理员统一安装。手动安装时，从[作者发行页](https://github.com/AceDataCloud/MCPs/releases/tag/fastgpt-acemusic-v0.2.5)下载 `.pkg` 和 `SHA256SUMS`，在安装菜单选择“从本地安装”，上传后确认导入。[FastGPT 安装说明](https://github.com/labring/FastGPT/blob/777de52c2c8d6cacf7373547ceeb65e599282172/document/content/plugin/team-installation.mdx)

![FastGPT 官方文档中的团队插件市场安装入口](https://raw.githubusercontent.com/labring/FastGPT/777de52c2c8d6cacf7373547ceeb65e599282172/document/public/imgs/optimized/current/team-plugin-marketplace.png.webp)

## 获取密钥并连接

1. 登录 [Ace Data Cloud 应用管理](https://platform.acedata.cloud/console/applications?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)，打开 **General Application（通用应用）**。确认已开通 [ACE Music 服务](https://platform.acedata.cloud/services/024e09b4-52cf-5e98-a91a-efedf43104c4?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)。
2. 点击图中 **①** 复制应用密钥，或在 **② Manage Keys → Create** 创建专用密钥。若启用 **Allowed APIs**，本例需要 `/acemusic/audios`, `/acemusic/tasks`。生成歌词或导入参考素材时，按需增加 `/acemusic/lyrics` 或 `/acemusic/assets`。

![在 Ace 应用页复制已有密钥或打开密钥管理](assets/get-api-key-en.png)

3. 打开已安装的插件，在 **Ace Data Cloud application API key** 中粘贴密钥原值并保存。无需 `Bearer` 前缀。团队安装和系统安装分别保存密钥。

## 运行第一个工作流

下面的工作流会把一句音乐创意变成可播放的音轨。添加插件工具时，选择刚保存的密钥配置。

![按描述生成歌曲输出 task_id，经查询任务取回音频链接，再连接到指定回复](assets/workflow.png)

| 节点 | 填什么、接到哪里 |
| --- | --- |
| **流程开始（Process starts）** | 新建文本输入 `idea`。示例为“写一段适合清晨的钢琴纯音乐，温暖、舒缓、慢节奏”。 |
| **ACE Music → 按描述生成歌曲** | 将 **Music or lyrics idea**（`prompt`）绑定到 `idea`，**Model** 选 `acemusic-v1.1`。第一次体验可以留空参考素材字段。 |
| **ACE Music → 查询任务** | 在 **Task ID**（`task_id`）的变量选择器里，选上一步“按描述生成歌曲”输出的原任务 ID。 |
| **指定回复（Assigned Reply）** | 插入“查询任务”输出的 `task_status`、`task_id` 和 `audio_urls`。保存工作流，运行预览。生成歌曲会产生费用。 |

### 取回成品

第一次查询时，歌曲可能还在生成。保存 `task_id`，稍后用一个仅含 **流程开始 → 查询任务 → 指定回复** 的工作流查询同一个 ID。再次执行生成节点会新建一笔付费任务。

| 查询状态 | 下一步 |
| --- | --- |
| `pending` | 保留原 ID，稍后再查。如果连接在返回 ID 前断开，先用“查询任务历史”找回原请求。 |
| `submission_unknown` | 停止轮询，不要重复提交。查看 `result` 中的错误信息，保留任务 ID 和 Trace ID 联系支持。 |
| `succeeded` | 歌曲任务可打开 `audio_urls` 中的链接播放，或把链接传给下一个节点。歌词和参考素材分别返回不同类型的结果。 |
| `partial_failed` | 先使用已交付的音频链接，再查看 `result` 中其余部分的结果。 |
| `failed` 或 `not_found` | 核对原始任务 ID、所属应用和请求记录，再决定是否重新提交。 |

### 其他用法

- **按歌词生成歌曲**可填写歌词、风格和标题。**导入参考 MP3** 需要可公开访问的 HTTPS MP3 链接。保存交付的音轨 ID，可用于翻唱；融合两至三首音轨需要两个不同、兼容且属于自己的音轨 ID。
- **生成歌词**接收提示词和可选风格。可以直接读取返回的歌词，若任务仍在进行，则查询原任务。
- **导入参考素材**支持已开通的 MIDI、图片或视频类型。查询原任务取得 `asset_id`，使用 `acemusic-v1.1` 创作时，同时传入素材 ID 和类型。**查询参考素材**和**列出参考素材**用于读取已保存的素材。
- **批量查询任务**接收原始任务 ID。逐项查看 `task_results`，对 `missing_task_ids` 中的任务再查一次。**查询任务历史**支持分页、`audios` 或 `lyrics` 类型，以及包含起止值的 Unix 秒级时间戳。当 `result.has_more` 为真时，把 `result.next_cursor` 作为 `cursor`，保留筛选条件和每页条数，省略 `page`。

## 常见问题

| 情况 | 处理 |
| --- | --- |
| 401 或 403 | 核对密钥所属的 Ace 应用、有效期和允许调用的接口，并在应用页检查服务权限和余额。 |
| 查询后没有音频 | 先看 `task_status`。歌词任务成功后可只有文字，参考素材导入成功后返回 `asset_id`。 |
| 导入失败 | 确认素材能通过 HTTPS 访问、素材类型已开通。导入素材、生成歌曲和写歌词分别计费。 |

本地开发时进入 `acemusic/fastgpt/`，依次运行 `pnpm install --frozen-lockfile`、`pnpm test`、`pnpm build`、`pnpm check` 和 `pnpm pack:plugin`。应用密钥保存在插件凭据配置中。[接口文档](https://docs.acedata.cloud/openapi/acemusic.json) · [隐私说明](https://platform.acedata.cloud/privacy?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)
