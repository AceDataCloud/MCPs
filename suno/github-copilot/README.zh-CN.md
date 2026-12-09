# Suno

![Suno](assets/icon.png)

排查播放器或 CLI 提前交付 Suno 预览的问题，跟踪已有任务的轮询、最终音轨和错误处理。也可校验本地音频素材，或按需生成新歌。[English](README.md)

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install suno@acedatacloud
```

## 在自己的项目里复现提前下载

打开使用 Suno 的仓库，让 Copilot 做这件事：

> 我们的构建脚本用 `suno wait ID --json` 获取音轨，有时会发布预览。用 suno-music 技能跑我们的命令，复现并修复。再证明渲染失败时，命令会返回失败退出码，并保留服务给出的错误。

[本地回放工具](skills/suno-music/scripts/replay_wait.py) 会调用你的等待命令两次。第一份任务先返回预览，再返回成品；第二份先返回预览，再返回渲染失败。装好 Python 3.10+ 和 Suno CLI 后，在插件的技能目录运行：

```sh
python3 scripts/replay_wait.py -- suno wait '{task_id}' --json --interval 0 --timeout 5
```

旧版 CLI 在第一次查询就结束，回放工具会指出它交付了预览，并以 1 退出。修复后，每个任务都查询原 ID 两次，保留终态 JSON，并在标准错误输出中给出失败原因。两项均显示 `"errors": []`，回放工具以 0 退出。整个示例无须账号，可离线运行。自有 CLI 若支持覆盖服务地址并输出原始 JSON，也可以接入。[复现来源与命令约定](skills/suno-music/references/consumer-regression.md)

## 找回已有歌曲

手上已有查询结果时，在技能目录运行 `python3 scripts/resolve_audio.py --task-id 原任务ID task.json`。任务还在进行时，它返回退出码 3，输出中没有音频地址；任务已完成且有两首歌时，它列出候选 ID。加上 `--track-id 音轨ID` 再运行，即可得到选中音轨的最终音频地址。全程只读本地文件。[音轨解析工具](skills/suno-music/scripts/resolve_audio.py)

给出原始任务 ID 和想要的音轨 ID，Copilot 可以判断任务是否完成、该音轨是否已有最终音频，或者说明失败及查不到记录的原因。对于已保存的 PCM WAV，还可以按播放器的采样率、声道和时长要求校验。[原任务恢复与 WAV 校验](skills/suno-music/SKILL.md)

使用 Suno 工具时，安装 [uv](https://docs.astral.sh/uv/)，在启动 Copilot 的私有环境设置应用密钥 `ACEDATACLOUD_SUNO_API_TOKEN`。用 `suno_list_models` 查看选项，用原任务 ID 查回已有结果。用户要求生成新曲时才调用生成工具并按账号计费。[应用密钥](https://platform.acedata.cloud/console/applications)

本插件由 Ace Data Cloud 维护。[隐私政策](https://platform.acedata.cloud/privacy) · [支持](mailto:support@acedata.cloud)

运行 `copilot plugin list` 查看已安装的旧 ID。若为 `suno-by-ace-data-cloud@acedatacloud-suno-copilot` 或 `suno-by-ace-data-cloud@ace-data-cloud`，使用 `copilot plugin uninstall` 加该 ID 卸载。保留原环境密钥，再按上面的命令安装 `suno@acedatacloud`。运行 `copilot mcp list` 核对只有一个 `ace-suno` 连接。

也可单独添加 `AceDataCloud/SunoMCP` 市场，再安装 `suno@acedatacloud-suno-copilot`。同一配置选一个来源即可。[独立发行](https://github.com/AceDataCloud/SunoMCP/releases)
