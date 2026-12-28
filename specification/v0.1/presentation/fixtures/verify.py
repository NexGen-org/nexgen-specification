"""Offline Presentation contract tests. Not a production validator/renderer."""
import copy, json, runpy
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent.parent/"integration"/"fixtures"))
from typed_json import equal, contains, count, index, matches
from jsonschema import Draft202012Validator, ValidationError
from referencing import Registry, Resource

root=Path(__file__).resolve().parent
spec=root.parent.parent
# Reuse the prior contract oracle and fixture corpus, including its own self-tests.
prior=runpy.run_path(str(spec/"plan/fixtures/verify.py"))
schemas=[json.loads((spec/(n+"/schemas/"+n+".schema.json")).read_text()) for n in ("resource","intent","plan","presentation")]
registry=Registry().with_resources([("urn:nexgen:"+n+":0.1.0",Resource.from_contents(s)) for n,s in zip(("resource","intent","plan","presentation"),schemas)])
schema=schemas[-1]
for s in schemas: Draft202012Validator.check_schema(s)
def validate(name,x):
    Draft202012Validator({"$ref":schema["$id"]+"#/$defs/"+name},registry=registry).validate(x)
def need(ok,why):
    if not ok: raise ValueError(why)
def edit(x,changes):
    for c in changes:
        t=x
        for k in c["path"][:-1]: t=t[k]
        k=c["path"][-1]
        if c["op"]=="remove": del t[k]
        else:t[k]=c["value"]
def source(name):
    pc=next(x for x in json.loads((spec/"plan/fixtures/cases.json").read_text())["cases"] if x["name"]==("compare" if name=="detail" else name))
    f=json.loads((spec/"plan/fixtures"/(pc["base"]+".json")).read_text())
    edit(f,pc["changes"])
    if name=="detail":
        i=f["intent"]; i["goal"]="detail"; i["intentId"]="detail"; i["recordIds"]=i["recordIds"][:1]
        for k in ("candidate","validatedPlan"):f[k]["operations"]=f[k]["operations"][:1]
        f["executionResponses"]["results"]=f["executionResponses"]["results"][:1]
        v=f["validatedResult"]; v["records"]=[r for r in v["records"] if r["id"]==i["recordIds"][0]];v["scope"]["recordIds"]=i["recordIds"]
    ds,sort=prior["validate_plan"](f)
    prior["validate_results"](f,ds,sort)
    return f,sort
def generate(f,sort):
    i=f["intent"];v=f["validatedResult"]
    fields=f["manifest"]["semantics"][i["context"]["semanticsId"]]["definition"]["fields"]
    primary=next(k for k,s in fields.items() if s.get("role")=="primary-label")
    model={"id":"data-001","domainId":i["domainId"],"resourceId":i["resourceId"],"fields":fields,"records":v["records"],"scope":v["scope"],"constraints":i["constraints"],"requirements":i["requirements"],"preferences":i["preferences"],"unappliedPreferences":v["unappliedPreferences"],"effectiveSort":sort}
    ir={"id":"presentation-001","specVersion":"0.1.0","purpose":{"browse":"list","search":"list","detail":"detail","compare":"compare"}[i["goal"]],"dataRef":"data-001","fields":[primary]+sorted(set(fields)-{primary}),"hints":{"layout":"stack","density":"comfortable"}}
    return copy.deepcopy({"specVersion":"0.1.0","binding":{k:v[k] for k in ("specVersion","executionId","planId","intentRevision","intentDigest","context","budgetId")},"ir":ir,"dataModel":model})
