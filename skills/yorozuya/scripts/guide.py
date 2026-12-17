"""Offline discovery and portable handbook. Python 3.9+, standard library only."""
import argparse, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
topics = [
    ("自动寻找办法","主动发现与节省上下文","直接说哪里慢、重复或费 Token。助手优先检查已有技能，只加载相关规则。缺少能力时按权限查公开来源，不会自动安装。"),
    ("什么时候会等你点头","动工前的三档确认","简单明确的小事直接做。步骤多但方向明确、成本可控时，先说清做法，接着做。方向有歧义、预计耗时长或返工代价高时，先讲清目标、方法、交付物和关键假设，必要时给个小样，等你确认再动工。同一方案确认一次就够。"),
    ("说不清也能开始","想法还没成形时","说一句上次遇到的麻烦，或者说“先给我两个例子”。助手会帮你把想法整理成可执行的任务。你可以随时说“都不对”或“先听我说完”。"),
    ("试试更省事的做法","主动优化","遇到重复步骤时，助手会尝试在副本上比较两种做法。也可以说“看看哪些步骤能合并，先验证结果”。你会看到实际节省的指标。证据不足时保留原做法，候选不会自动替换已确认的流程。"),
    ("开始工作","开始工作","在支持技能的 AI 中选择 yorozuya（Codex 可输入 `$yorozuya`）。纯对话可附上 SKILL.md 并说明目标。安装只把文件放到设备上。单独唤起后会显示灯笼标题、启用状态和八项委托。回复 04 进入办公助手，回复 08 自由委托，也可以直接说任务。未能加载时请刷新技能列表或新开对话再唤起。也可以直接附上材料，说想做什么。"),
    ("想法还不清楚","引导界面","试着说“我只有一份旧成品，不知道怎么开始”。先从一个选择入手。说“还没想好”可看虚构演示，不保存演示内容。"),
    ("查找帮手","按任务找技能","说“帮我找能处理这份材料的技能”。助手先查已有技能，缺少时再查可访问的目录。找到候选不等于已安装或有账号权限。"),
    ("使用已有工具","按任务接入现有工具","直接说明交付物，例如“提取数量并标出页码”。工具取决于当前会话，云端未必能读本机文件。"),
    ("留下经验","本机记忆工具","说“只改这一次”或“以后这样做”。持久记忆需要 Python 3.9+ 和可写的私人目录。默认 ~/.skill-seed 为本地明文库，共享设备请使用隔离目录。可要求查看、暂停、回退、关闭自动积累或删除指定经验。"),
    ("查看变化","用对话说明成长","问“你上次学到了什么？”未保存的推测不能算已掌握。"),
    ("更新说明","生成使用说明","说“按我现在能用的工具重写说明书”。会重新核对当前能力。分享前移除私人路径、记录和账户信息。")
]
groups = ["pdf 扫描件 文档提取","表格 报表 spreadsheet spreadsheets excel xlsx csv","邮件 邮箱 email gmail outlook","幻灯片 演示文稿 presentations powerpoint pptx","图片 图像 imagegen","文档 documents docx word","日历 calendar 日程","电脑操作 computer-use 桌面操作"]
groups.append("ocr 文字识别 扫描件 识别图片")
def default_roots():
    import os
    home=Path(os.environ.get("CODEX_HOME") or Path.home()/".codex").expanduser()
    roots=[Path.home()/".agents/skills",home/"skills"]
    base=home/"plugins/cache"
    def version(p):
        return tuple(int(x) for x in re.findall(r"[0-9]+",p.parent.name))
    for plugin in sorted(base.glob("*/*")):
        choices=[p for p in plugin.glob("*/skills") if p.is_dir() and p.resolve().is_relative_to(base.resolve())]
        if choices:roots.append(max(choices,key=version))
    return roots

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
                score=sum(40 if w==name.casefold() else 4 if w in name.casefold() else 1 if w in desc else 0 for w in terms)
                if score:hits.append(dict(name=name,score=score,path=str(path)))
    return sorted(hits,key=lambda h:(-h["score"],h["name"]))[:8]
def handbook():
    src=(HERE/"SKILL.md").read_text(encoding="utf-8-sig")
    for ref in sorted((HERE/"references").glob("*.md")):
        src+="\n"+ref.read_text(encoding="utf8")
    sections=set(re.findall(r"(?m)^## (.+)$",src))
    blocks=["# 万事屋 0.8.6 beta · 使用说明","通用版。实际可用工具以当前 AI 会话为准。"]
    for title,key,body in topics:
        if key in sections:blocks.append("## "+title+"\n\n"+body)
    return "\n\n".join(blocks)+"\n"
