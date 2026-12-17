# 万事屋 · 安装与同名包校验

项目 [eri8800/skills-yorozuya](https://github.com/eri8800/skills-yorozuya) · 技能目录 [skills/yorozuya](skills/yorozuya) · 0.8.6 beta

## 第一次安装

> 请从 https://github.com/eri8800/skills-yorozuya/tree/main/skills/yorozuya 安装万事屋 0.8.6 beta。用同仓库根目录 verify_yorozuya.py 校验下载的技能目录。先核对仓库、技能路径和版本；如果已有同名文件，先比对内容，未经同意不要覆盖。下载失败就报告原因，不要临时创建同名技能。安装后尝试启用，并区分已下载、已安装和已启用。

## 已有同名技能怎么办

先在新建临时目录解压[仓库快照](https://github.com/eri8800/skills-yorozuya/archive/refs/heads/main.zip)。从确认可信的仓库根目录运行校验器，第二个路径可替换为要检查的实际安装目录。Python 3.9+，不需联网。请不要运行来源不明的同名包里的脚本。

~~~sh
python -I verify_yorozuya.py skills/yorozuya
python -I verify_yorozuya.py /path/to/installed/yorozuya
~~~

看到 MATCH 及版本、18 个文件，表示与记录的对应快照逐字节相同。旧版匹配仍然是旧版。校验失败可能来自文件缺失、额外文件、换行转换、本地修改或版本不同，不能据此断定恶意。校验不验证发布者身份，校验器本身要来自可信渠道。

如需更换，先在技能目录之外备份原件，确认新副本完整且本人同意替换后，再将整个 skills/yorozuya 目录放到客户端指定的技能位置。旧的工作区副本与用户级副本都需排查，避免加载错误。不要把个人经验一起复制或公开。

## 验证启用

在安装所在的环境中新开对话，单独输入 `$yorozuya`。确认欢迎页显示 0.8.6 beta 和八项服务，回复 04 检查是否进入办公助手。不能加载时查看该环境的技能列表与访问权限。安装成功与助手实际启用是两个独立状态。
