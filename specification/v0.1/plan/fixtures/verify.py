"""Offline design-stage contract oracle. No outbound calls, runtime ledger, real AI or auth/cache implementation."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent.parent/"integration"/"fixtures"))
from typed_json import equal, contains, count, index, matches
from jsonschema import Draft202012Validator, ValidationError
from referencing import Registry, Resource

root=Path(__file__).resolve().parent
spec=root.parent.parent
schema=json.loads((root.parent/"schemas"/"plan.schema.json").read_text())
rs=json.loads((spec/"resource"/"schemas"/"resource.schema.json").read_text())
ins=json.loads((spec/"intent"/"schemas"/"intent.schema.json").read_text())
registry=Registry().with_resources([
    ("urn:nexgen:resource:0.1.0",Resource.from_contents(rs)),
    ("urn:nexgen:intent:0.1.0",Resource.from_contents(ins))
])
def validate(s,name,doc):
    part={"$schema":s["$schema"],"$defs":s["$defs"],"$ref":"#/$defs/"+name}
    Draft202012Validator.check_schema(part)
    Draft202012Validator(part,registry=registry).validate(doc)
for s in (schema,rs,ins): Draft202012Validator.check_schema(s)
def need(ok,msg):
    if not ok: raise ValueError(msg)

def semantic_binding(s):
    return {k:v for k,v in s.items() if k not in ("label","role")}
def canonical_filters(filters):
    normalized=[]
    for f in filters:
        v=dict(f)
        if v["operator"]=="in":v["value"]=sorted(v["value"],key=lambda x:json.dumps(x,sort_keys=True))
        normalized.append(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(",",":")))
    return sorted(normalized)
def field_allowed(f,i,d,schema,semantic):
    k=f["field"];op=f["operator"]
    need(f["semantic"]==semantic_binding(semantic["fields"][k]),"semantic binding mismatch")
    need(op in d["allowedFilters"].get(k,[]) and op in semantic["query"]["filterable"].get(k,[]),"undeclared predicate")
    prop=schema["properties"][k]
    for v in f["value"] if op=="in" else [f["value"]]:
        if op=="contains":need(isinstance(v,str) and 0<len(v)<=prop["maxLength"],"invalid substring")
        else:Draft202012Validator(prop).validate(v)

def expected_sort(i,definition,effective):
    allowed=set(definition["allowedSort"])&set(effective["sortable"])
    actual=list(i["requirements"]["sort"]);notices=[]
    need(len({v["field"] for v in actual})==len(actual) and all(v["field"] in allowed for v in actual),"required order denied")
    for pref in i["preferences"]["sort"]:
        if pref in actual:continue
        if any(v["field"]==pref["field"] for v in actual):reason="conflicts-with-required-sort"
        elif pref["field"] not in allowed:reason="not-supported"
        elif len(actual)>=2:reason="sort-budget"
        else:actual.append(pref);continue
        notices.append({**pref,"reason":reason})
    need(notices==i["unappliedPreferences"],"preference notices mismatch")
    if not actual and i["goal"] in ("browse","search"):
        actual=definition["defaultSort"]
        need(all(v["field"] in allowed for v in actual),"default order denied")
    return actual
def validate_plan(f):
    i=f["intent"]; m=f["manifest"]; c=f["candidate"]; b=f["budgetPolicy"]; p=f["validatedPlan"]
    validate(ins,"resolved",i);validate(schema,"candidate",c);validate(schema,"budgetPolicy",b);validate(schema,"validatedPlan",p)
    need(i["context"]==f["context"] and i["context"]["manifestRevision"]==m["revision"],"stale context")
    need(b["policyRevision"]==i["context"]["policyRevision"],"stale budget policy")
    d=next(x for x in m["intents"] if x["id"]==i["intentId"])
    r=next(x for x in m["resources"] if x["id"]==i["resourceId"])
    need(d["resourceId"]==r["id"] and d["definition"]["goal"]==i["goal"] and m["domainId"]==i["domainId"],"intent binding")
    sem=m["semantics"][r["semanticsId"]]["definition"];data_schema=m["schemas"][r["schemaId"]]["definition"]
    validate(rs,"dataSchema",data_schema);validate(rs,"semantics",sem)
    need(i["context"]["schemaId"]==r["schemaId"] and i["context"]["schemaVersion"]==m["schemas"][r["schemaId"]]["version"] and i["context"]["semanticsId"]==r["semanticsId"] and i["context"]["semanticRevision"]==m["semantics"][r["semanticsId"]]["revision"],"schema or meaning revision")
    for ftr in i["constraints"]:
        field_allowed(ftr,i,d["definition"],data_schema,sem)
        need(ftr["operator"] in f["effective"]["filterable"].get(ftr["field"],[]),"denied filter")
    sort=expected_sort(i,d["definition"],f["effective"])
    ops=c["operations"]
    need(len(ops)<=b["maxOperations"] and len({o["id"] for o in ops})==len(ops),"operation bound/duplicates")
    for o in ops:
        q=o["request"];need(o["type"]==d["operation"] and o["type"] in m["capabilities"] and o["type"] in r["capabilities"] and o["type"] in f["effective"]["operations"],"denied operation")
        need(q["domainId"]==i["domainId"] and q["resourceId"]==i["resourceId"],"wrong target")
    if i["goal"] in ("browse","search"):
        need(len(ops)==1 and ops[0]["type"]=="resource.query","query shape")
        q=ops[0]["request"];filters=[{k:v for k,v in x.items() if k!="semantic"} for x in i["constraints"]]
        need(canonical_filters(q["filters"])==canonical_filters(filters),"required filters not exact")
        need(q["sort"]==sort,"order mismatch")
        cap=i["requirements"].get("maxItems")
        limit=min(d["definition"]["defaultLimit"],cap) if cap is not None else d["definition"]["defaultLimit"]
        cont=f.get("continuation")
        if cont is None:need(q["pagination"]=={"limit":limit,"offset":0},"untrusted pagination")
        else:
            need(cont["context"]==i["context"] and cont["intentRevision"]==i["revision"] and cont["previousPage"]["hasMore"],"stale continuation")
            prior=cont["previousRequest"]
            need(prior["domainId"]==q["domainId"] and prior["resourceId"]==q["resourceId"] and canonical_filters(prior["filters"])==canonical_filters(q["filters"]) and prior["sort"]==q["sort"],"continuation query mismatch")
            need(prior["pagination"]["limit"]==limit and cont["previousPage"]["limit"]==limit and cont["previousPage"]["offset"]==prior["pagination"]["offset"],"prior page mismatch")
            offset=cont["previousPage"]["offset"]+limit
            need(q["pagination"]=={"limit":limit,"offset":offset,"collectionRevision":cont["collectionRevision"]},"continuation mismatch")
            need(cap is None or cont["deliveredCount"]+limit<=cap,"hard count cap")
    else:
        ids=i["recordIds"]
        need((i["goal"]=="detail" and len(ids)==1) or (i["goal"]=="compare" and 2<=len(ids)<=5),"invalid selected set")
        need([o["request"]["id"] for o in ops]==ids and all(o["type"]=="resource.get" for o in ops),"selected IDs mismatch")
        need("maxItems" not in i["requirements"] or len(ids)<=i["requirements"]["maxItems"],"selection over count")
    need(p["intentRevision"]==i["revision"] and p["intentDigest"]==f["intentDigest"] and p["context"]==f["context"] and p["executionId"]==f["executionId"] and p["budgetId"]==b["budgetId"] and equal(p["operations"],ops),"validated snapshot mismatch")
    return data_schema,sort

def ordered(rows,sort):
    out=sorted(rows,key=lambda row:row["id"])
    for s in reversed(sort):out.sort(key=lambda row:row["data"][s["field"]],reverse=s["direction"]=="desc")
    return out

def validate_results(f,data_schema,sort):
    p=f["validatedPlan"]; i=f["intent"]; m=f["manifest"]; raw=f["executionResponses"]; vr=f["validatedResult"]
    validate(schema,"executionResponses",raw);validate(schema,"validatedResult",vr)
    need(raw["executionId"]==p["executionId"] and raw["planId"]==p["planId"],"response binding")
    ops=p["operations"]
    need(len(raw["results"])==len(ops),"partial result")
    r=next(x for x in m["resources"] if x["id"]==i["resourceId"])
    header={"specVersion":"0.1.0","domainId":i["domainId"],"resourceId":i["resourceId"],"type":r["type"],"manifestRevision":i["context"]["manifestRevision"],"schemaId":i["context"]["schemaId"],"schemaVersion":i["context"]["schemaVersion"],"semanticsId":i["context"]["semanticsId"],"semanticRevision":i["context"]["semanticRevision"],"visibility":"public"}
    records=[]
    for op,res in zip(ops,raw["results"]):
        need(res["operationId"]==op["id"] and res["type"]==op["type"],"operation response mismatch")
        q=op["request"];response=res["response"];need(all(response[k]==v for k,v in header.items()),"response header mismatch")
        if op["type"]=="resource.query":
            page=response["page"];pagination=q["pagination"]
            need(page["limit"]==pagination["limit"] and page["offset"]==pagination["offset"],"page echo")
            need(len(response["items"])<=page["limit"] and (not page["hasMore"] or len(response["items"])==page["limit"]),"page size")
            records=[{**header,**row} for row in response["items"]]
            need(len({r["id"] for r in records})==len(records),"duplicate records")
            need(equal(records,ordered(records,sort)),"page ordering")
            cont=f.get("continuation")
            if cont:
                need(response["collectionRevision"]==cont["collectionRevision"],"collection revision")
                need(bool(records) and not set(r["id"] for r in records)&set(cont["seenIds"]),"empty/duplicate continuation")
                need(equal(ordered([cont["lastRecord"]]+records,sort),[cont["lastRecord"]]+records),"cross-page order")
            for row in records:
                for fil in q["filters"]:need(matches(row["data"][fil["field"]],fil["operator"],fil["value"]),"query predicate violated")
            count=(cont["deliveredCount"] if cont else 0)+len(records)
            cap=i["requirements"].get("maxItems")
            need(cap is None or count<=cap,"hard cap")
            reason=None
            if not page["hasMore"]:reason="end-of-collection"
            elif cap is not None and count+page["limit"]>cap:reason="intent-cap"
            elif page["offset"]+len(records)>10000:reason="offset-cap"
            scope={"kind":"page",**page,"collectionRevision":response["collectionRevision"],"continuationAllowed":reason is None}
            if reason:scope["stopReason"]=reason
        else:
            need(response["id"]==q["id"],"wrong get ID")
            records.append(response)
    for row in records:
        Draft202012Validator(data_schema).validate(row["data"])
        sem=m["semantics"][r["semanticsId"]]["definition"]["fields"]
        for key,meta in sem.items():
            if meta.get("role")=="primary-label":need(type(row["data"][key]) is str and bool(row["data"][key].strip()),"empty primary label")
        for c in i["constraints"]:need(matches(row["data"][c["field"]],c["operator"],c["value"]),"Intent predicate violated")
    if i["goal"] in ("detail","compare"):
        need(len({r["id"] for r in records})==len(records),"duplicate selection")
        records=ordered(records,sort)
        scope={"kind":"selection","recordIds":i["recordIds"]}
    need(equal(vr["records"],records) and equal(vr["scope"],scope) and equal(vr["unappliedPreferences"],i["unappliedPreferences"]),"validated result altered")
    for k in ("specVersion","executionId","planId","intentRevision","intentDigest","context","budgetId"):need(vr[k]==p[k],"result snapshot binding")

def run(f):
    try:data,sort=validate_plan(f)
    except (ValidationError,ValueError,KeyError,TypeError,StopIteration) as e:return "reject","plan",str(e)
    try:validate_results(f,data,sort)
    except (ValidationError,ValueError,KeyError,TypeError,StopIteration) as e:return "reject","result",str(e)
    return "accept","result",""

for c in json.loads((root/"cases.json").read_text())["cases"]:
    f=json.loads((root/(c["base"]+".json")).read_text())
    for change in c["changes"]:
        target=f
        for k in change["path"][:-1]:target=target[k]
        k=change["path"][-1]
        if change["op"]=="remove":del target[k]
        else:target[k]=change["value"]
    actual,stage,why=run(f)
    assert (actual,stage)==(c["expected"],c["stage"]),(c["name"],actual,stage,why)
    print(c["name"],actual,stage)
print("Offline plan/result cases passed; runtime I/O/auth/state/budget and M3 reuse implementation pending.")

# Offline M3 boundary examples only; fresh-context/policy signals are trusted synthetic inputs.
def cache_check(x):
    cur=x["current"];entry=x["entry"]
    need(x["stage"]=="M3" and cur["visibility"]=="public" and cur["reuseAllowed"] and cur["contextFresh"],"reuse disabled")
    need(cur["classification"]=="public-reusable" and not cur["continuation"],"ineligible scope")
    need(entry["dependencies"]==cur["dependencies"],"dependency mismatch")
    age=cur["nowSeconds"]-entry["createdSeconds"]
    need(0<=age<min(cur["maxAgeSeconds"],cur["engineMaxAgeSeconds"]),"expired")
    key=cur["intentKey"]
    need(key["goal"] in ("browse","search") and not key["recordIds"],"unsupported reuse scope")
    if entry["kind"]=="exact":
        need(equal(entry["intentKey"],key),"exact key mismatch")
        return
    descriptors=[{k:v for k,v in c.items() if k!="value"} for c in key["constraints"]]
    need(len({(c["field"],c["operator"]) for c in descriptors})==len(descriptors),"ambiguous slots")
    need(equal(entry["shape"],{**key,"constraints":descriptors}),"template shape mismatch")
    need(equal(entry["slots"],descriptors) and all(c["operator"]!="in" for c in descriptors),"slot mismatch")
    fixture=json.loads((root/"commerce.json").read_text())
    for c in key["constraints"]:
        validate(ins,"predicate",c)
        field_allowed(c,fixture["intent"],fixture["manifest"]["intents"][1]["definition"],
                      fixture["manifest"]["schemas"]["product"]["definition"],
                      fixture["manifest"]["semantics"]["product"]["definition"])
    # Subsequent compile/bind + full independent Plan validation unchanged; cache never grants execution.

cc=json.loads((root/"cache-cases.json").read_text())
for c in cc["cases"]:
    f=json.loads(json.dumps(cc["bases"][c["base"]]))
    for change in c["changes"]:
        target=f
        for k in change["path"][:-1]:target=target[k]
        target[change["path"][-1]]=change["value"]
    try:cache_check(f);actual="accept"
    except (ValidationError,ValueError,KeyError,TypeError):actual="reject"
    assert actual==c["expected"],(c["name"],actual)
    print(c["name"],actual,"cache-boundary")
print("Offline M3 cache-boundary cases passed; no actual cache hit/reuse or security tests.")

