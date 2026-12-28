"""Offline design-stage fixture oracle; not a production resolver/adapter or security test."""
import json
from pathlib import Path
from jsonschema import Draft202012Validator, ValidationError

root = Path(__file__).resolve().parent
schema = json.loads((root.parent / "schemas" / "resource.schema.json").read_text())
manifest_schema = json.loads((root.parent.parent / "domain" / "schemas" / "manifest.schema.json").read_text())
Draft202012Validator.check_schema(manifest_schema)
validators = {}
for name in schema["$defs"]:
    part = {"$schema": schema["$schema"], "$defs": schema["$defs"], "$ref": "#/$defs/" + name}
    Draft202012Validator.check_schema(part)
    validators[name] = Draft202012Validator(part)

def need(condition, message):
    if not condition:
        raise ValueError(message)

def check(name, document):
    validators[name].validate(document)

def validate_definition(m):
    Draft202012Validator(manifest_schema).validate(m)
    r = m["resources"][0]  # fixtures deliberately contain one resource
    d = m["schemas"][r["schemaId"]]["definition"]
    s = m["semantics"][r["semanticsId"]]["definition"]
    check("dataSchema", d)
    check("semantics", s)
    props = d["properties"]
    sem = s["fields"]
    req = set(d["required"])
    need(req <= set(props) and set(props) == set(sem), "field coverage")
    labels = [k for k,v in sem.items() if v.get("role")=="primary-label"]
    need(len(labels)==1 and labels[0] in req, "required primary label")
    types = {"text":"string","category":"string","boolean":"boolean","money":"integer","quantity":"integer"}
    allowed = {"text":{"eq","contains","in"},"category":{"eq","in"},"boolean":{"eq","in"},
               "money":{"eq","gt","gte","lt","lte","in"},"quantity":{"eq","gt","gte","lt","lte","in"}}
    for k,p in props.items():
        kind=sem[k]["kind"]
        need(p["type"]==types[kind], "meaning/type mismatch")
        if kind=="category": need("enum" in p, "category enum required")
        if p["type"]=="integer":
            need(p.get("minimum",-9007199254740991)<=p.get("maximum",9007199254740991),"reversed bounds")
        if "enum" in p:
            constraint={a:b for a,b in p.items() if a!="enum"}
            for v in p["enum"]: Draft202012Validator(constraint).validate(v)
    q=s["query"]
    for k,ops in q["filterable"].items():
        need(k in req and set(ops)<=allowed[sem[k]["kind"]],"unsupported filter declaration")
    for k in q["sortable"]:
        need(k in req and sem[k]["kind"]!="boolean","unsupported sort declaration")
    return r,d,s

def validate_query(f,r,d,s):
    q=f["query"]
    g=f["get"]
    check("query",q); check("get",g)
    for request,operation in [(q,"resource.query"),(g,"resource.get")]:
        need(request["domainId"]==f["manifest"]["domainId"] and request["resourceId"]==r["id"],"request identity")
        need(operation in r["capabilities"] and operation in f["manifest"]["capabilities"],"unsupported operation")
    props=d["properties"]
    for fil in q["filters"]:
        k=fil["field"]; operator=fil["operator"]
        need(operator in s["query"]["filterable"].get(k,[]),"filter not allowed")
        values=fil["value"] if operator=="in" else [fil["value"]]
        for v in values:
            if operator=="contains":
                need(isinstance(v,str) and len(v)>0 and len(v)<=props[k]["maxLength"],"invalid substring")
            else: Draft202012Validator(props[k]).validate(v)
    fields=[v["field"] for v in q["sort"]]
    need(len(set(fields))==len(fields) and all(k in s["query"]["sortable"] for k in fields),"invalid sort")
def matches(x,op,v):
    if op=="eq": return x==v
    if op=="in": return x in v
    if op=="contains": return v in x
    if op=="gt": return x>v
    if op=="gte": return x>=v
    if op=="lt": return x<v
    if op=="lte": return x<=v
    return False

def validate_result(f,r,d,s):
    m=f["manifest"]; q=f["query"]; qr=f["queryResult"]; g=f["get"]; rr=f["result"]
    check("queryResult",qr); check("result",rr)
    expected={"specVersion":"0.1.0","domainId":m["domainId"],"resourceId":r["id"],"type":r["type"],
              "manifestRevision":m["revision"],"schemaId":r["schemaId"],"schemaVersion":m["schemas"][r["schemaId"]]["version"],
              "semanticsId":r["semanticsId"],"semanticRevision":m["semantics"][r["semanticsId"]]["revision"],"visibility":"public"}
    for doc in (qr,rr): need(all(doc[k]==v for k,v in expected.items()),"context mismatch")
    need(rr["id"]==g["id"],"record mismatch")
    rows=qr["items"]
    page=qr["page"]; pagination=q["pagination"]
    need(page["limit"]==pagination["limit"] and page["offset"]==pagination["offset"],"page mismatch")
    need(len(rows)<=page["limit"] and (not page["hasMore"] or len(rows)==page["limit"]),"page size")
    if "collectionRevision" in pagination:
        need(qr["collectionRevision"]==pagination["collectionRevision"],"collection changed")
    ids=[v["id"] for v in rows]
    need(len(set(ids))==len(ids),"duplicate record")
    for row in [rr]+rows:
        Draft202012Validator(d).validate(row["data"])
        for key,value in row["data"].items():
            if isinstance(value,str): need(len(value.encode("utf-8"))<=8192,"string byte size")
            if isinstance(value,(int,float)) and not isinstance(value,bool):
                need(abs(value)<=9007199254740991,"unsafe integer")
        for key,value in s["fields"].items():
            if value.get("role")=="primary-label":
                need(isinstance(row["data"][key],str) and bool(row["data"][key].strip()),"empty primary label")
    for row in rows:
        for fil in q["filters"]:
            need(matches(row["data"][fil["field"]],fil["operator"],fil["value"]),"filter violation")
    stable=sorted(rows,key=lambda x:x["id"])
    for sort in reversed(q["sort"]):
        stable.sort(key=lambda x:x["data"][sort["field"]],reverse=sort["direction"]=="desc")
    need(stable==rows,"sort order")

def run(f):
    for step,call in [
        ("definition",lambda:validate_definition(f['manifest'])),
    ]:
        try: r,d,s=call()
        except (ValidationError,ValueError,KeyError,TypeError) as e: return ("reject",step,str(e))
    try: validate_query(f,r,d,s)
    except (ValidationError,ValueError,KeyError,TypeError) as e: return ("reject","query",str(e))
    try: validate_result(f,r,d,s)
    except (ValidationError,ValueError,KeyError,TypeError) as e: return ("reject","result",str(e))
    return ("accept","all","")

cases=json.loads((root/"cases.json").read_text())["cases"]
for case in cases:
    fixture=json.loads((root/(case["base"]+".json")).read_text())
    for change in case["changes"]:
        target=fixture
        for segment in change["path"][:-1]: target=target[segment]
        key=change["path"][-1]
        if change["op"]=="remove": del target[key]
        else: target[key]=change["value"]
    actual,stage,reason=run(fixture)
    assert (actual,stage)==(case["expected"],case["stage"]), (case["name"],actual,stage,reason)
    print(case["name"],actual,stage)
print("Offline fixture checks passed; runtime/network/Intent conformance pending.")

