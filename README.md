# 万事屋 · Yorozuya 0.8.5 beta

万事屋通过对话理清需求，由 AI 选择工具、安排步骤。它用本地 SQLite 保存经你确认的工作习惯和规则版本，还能比较不同做法的结果和成本。

## 在 Codex 中安装

把这句话发给支持技能安装的 Codex：

> 请使用技能安装器从 https://github.com/eri8800/skills-yorozuya/tree/main/skills/yorozuya 安装万事屋。安装后尝试在本次对话启用，告诉我是否启用成功、能做什么，并给一个例子。如果现在不能启用，请告诉我下一步怎么做。

安装后用 `$yorozuya` 唤起。[使用说明](skills/yorozuya/使用说明.md) · [其他 AI 接入与测试](skills/yorozuya/README.md)

MIT · 个人经验默认保存在本地，不应提交到仓库。

## 第一次用

说一句“我只知道每次做这件事都很费劲”。万事屋会从最近一次真实经历问起，先给你一小份能修改的结果。你也可以直接提交一份脱敏材料。

[新手试用与验证方法](skills/yorozuya/tests/try.md) · [技能入口](skills/yorozuya/SKILL.md)

本地脚本测试覆盖规则存取、查找、比较和模拟回归。自然语言引导效果仍需实际使用者验证。不会自动安装第三方技能。
