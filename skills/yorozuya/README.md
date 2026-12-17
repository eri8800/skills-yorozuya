# 万事屋 · Yorozuya 0.8.7 beta

把零散的想法整理成能动手做的任务。从用户纠正中提炼经验，再用独立样例检查新做法。核心流程由当前 AI 执行，脚本不调用模型或联网服务。

## 首次体验

把技能包交给支持安装的助手，附上这句话：

> 请安装万事屋，安装后在本对话尝试按名称启用。若技能列表未刷新，用同仓库的 verify_yorozuya.py 对安装目录加 --launch yorozuya 运行，校验通过后直接按输出的技能说明处理本对话中的“万事屋”或“$yorozuya”，标明手动加载。失败时报告原因，不要自编菜单。

安装器与技能独立，单纯下载不会弹窗。可输入 `$yorozuya` 唤起。

## 三种接入方式

1. 支持 [Agent Skills](https://agentskills.io/specification) 的客户端：将包含 SKILL.md 的整个 yorozuya 文件夹放到该客户端指定的技能目录，刷新后选择它。Codex 用户可以放在 ~/.agents/skills/ 下并用 `$yorozuya` 唤起。agents/openai.yaml 仅供可识别它的客户端使用。
2. 只能聊天或上传文件：将 SKILL.md 作为本次会话的参考资料，说明想让助手按其中流程协助工作。没有附件功能时粘贴正文。跨会话使用时自行保留并重新提供脱敏的经验卡。
3. 能执行命令的 AI 或开发者：在本目录运行下方命令。脚本只需 Python 3.9+ 标准库及 SQLite。不要让不可信输入直接拼接成终端命令。

## Quick start for other AI hosts

Load SKILL.md with your host's Agent Skills loader or supply it as working context. The instructions are in Chinese and request replies in the user's language. The OpenAI UI metadata is optional. Chat-only hosts can guide and summarize. For persistent features run the CLI in a private local profile. No model API key is needed by the scripts. This is a skill and CLI, not a standalone model or MCP server.

~~~sh
python scripts/guide.py guide
python scripts/guide.py route "太费 Token"
python scripts/guide.py route "ocr" --gap
python scripts/guide.py batch pdf spreadsheets --root /path/to/skills
python scripts/memory.py list
python tests/smoke.py
~~~

## 开发者接口

- guide.py 的 guide 输出 UTF-8 手册，可用 --out 指定新文件。find 和 batch 返回 JSON 候选，支持多次 --root。默认检查用户技能目录和 Codex 插件缓存里各插件版本号最高的技能目录。缓存命中不保证已启用。指定 --root 后只检查指定目录。匹配依靠关键词与有限层级的文件扫描。路径可能包含个人信息，请勿公开日志。
- memory.py --root 私人目录 list 返回状态。save 名称 draft 从标准输入接收 JSON，字段见 SKILL.md 的本机记忆工具。confirmed 会切换生效版本。show、history、use、pause、forget 分别查询、查看历史、切换、停用和删除。不要用真实用户库跑测试。
- compare.py 从标准输入读取 JSON，输出候选或保留决定。可运行的输入样例见 tests/smoke.py。它不会自行执行候选代码或更改默认方案。
- 贡献时请使用虚构数据，附复现步骤和回归测试，运行上面的 smoke.py。不同宿主的授权、联网及加载方式需分别验证。

## 隐私与许可

默认记忆是 ~/.skill-seed 下的明文 SQLite 文件。每个用户应有独立且受权限保护的目录。脚本假定调用者有本机权限，不负责身份验证。线上多用户部署须先实现隔离、授权和审计。请勿提交数据库、私有技能、凭据或业务原件。

MIT，见 LICENSE。设计参考了 pstack 的复盘、需求复述和纠错思路。无需安装 pstack。详见 [使用说明](使用说明.md)。

## 按需查找

保留 references 目录。route 只在本地匹配任务短语，最多列出三个候选。缺口明确时用 --gap，非默认技能目录可用 --root。返回的外部链接是静态线索，查证和联网搜索由当前助手按权限执行。命令不会安装技能或调用第三方程序。灵感来自 [Find Skills](https://github.com/vercel-labs/skills/tree/main/skills/find-skills) 和 [Context Optimization](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/tree/main/skills/context-optimization)。

助手是否发起命令取决于宿主和模型。无 Python 时仍可依据入口说明手动匹配。缩短入口不代表每个任务都能减少总消耗。