def check(f,sort,x,profile):
    validate("presentation",x);validate("clientProfile",profile)
    i=f["intent"];v=f["validatedResult"];g=x["ir"];m=x["dataModel"]
    need(all(x["binding"][k]==v[k]==f["validatedPlan"][k] for k in x["binding"]),"execution binding")
    need(x["binding"]["intentRevision"]==i["revision"] and x["binding"]["context"]==i["context"],"intent binding")
    need(g["dataRef"]==m["id"] and g["id"]!=m["id"],"data reference")
    need((m["domainId"],m["resourceId"])==(i["domainId"],i["resourceId"]),"identity")
    fields=f["manifest"]["semantics"][i["context"]["semanticsId"]]["definition"]["fields"]
    need(equal(m["fields"],fields),"metadata changed")
    primary=[k for k,s in fields.items() if s.get("role")=="primary-label"]
    need(g["fields"]==primary+sorted(set(fields)-set(primary)),"field coverage")
    for k in ("records","scope","unappliedPreferences"):need(equal(m[k],v[k]),k+" changed")
    for k in ("constraints","requirements","preferences"):need(equal(m[k],i[k]),k+" changed")
    need(equal(m["effectiveSort"],sort),"effective sort changed")
    data_schema=f["manifest"]["schemas"][i["context"]["schemaId"]]["definition"]
    for row in m["records"]:
        Draft202012Validator(data_schema).validate(row["data"])
        for key in primary:need(type(row["data"][key]) is str and bool(row["data"][key].strip()),"empty primary label")
    purpose=g["purpose"]
    need(purpose=={"browse":"list","search":"list","detail":"detail","compare":"compare"}[i["goal"]],"wrong purpose")
    n=len(m["records"]);k=m["scope"]["kind"]
    need((purpose=="list" and k=="page") or (purpose=="detail" and k=="selection" and n==1) or (purpose=="compare" and k=="selection" and 2<=n<=5),"scope cardinality")
    h=g.get("hints",{}).get("layout","stack")
    need(h=="stack" or (h,purpose) in (("grid","list"),("table","compare")),"layout purpose")
    need(len(json.dumps(g,ensure_ascii=False).encode())<=16384 and len(json.dumps({"binding":x["binding"],"dataModel":m},ensure_ascii=False).encode())<=2097152,"size")
    return h
def render_value(value,s):
    # Test the exact formatting rule independently of UI protocol.
    if s["kind"] in ("quantity","money"):
        scale=s["scale"]; sign="-" if value<0 else ""; digits=str(abs(value)).zfill(scale+1)
        number=sign+(digits[:-scale]+"."+digits[-scale:] if scale else digits)
        return number+(" JPY "+s["basis"] if s["kind"]=="money" else " "+s["unit"])
    if s["kind"]=="boolean":return "true" if value else "false"
    return value
def layout(h,available):
    if h in available:return h
    if "stack" in available:return "stack"
    raise ValueError("baseline unavailable")

cases=json.loads((root/"cases.json").read_text())
for c in cases["cases"]:
    f,sort=source(c["base"]);x=generate(f,sort);profile=copy.deepcopy(cases["profile"])
    for t in c["changes"]:
        edit(x if t["target"]=="presentation" else profile,[t])
    try:
        h=check(f,sort,x,profile)
        actual=layout(h,c.get("available",["stack","grid","table"]))
    except (ValueError,ValidationError,KeyError,TypeError):actual="reject"
    assert actual==c["expected"],(c["name"],actual,c["expected"])
    print(c["name"],actual)
for c in cases["formatCases"]:
    actual=render_value(c["value"],c["semantic"])
    assert actual==c["expected"],(c,actual)
    print(c["name"],"format accepted")
# Regression: source itself has legitimate integer 1; derived boolean must reject.
f,sort=source("commerce")
f["validatedResult"]["records"][0]["data"]["stock"]=1
f["executionResponses"]["results"][0]["response"]["items"][0]["data"]["stock"]=1
ds,sort=prior["validate_plan"](f);prior["validate_results"](f,ds,sort)
x=generate(f,sort);x["dataModel"]["records"][0]["data"]["stock"]=True
try:check(f,sort,x,cases["profile"]);actual="accept"
except (ValueError,ValidationError,KeyError,TypeError):actual="reject"
assert actual=="reject",actual
print("integer-mutated-to-boolean",actual)
print("Presentation offline cases passed. Renderer/wire conformance, live policy, parser limits and events pending.")