def route(query, roots, gap=False):
    q=re.sub(r"\s+","",query.casefold())
    direct={"action":"direct","scanned":False}
    # Respect explicit stop requests before inspecting any directory.
    if re.search(r"(?:(?<![识分区鉴判])别|不要|不用|无需|不必|禁止|取消|停止|暂不|不想|不需要)(?:再|去|帮我|自动|主动|给我|继续|进行|任何){0,4}(?:查|搜|找|调用|推荐|扫描|提效|优化|安装|联网)|(?:donot|don't|never)(?:search|lookfor|scan)",q):
        return direct
    if re.search(r"^(?:请|帮我|只|仅|先|就|能否)*(?:解释|翻译|定义|说明一下|什么叫|什么是|科普)|(?:是什么意思|是啥意思|什么意思|是什么东西|怎么读|怎么拼|字改成|改成什么|是什么)[？?。]*$",q):
        return direct
    context=bool(re.search(r"(?:token|上下文).{0,8}(?:省|少|多|贵|高|太|浪费|长|满|超|爆|耗|优化)|(?:节省|省|减少|太费|太多|消耗|优化|缩短|压缩|降低|浪费|节约|少用|少花|节约点).{0,8}(?:token|上下文)|(?:重复|反复|来回|多次|一遍遍|一再).{0,4}(?:读|加载|扫描)|长文档太长|输入太长|reduce.*tokens",q))
    repeated=bool(re.search(r"重复做|反复做|总出错|又错了|总是错|返工|提效|优化流程|自动化|少做.{0,3}步|简化.{0,6}(?:流程|步骤)|(?:每次|每天|每个?(?:星期|礼拜|月|季度|周|工作日|年度)|天天|老是|反复|总是|一遍遍).{0,8}(?:都要|都得|重新|手动|复制|粘贴|抄|出错|犯错|录入|重做)|(?:同一|相同).{0,5}(?:错|问题).{0,8}(?:次|遍|再|反复)|(?:重复|反复).{0,5}(?:劳动|工作|操作|出错|错误)|automate",q))
    discover=bool(re.search(r"(?:找|搜|推荐|有无|有没有|缺|需要|查查|查一下|挑|帮我选).{0,24}(?:技能|工具|插件|扩展|skill)|(?:技能|插件|工具).{0,8}(?:哪里找|推荐|能用|可用)|find.*skill|search.*skill",q))
    if not any((gap,context,repeated,discover)):return direct
    if roots is None:roots=default_roots()
    terms=["guard-the-context-window context-optimization"] if context else []
    domains=[group for group in groups if any(x in q for x in group.split())]
    terms.extend(group.split()[0] for group in domains)
    if discover or gap:
        terms.extend(w for w in re.findall(r"[a-z][a-z0-9_-]{2,}",query.casefold())[:4] if w not in ("skill","skills","token","tokens"))
    if repeated:terms.append("correct reflect" if "错" in q else "automate-me correct reflect")
    if (discover or gap) and not terms:terms.append("find-skills")
    cache={}
    hits=[search(term,roots,cache) for term in dict.fromkeys(terms)]
    picks=[]
    for rank in range(8):
        for results in hits:
            if rank<len(results) and results[rank] not in picks and len(picks)<3:
                picks.append(results[rank])
    leads=[]
    if context:leads.append("https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/tree/main/skills/context-optimization")
    if discover or gap or not picks:leads.append("https://github.com/vercel-labs/skills/tree/main/skills/find-skills")
    return {"action":"verify_local" if picks else "check_catalog","read_count":len(cache),"candidates":picks,"unverified_links":leads,"review":context or repeated}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["find","guide","batch","route"])
    p.add_argument("query",nargs="*")
    p.add_argument("--root",action="append")
    p.add_argument("--out",type=Path)
    p.add_argument("--gap",action="store_true")
    a=p.parse_args()
    if a.action=="route":
        print(json.dumps(route(" ".join(a.query),a.root,a.gap)))
        sys.exit()
    if a.action in ("find","batch"):
        if not a.query:p.error("query required")
        cache={}
        roots=a.root or default_roots()
        results=[search(q,roots,cache) for q in a.query]
        print(json.dumps(results[0] if a.action=="find" else results))
    elif a.out:
        with a.out.open("x",encoding="utf-8") as out:out.write(handbook())
    else:sys.stdout.buffer.write(handbook().encode("utf-8"))


