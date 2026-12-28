"""Offline contract fixture oracle; no live AI, production Resolver or security claims."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent.parent/"integration"/"fixtures"))
from typed_json import equal, contains, count, index, matches
from jsonschema import Draft202012Validator, ValidationError

root = Path(__file__).resolve().parent
schema = json.loads((root.parent / "schemas" / "intent.schema.json").read_text())
manifest_schema = json.loads((root.parent.parent / "domain" / "schemas" / "manifest.schema.json").read_text())
resource_schema = json.loads((root.parent.parent / "resource" / "schemas" / "resource.schema.json").read_text())
Draft202012Validator.check_schema(manifest_schema)
Draft202012Validator.check_schema(resource_schema)
validators = {}
for name in schema["$defs"]:
    part={"$schema":schema["$schema"],"$defs":schema["$defs"],"$ref":"#/$defs/"+name}
    Draft202012Validator.check_schema(part)
    validators[name]=Draft202012Validator(part)

def need(v,msg):
    if not v: raise ValueError(msg)
def check(name,doc):
    validators[name].validate(doc)
def resource_check(name,doc):
    Draft202012Validator({"$schema":resource_schema["$schema"],"$defs":resource_schema["$defs"],"$ref":"#/$defs/"+name}).validate(doc)
def sort_unique(sorts):
    need(len({x["field"] for x in sorts})==len(sorts),"duplicate sort field")
def load_domain(f):
    m=f["manifest"]
    Draft202012Validator(manifest_schema).validate(m)
    defs={}
    resources={r["id"]:r for r in m["resources"]}
    need(len(resources)==len(m["resources"]),"duplicate resource")
    for r in resources.values():
        resource_check("dataSchema",m["schemas"][r["schemaId"]]["definition"])
        resource_check("semantics",m["semantics"][r["semanticsId"]]["definition"])
    for d in m["intents"]:
        need(d["id"] not in defs,"duplicate intent")
        check("intentDefinition",d["definition"])
        r=resources[d["resourceId"]]
        t=d["definition"]; goal=t["goal"]
        need(d["operation"]==("resource.query" if goal in ("browse","search") else "resource.get"),"goal operation mismatch")
        need(d["operation"] in r["capabilities"] and d["operation"] in m["capabilities"],"undeclared operation")
        q=m["semantics"][r["semanticsId"]]["definition"]["query"]
        for k,ops in t["allowedFilters"].items(): need(set(ops)<=set(q["filterable"].get(k,[])),"unsupported field declaration")
        need(set(t["allowedSort"])<=set(q["sortable"]),"unsupported sort declaration")
        if "defaultSort" in t:
            sort_unique(t["defaultSort"])
            need(all(s["field"] in t["allowedSort"] for s in t["defaultSort"]),"default sort unavailable")
        if goal=="browse": need(not t["allowedFilters"],"browse cannot filter")
        defs[d["id"]]=d
    default=defs[m["defaultIntent"]]
    need(default["definition"]["goal"]=="browse" and default["operation"] in f["effective"]["operations"],"default not executable browse")
    need(all(x["field"] in f["effective"]["sortable"] for x in default["definition"]["defaultSort"]),"default sort unavailable")
    return defs,resources

def binding(v):
    return {k:x for k,x in v.items() if k not in ("label","role")}
def validate_constraints(p,d,r,m,effective):
    t=d["definition"]
    sem=m["semantics"][r["semanticsId"]]["definition"]["fields"]
    props=m["schemas"][r["schemaId"]]["definition"]["properties"]
    # exact integer range contradiction check; non-numeric compound predicates are checked by result validator.
    bounds={}
    for c in p["constraints"]:
        k=c["field"]; op=c["operator"]
        need(c["semantic"]==binding(sem[k]),"semantic mismatch")
        need(op in t["allowedFilters"].get(k,[]) and op in effective["filterable"].get(k,[]),"filter not allowed")
        prop=props[k]
        values=c["value"] if op=="in" else [c["value"]]
        for v in values:
            if op=="contains":
                need(isinstance(v,str) and len(v)>0 and len(v)<=prop["maxLength"],"invalid substring")
            else: Draft202012Validator(prop).validate(v)
        if prop["type"]=="integer":
            lo,hi,allowed=bounds.get(k,(prop.get("minimum",-9007199254740991),prop.get("maximum",9007199254740991),set(prop["enum"]) if "enum" in prop else None))
            v=c["value"]
            if op=="gte": lo=max(lo,v)
            if op=="gt": lo=max(lo,v+1)
            if op=="lte": hi=min(hi,v)
            if op=="lt": hi=min(hi,v-1)
            if op in ("eq","in"):
                vals={v} if op=="eq" else set(v)
                allowed=vals if allowed is None else allowed & vals
            need(lo<=hi and (allowed is None or any(lo<=x<=hi for x in allowed)),"contradictory numeric predicates")
            bounds[k]=(lo,hi,allowed)
    sort_unique(p["requirements"]["sort"]); sort_unique(p["preferences"]["sort"])
    permitted=set(t["allowedSort"]) & set(effective["sortable"])
    need(all(x["field"] in permitted for x in p["requirements"]["sort"]),"required sort unavailable")
    need(all(x["field"] in sem for x in p["preferences"]["sort"]),"unknown preference field")
    applied=list(p["requirements"]["sort"]); unapplied=[]
    for pref in p["preferences"]["sort"]:
        if pref in applied: continue
        if any(x["field"]==pref["field"] for x in applied): reason="conflicts-with-required-sort"
        elif pref["field"] not in permitted: reason="not-supported"
        elif len(applied)>=2: reason="sort-budget"
        else:
            applied.append(pref); continue
        unapplied.append({**pref,"reason":reason})
    return unapplied

def validate_proposal(f,defs,resources):
    m=f["manifest"]; p=f["proposal"]
    check("proposal",p)
    d=defs[p["intentId"]]; r=resources[d["resourceId"]]
    need(p["domainId"]==m["domainId"] and p["resourceId"]==d["resourceId"],"identity mismatch")
    need(p["goal"]==d["definition"]["goal"],"goal mismatch")
    need(d["operation"] in f["effective"]["operations"],"operation not allowed")
    n=len(p["recordIds"]); goal=p["goal"]
    need((goal in ("browse","search") and n==0) or (goal=="detail" and n==1) or (goal=="compare" and 2<=n<=5),"selection cardinality")
    if goal in ("detail","compare") and "maxItems" in p["requirements"]:
        need(n<=p["requirements"]["maxItems"],"selection exceeds hard limit")
    return validate_constraints(p,d,r,m,f["effective"])

def validate_resolved(f,unapplied):
    r=f["resolved"]
    check("resolved",r)
    need(r["context"]==f["context"],"context mismatch")
    need(all(equal(r[k],v) for k,v in f["proposal"].items()),"proposal changed")
    need(equal(r["unappliedPreferences"],unapplied),"preference notice mismatch")
    if r["source"]=="default":
        need(r["intentId"]==f["manifest"]["defaultIntent"] and r["goal"]=="browse" and not r["constraints"] and not r["recordIds"] and not r["requirements"]["sort"] and "maxItems" not in r["requirements"] and not r["preferences"]["sort"],"default changed")

def run(f):
    try: defs,resources=load_domain(f)
    except (ValidationError,ValueError,KeyError,TypeError) as e:return "reject","definition",str(e)
    try: unapplied=validate_proposal(f,defs,resources)
    except (ValidationError,ValueError,KeyError,TypeError) as e:return "reject","proposal",str(e)
    try: validate_resolved(f,unapplied)
    except (ValidationError,ValueError,KeyError,TypeError) as e:return "reject","resolved",str(e)
    return "accept","resolved",""

def load_case(case):
    f=json.loads((root/(case["base"]+".json")).read_text())
    for change in case["changes"]:
        target=f
        for k in change["path"][:-1]: target=target[k]
        k=change["path"][-1]
        if change["op"]=="remove": del target[k]
        else: target[k]=change["value"]
    return f

cases=json.loads((root/"cases.json").read_text())["cases"]
for case in cases:
    actual,stage,why=run(load_case(case))
    assert (actual,stage)==(case["expected"],case["stage"]),(case["name"],actual,stage,why)
    print(case["name"],actual,stage)

# Natural-language cases are fixed expected annotations, not general natural-language coverage.
# Compare independently annotated required goal/constraints/order/selection to candidate and evidence.
def natural_case(candidate,text,expected):
    check("naturalCandidate",candidate)
    need(equal(candidate["proposal"],expected),"candidate differs from independent annotation")
    p=candidate["proposal"]
    targets={("goal",0)}
    for k,seq in [("constraint",p["constraints"]),("required-sort",p["requirements"]["sort"]),("preferred-sort",p["preferences"]["sort"]),("record-id",p["recordIds"])]:
        targets.update((k,i) for i in range(len(seq)))
    if "maxItems" in p["requirements"]: targets.add(("max-items",0))
    observed=set()
    for e in candidate["evidence"]:
        need(0<=e["start"]<e["end"]<=len(text),"invalid span")
        observed.add((e["target"],e["index"]))
    need(observed==targets,"missing/unknown span targets")

def update_case(previous,patch,next_intent):
    check("resolved",previous);check("intentUpdate",patch);check("resolved",next_intent)
    need(patch["baseRevision"]==previous["revision"] and next_intent["revision"]!=previous["revision"],"stale revision")
    expected=json.loads(json.dumps(previous)); change=patch["change"]
    expected["revision"]=next_intent["revision"]
    expected["source"]="explicit"
    need(not equal(change["before"],change["after"]) if "before" in change and "after" in change else True,"no-op")
    need(next_intent["source"]=="explicit","explicit user update source")
    if change["op"] in ("add","remove","replace"):
        constraints=expected["constraints"]
        if change["op"] in ("remove","replace"):
            need(count(constraints,change["before"])==1,"missing constraint")
            i=index(constraints,change["before"])
            if change["op"]=="remove":constraints.pop(i)
            else:constraints[i]=change["after"]
        else:
            need(not contains(constraints,change["after"]),"duplicate constraint")
            constraints.append(change["after"])
    elif change["op"] in ("replace-required-sort","replace-preferred-sort"):
        target=expected["requirements" if change["op"]=="replace-required-sort" else "preferences"]
        need(equal(target["sort"],change["before"]),"sort base mismatch")
        target["sort"]=change["after"]
        # Derived notices are recomputed by normal Resolver; fixture here tests preservation only.
        expected["unappliedPreferences"]=next_intent["unappliedPreferences"]
    elif change["op"]=="replace-max-items":
        target=expected["requirements"]
        need(equal(target.get("maxItems"),change["before"]),"limit base mismatch")
        if change["after"] is None:target.pop("maxItems",None)
        else:target["maxItems"]=change["after"]
    need(equal(expected,next_intent),"non-target fields changed")

extra=json.loads((root/"resolution-cases.json").read_text())
for case in extra["natural"]:
    try:natural_case(case["candidate"],case["text"],case["expectedProposal"]); outcome="accept"
    except (ValidationError,ValueError,KeyError,TypeError):outcome="reject"
    assert outcome==case["expected"],(case["name"],outcome)
    print(case["name"],outcome,"natural-fixture")
for case in extra["updates"]:
    try:update_case(case["previous"],case["patch"],case["next"]); outcome="accept"
    except (ValidationError,ValueError,KeyError,TypeError):outcome="reject"
    assert outcome==case["expected"],(case["name"],outcome)
    print(case["name"],outcome,"update-fixture")
for case in extra["outcomes"]:
    check("resolutionResult",case["result"])
    print(case["name"],"accept","outcome-shape")
print("Offline fixture checks passed; live AI, Plan/Result/UI and runtime state/authorization tests pending.")

