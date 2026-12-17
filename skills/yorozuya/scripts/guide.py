"""Offline discovery and portable handbook. Python 3.9+, standard library only."""
import argparse, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
topics = [
    ("说不清也能开始","想法还没成形时","说一句上次遇到的麻烦，或者说“先给我两个例子”。助手会帮你把想法整理成可执行的任务。你可以随时说“都不对”或“先听我说完”。"),
    ("试试更省事的做法","主动优化","遇到重复步骤时，助手会尝试在副本上比较两种做法。也可以说“看看哪些步骤能合并，先验证结果”。你会看到实际节省的指标。证据不足时保留原做法，候选不会自动替换已确认的流程。"),
    ("开始工作","开始工作","在支持技能的 AI 中选择 yorozuya（Codex 可输入 `$yorozuya`）。纯对话可附上 SKILL.md 并说明目标。单独唤起时直接进入引导界面。也可以直接附上材料，说想做什么。"),
    ("想法还不清楚","引导界面","试着说“我只有一份旧成品，不知道怎么开始”。先从一个选择入手。说“还没想好”可看虚构演示，不保存演示内容。"),
    ("查找帮手","按任务找技能","说“帮我找能处理这份材料的技能”。助手先查已有技能，缺少时再查可访问的目录。找到候选不等于已安装或有账号权限。"),
    ("使用已有工具","按任务接入现有工具","直接说明交付物，例如“提取数量并标出页码”。工具取决于当前会话，云端未必能读本机文件。"),
    ("留下经验","本机记忆工具","说“只改这一次”或“以后这样做”。持久记忆需要 Python 3.9+ 和可写的私人目录。默认 ~/.skill-seed 为本地明文库，共享设备请使用隔离目录。可要求查看、暂停、回退、关闭自动积累或删除指定经验。"),
    ("查看变化","用对话说明成长","问“你上次学到了什么？”未保存的推测不能算已掌握。"),
    ("更新说明","生成使用说明","说“按我现在能用的工具重写说明书”。会重新核对当前能力。分享前移除私人路径、记录和账户信息。")
]
groups = ["pdf 扫描件 文档提取","表格 报表 spreadsheet spreadsheets excel xlsx csv","邮件 邮箱 email gmail outlook","幻灯片 演示文稿 presentations powerpoint pptx","图片 图像 imagegen","文档 documents docx word","日历 calendar 日程","电脑操作 computer-use 桌面操作"]
def search(query, roots, cache=None):
    if cache is None:cache={}
    q=query.casefold()
    terms=set(re.findall(r"[a-z0-9_-]{2,}|[一-鿿]{2,}",q))
    for group in groups:
        words=group.split()
        if any(w in q for w in words):
            terms.update(words)
    hits=[]
    seen=set()
    for base in roots:
        base=Path(base).expanduser().resolve()
        if not base.is_dir():continue
        for pattern in ("SKILL.md","*/SKILL.md","*/*/SKILL.md","*/skills/*/SKILL.md"):
            for f in base.glob(pattern):
                try:
                    path=f.resolve()
                    if not path.is_relative_to(base) or path in seen:continue
                    seen.add(path)
                    if path not in cache:
                        with path.open(encoding="utf-8-sig") as fp: cache[path]=fp.read(8192)
                    head=cache[path]
                except (OSError,UnicodeError):continue
                parts=re.split(r"(?m)^---[ \t]*\r?$",head,maxsplit=2)
                if len(parts)!=3 or parts[0].strip():continue
                fields=dict(re.findall(r"(?m)^(name|description):[ \t]*([^\r\n]+)",parts[1]))
                name=fields.get("name","").strip().strip(chr(34)+chr(39))
                if not re.fullmatch(r"[a-zA-Z0-9_-]+",name) or name=="yorozuya":continue
                desc=fields.get("description","").casefold()
                score=sum(8 if w==name.casefold() else 4 if w in name.casefold() else 1 if w in desc else 0 for w in terms)
                if score:hits.append(dict(name=name,score=score,path=str(path)))
    return sorted(hits,key=lambda h:(-h["score"],h["name"]))[:8]
def handbook():
    src=(HERE/"SKILL.md").read_text(encoding="utf-8-sig")
    sections=set(re.findall(r"(?m)^## (.+)$",src))
    blocks=["# 万事屋 8.1 · 使用说明","通用版。实际可用工具以当前 AI 会话为准。"]
    for title,key,body in topics:
        if key in sections:blocks.append("## "+title+"\n\n"+body)
    return "\n\n".join(blocks)+"\n"
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["find","guide","batch"])
    p.add_argument("query",nargs="*")
    p.add_argument("--root",action="append")
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    if a.action in ("find","batch"):
        if not a.query:p.error("query required")
        cache={}
        results=[search(q,a.root or ["~/.agents/skills","~/.codex/skills"],cache) for q in a.query]
        print(json.dumps(results[0] if a.action=="find" else results))
    elif a.out:
        with a.out.open("x",encoding="utf-8") as out:out.write(handbook())
    else:sys.stdout.buffer.write(handbook().encode("utf-8"))


