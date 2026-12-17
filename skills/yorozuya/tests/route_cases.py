from pathlib import Path
import runpy,tempfile
route=runpy.run_path(str(Path(__file__).resolve().parents[1]/"scripts/guide.py"))["route"]
original=[["帮我找个技能处理PDF","太费 Token","每次都要重复读取","这活能不能少做几步","帮我找能识别扫描件的工具","能自动化吗","每周都得重新抄一遍","一份文件来回读太浪费了","帮我搜一下有没有能用的插件","同一个错误犯了三次，想办法解决"],["把周五五改成周五","你好","翻译这段话","Token 是什么意思","不用找技能，直接回答","把技能包三个字改成工具","仅解释上下文是什么意思","先别找插件","什么叫返工","这次不用提效，只改标题"]]
extra=[["帮忙推荐一个能处理发票的插件","想把流程简化几个步骤","每个月都得重新录入","帮我压缩一下上下文","能不能找一下适合图片的工具","想少用一点Token","我每天手动复制这一列","请找个技能分别查两个文件"],["别再帮我找工具了","暂时不要搜索技能","不用扫描目录","只解释一下什么叫自动化","先别去查插件","把这句话翻译成英文","介绍一下万事屋","别再优化流程"]]
with tempfile.TemporaryDirectory() as t:
    for cases in (original,extra):
        for should,group in zip((True,False),cases):
            wrong=[]
            for q in group:
                out=route(q,[t])
                if (out["action"]!="direct")!=should:wrong.append(q)
            print(len(group)-len(wrong),"/",len(group),wrong)
            assert not wrong
    assert not route("先别找插件",None,True)["scanned"]
    for name in ("pdf","documents","find-skills"):
        sub=Path(t)/name
        sub.mkdir()
        (sub/"SKILL.md").write_text("---\nname: "+name+"\ndescription: pdf documents spreadsheets\n---",encoding="utf8")
    assert route("帮我找个技能处理PDF",[t])["candidates"][0]["name"]=="pdf"
