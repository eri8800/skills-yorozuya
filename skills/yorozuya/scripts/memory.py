import argparse, json, pathlib, re, sqlite3, sys

parser = argparse.ArgumentParser()
parser.add_argument("--root", type=pathlib.Path, default=pathlib.Path.home()/".skill-seed")
parser.add_argument("action", choices="list auto-on auto-off save show history use pause forget".split())
parser.add_argument("args", nargs="*")
p = parser.parse_args()
a, args = p.action, p.args
counts = {"list":[0], "auto-on":[0], "auto-off":[0], "save":[2], "show":[1,2], "use":[2]}
if len(args) not in counts.get(a,[1]):
    parser.error("wrong argument count")
k = args[0] if args else ""
if args and not re.fullmatch("[a-z][a-z0-9_-]{0,63}", k):
    parser.error("invalid key")
def emit(x):
    print(json.dumps(x, ensure_ascii=True))
db = p.root/"memory.sqlite3"
if not db.exists() and a == "list":
    emit(dict(auto=False, items=[]))
    sys.exit()
p.root.mkdir(mode=0o700, parents=True, exist_ok=True)
c = sqlite3.connect(db)
c.execute("pragma secure_delete=on")
c.executescript("""
CREATE TABLE IF NOT EXISTS cards(k TEXT,v INTEGER,status TEXT,body TEXT,created TEXT DEFAULT CURRENT_TIMESTAMP,PRIMARY KEY(k,v));
CREATE TABLE IF NOT EXISTS active(k TEXT PRIMARY KEY,v INTEGER);
CREATE TABLE IF NOT EXISTS config(id INTEGER PRIMARY KEY,enabled INTEGER);
""")
def one(sql,*values):
    row = c.execute(sql,values).fetchone()
    if not row:
        raise SystemExit("record not found")
    return row
def activate(v):
    c.execute("replace into active values(?,?)",(k,v))
with c:
    c.execute("begin immediate")
    if a == "list":
        items = []
        for key,v,live in c.execute("select k,max(cards.v),active.v from cards left join active using(k) group by k"):
            title = json.loads(one("select body from cards where k=? and v=?",key,live or v)[0])["title"]
            items.append(dict(key=key,title=title,active=live,latest=v))
        result = dict(auto=bool(one("select coalesce((select enabled from config where id=1),0)")[0]),items=items)
    elif a.startswith("auto-"):
        c.execute("replace into config values(1,?)",(a=="auto-on",))
        result = dict(auto=a=="auto-on")
    elif a == "save":
        status = args[1]
        data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        if status not in ("draft","confirmed") or not isinstance(data,dict) or set(data)!=set("title scope exclude steps checks evidence exceptions".split()) or not all(isinstance(x,str) and x.strip() for x in data.values()):
            raise SystemExit("invalid card")
        v = one("select coalesce(max(v),0)+1 from cards where k=?",k)[0]
        c.execute("insert into cards(k,v,status,body) values(?,?,?,?)",(k,v,status,json.dumps(data)))
        if status=="confirmed":
            activate(v)
        result = dict(version=v,status=status)
    else:
        latest = one("select v from cards where k=? order by v desc",k)[0]
        if a=="history":
            result = list(c.execute("select v,status,created from cards where k=? order by v",(k,)))
        elif a in ("show","use"):
            v = int(args[1]) if len(args)==2 else one("select coalesce((select v from active where k=?),?)",k,latest)[0]
            status,body = one("select status,body from cards where k=? and v=?",k,v)
            if a=="use":
                if status!="confirmed":
                    raise SystemExit("unconfirmed version")
                activate(v)
            result = dict(version=v,status=status,active=bool(c.execute("select 1 from active where k=? and v=?",(k,v)).fetchone()),card=json.loads(body))
        else:
            c.execute("delete from active where k=?",(k,))
            if a=="forget":
                c.execute("delete from cards where k=?",(k,))
            result = dict(action=a,key=k)
emit(result)
