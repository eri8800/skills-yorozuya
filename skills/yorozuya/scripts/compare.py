"""Compare paired, independently checked outputs. No code execution or persistent writes."""
import json, sys, statistics, math

def exact(value):
    return json.dumps(value,sort_keys=True,allow_nan=False,separators=(",",":"))

def compare(data):
    metric=data["metric"]
    if metric not in ("reads","steps","calls","ms"):raise ValueError("metric")
    cases=data["cases"]
    if len(cases)<2:raise ValueError("need two independent cases")
    seen=set()
    results=[]
    for c in cases:
        key=c["id"]
        if not isinstance(key,str) or not key.strip() or key in seen:raise ValueError("case id")
        seen.add(key)
        costs=[]
        for name in ("old","new"):
            values=c[name]["cost"]
            if not isinstance(values,list) or len(values)<(5 if metric=="ms" else 1):raise ValueError("samples")
            if any(type(v) not in (int,float) or not math.isfinite(v) or v<0 for v in values):raise ValueError("cost")
            if any(type(v)!=int for v in values) and metric!="ms":raise ValueError("counts")
            costs.append(statistics.median(values))
        if len(c["old"]["cost"])!=len(c["new"]["cost"]):raise ValueError("unpaired samples")
        expected=exact(c["expected"])
        if any(exact(c[n]["output"])!=expected for n in ("old","new")):
            return {"decision":"keep","reason":"output mismatch","case":key}
        if c["checks_passed"] is not True:
            return {"decision":"keep","reason":"constraints not verified","case":key}
        results.append(costs)
    old,new=map(sum,zip(*results))
    better=old>0 and new<old and all(b<=a for a,b in results)
    if metric=="ms":better=better and new<=old*0.9 and all(b<=a*0.9 for a,b in results)
    return dict(decision="candidate" if better else "keep",metric=metric,old=old,new=new,cases=len(results))

if __name__=="__main__":
    try: print(json.dumps(compare(json.load(sys.stdin.buffer))))
    except (ValueError,TypeError,KeyError,OverflowError) as exc:
        print(json.dumps(dict(decision="keep",reason="invalid evidence: "+str(exc))))
        sys.exit(2)
