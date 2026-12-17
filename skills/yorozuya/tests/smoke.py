import json,subprocess,sys,tempfile,pathlib
base=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as d:
    def run(*args,root="a",bad=False):
        p=subprocess.run([sys.executable,str(base/"scripts/memory.py"),"--root",d+"/"+root,*args],input=json.dumps(card).encode(),capture_output=True)
        assert (p.returncode!=0)==bad,p.stderr
        if not bad:return json.loads(p.stdout)
    card=dict.fromkeys("title scope exclude steps checks evidence exceptions".split(),"测试")
    assert run("list")==dict(auto=False,items=[])
    run("auto-on")
    run("save","order","confirmed")
    card["steps"]="反序"
    run("save","order","draft")
    assert run("show","order")["card"]["steps"]=="测试"
    run("use","order","2",bad=True)
    run("save","order","confirmed")
    assert run("show","order")["card"]["steps"]=="反序"
    assert run("list",root="b")==dict(auto=False,items=[])
    assert run("list")["auto"]
    run("use","order","1")
    assert run("show","order")["version"]==1
    run("pause","order")
    assert not run("show","order")["active"]
    assert len(run("history","order"))==3
    run("auto-off")
    run("forget","order")
    assert run("list")==dict(auto=False,items=[])
    guide=str(base/"scripts/guide.py")
    def call(*args):
        return subprocess.check_output([sys.executable,guide,*args]).decode("utf8")
    assert call("guide").splitlines()==(base/"使用说明.md").read_text(encoding="utf8").splitlines()
    folder=pathlib.Path(d)/"pdf"
    folder.mkdir()
    (folder/"SKILL.md").write_text("---\nname: pdf\ndescription: pdf\n---",encoding="utf8")
    hits=json.loads(call("batch","PDF","unknownxyz","--root",d))
    assert hits[0][0]["name"]=="pdf" and not hits[1]
    def compare():
        return json.loads(subprocess.check_output([sys.executable,str(base/"scripts/compare.py")],input=json.dumps(dict(metric="reads",cases=cases)).encode()))["decision"]
    cases=[dict(id=str(i),expected=i,old=dict(output=i,cost=[3]),new=dict(output=i,cost=[1]),checks_passed=True) for i in range(2)]
    assert compare()=="candidate"
    cases[1]["new"]["output"]=99
    assert compare()=="keep"
    print("PASS: isolated memory, handbook, discovery, comparison")

# Synthetic regression fixture. No private data or live tools.
def total(groups):
    return sum(sum(rows) if rows else subtotal for rows,subtotal in groups)
samples=[([([10,15],25),([15],None)],40),([([12,18],None),([],22)],52)]
assert all(total(g)==n for g,n in samples)
assert sum(sum(rows) for rows,_ in samples[1][0])!=52
print("PASS: synthetic corrections")

with tempfile.TemporaryDirectory() as sandbox:
    def route(q,*args):
        return json.loads(call("route",q,"--root",sandbox,*args))
    assert not route("改一个错字")["scanned"]
    assert route("太费 Token")["action"]=="check_catalog"
    for name in ("principle-guard-the-context-window","find-skills","correct","ocr","pdf"):
        folder=pathlib.Path(sandbox)/name
        folder.mkdir()
        (folder/"SKILL.md").write_text("---\nname: "+name+"\ndescription: test\n---",encoding="utf8")
    for phrase in ("消耗太多token","每次都要重复读取文件","上下文太长"):
        assert route(phrase)["candidates"][0]["name"]=="principle-guard-the-context-window"
    assert route("总出错")["review"]
    assert route("找个技能")["candidates"][0]["name"]=="find-skills"
    assert "ocr" in [h["name"] for h in route("ocr","--gap")["candidates"]]
    test=route("找技能处理PDF，太费Token，又错了")
    assert test["read_count"]==5 and len(test["candidates"])<=3
    assert len(list((base/"references").glob("*.md")))==6
    print("PASS: direct, fallback, local match, correction, gap, bounded batch")
