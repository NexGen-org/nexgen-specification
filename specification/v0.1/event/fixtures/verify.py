"""Offline schema and transition oracle only. No actual HTTP, concurrency, storage or authorization."""
import json, copy
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent.parent/"integration"/"fixtures"))
from typed_json import equal, contains, count, index, matches
from jsonschema import Draft202012Validator, ValidationError
from referencing import Registry, Resource
root=Path(__file__).resolve().parent
spec=root.parent.parent
names=("resource","intent","plan","presentation","event")
schemas=[json.loads((spec/n/"schemas"/(n+".schema.json")).read_text()) for n in names]
reg=Registry().with_resources([("urn:nexgen:"+n+":0.1.0",Resource.from_contents(s)) for n,s in zip(names,schemas)])
for s in schemas:Draft202012Validator.check_schema(s)
def validate(name,x):Draft202012Validator({"$ref":"urn:nexgen:event:0.1.0#/$defs/"+name},registry=reg).validate(x)
def need(ok,why):
    if not ok:raise ValueError(why)
def change(x,edits):
    for c in edits:
        t=x
        for k in c["path"][:-1]:t=t[k]
        if c["op"]=="remove":del t[c["path"][-1]]
        else:t[c["path"][-1]]=c["value"]
def outcome(fn):
    try:fn();return "accept"
    except (ValueError,ValidationError,KeyError,TypeError):return "reject"
f=json.loads((root/"cases.json").read_text())
for c in f["cases"]:
    x=copy.deepcopy(f["bases"][c["base"]]);change(x,c["changes"])
    actual=outcome(lambda:validate("event",x))
    assert actual==c["expected"],(c["name"],actual)
    print("event",c["name"],actual)
# Shape-only illustrative response, not full upstream A2UI or semantic display proof.
for k in ("response","clarification"):validate("response",f[k]);print(k,"accept")
for path,value in [
    (["surface","version"],"0.9.1"),
    (["surface","createSurface","components",1,"text"],{"@call":"openUrl"}),
    (["surface","createSurface","components",1,"text"],{"@path":"/other"}),
    (["surface","createSurface","components",1,"component"],"Button"),
    (["surface","createSurface","sendDataModel"],True),
    (["controls","recordIds"],["record-001","record-001"]),
    (["intent","context"],{}),
    (["state","expiresAt"],-1)]:
    x=copy.deepcopy(f["response"]);change(x,[{"path":path,"value":value,"op":"set"}])
    assert outcome(lambda:validate("response",x))=="reject",path
    print("response mutation",path,"reject")
# M1-A2UI-001: all component definitions and references share the strict ASCII XID subset.
for good in ("root", "_", "_field", "Text_001", "a"*128):
    validate("componentId",good)
for bad in ("", "text-001", "field.001", "1text", "é", "text\n", "text\r", "text\x00", "text\u2028", "text\u2029", "a"*129):
    assert outcome(lambda:validate("componentId",bad))=="reject",repr(bad)
    for component in (
        {"id":bad,"component":"Text","text":{"@path":"/slots/s001"}},
        {"id":bad,"component":"Column","children":["text_001"]},
        {"id":bad,"component":"Row","children":["text_001"]},
        {"id":bad,"component":"Card","child":"text_001"},
        {"id":"root","component":"Column","children":[bad]},
        {"id":"root","component":"Row","children":[bad]},
        {"id":"root","component":"Card","child":bad},
    ):
        x=copy.deepcopy(f["response"]["surface"])
        x["createSurface"]["components"]=[component]
        assert outcome(lambda:validate("surface",x))=="reject",(repr(bad),component["component"])
for good in (
    {"id":"text_001","component":"Text","text":{"@path":"/slots/s001"}},
    {"id":"root","component":"Column","children":["text_001"]},
    {"id":"root","component":"Row","children":["text_001"]},
    {"id":"root","component":"Card","child":"text_001"},
):
    x=copy.deepcopy(f["response"]["surface"])
    x["createSurface"]["components"]=[good]
    validate("surface",x) # shape only; graph validation is independent
print("M1-A2UI-001 component IDs and child references: positive/negative grammar probes pass")
for err in f["errorCases"]:validate("problem",err);print("problem",err["code"],"accept")
for field,value in [("status",200),("recovery","auto-retry"),("type","https://evil.example"),("detail","raw secret"),("code","UNKNOWN")]:
    x={**f["errorCases"][0],field:value}
    assert outcome(lambda:validate("problem",x))=="reject",field
    print("problem mutation",field,"reject")
# Synthetic authoritative in-memory state. Actual atomicity is an M1/M3 runtime test.
def state(phase="ready"):
    return dict(phase=phase,ref=f["bases"]["next"]["binding"]["stateRef"],rev="s2" if phase=="pending" else "s1",presentation="presentation-001",clarification="clarification-001",intentRev=f["bases"]["update"]["payload"]["baseRevision"],proposal=f["bases"]["confirm"]["payload"]["proposal"],owner=True,idle=1900,absolute=4600,pendingExpiry=1300,context=True,busy=False,used=set(),events=0,size=1024,seen=2,visible={"record-001","record-002"},continuation=True,prior=True,fence=0)
def reserve(s,x,now):
    validate("event",x);b=x["binding"];typ=x["type"]
    need(s["owner"] and b["stateRef"]==s["ref"],"scope")
    need(now<min(s["idle"],s["absolute"]),"expired")
    need(not s["busy"] and x["eventId"] not in s["used"],"busy/replay")
    need(s["events"]<512 and s["size"]<=4194304 and s["seen"]<=10050,"capacity")
    if typ=="state.resync":
        need(s["phase"] in ("ready","needs-resync") and s["prior"],"no accepted intent")
    elif b["kind"]=="active":
        need(s["phase"]=="ready" and b["baseRevision"]==s["rev"] and b["presentationId"]==s["presentation"],"stale")
    elif b["kind"]=="pending":
        need(s["phase"]=="pending" and b["baseRevision"]==s["rev"] and b["clarificationId"]==s["clarification"],"pending mismatch")
    else:raise ValueError("not bound")
    if typ=="intent.confirm":
        need(now<s["pendingExpiry"] and x["payload"]["clarificationId"]==s["clarification"] and equal(x["payload"]["proposal"],s["proposal"]),"candidate invalid")
    if typ=="intent.update":need(x["payload"]["baseRevision"]==s["intentRev"],"stale intent")
    if typ=="resource.navigate":need(set(x["payload"]["recordIds"])<=s["visible"],"ineligible selection")
    if typ=="page.next":need(s["continuation"],"no continuation")
    # Simulates authoritative current context signal; in runtime check independently after reserve before Resource/AI.
    need(typ in ("intent.submit","intent.resolve") or s["context"],"context changed")
    s["used"].add(x["eventId"]);s["events"]+=1;s["fence"]+=1;s["busy"]=True;s["phase"]="processing";s["presentation"]=None;s["clarification"]=None
    s["rev"]="reserved-"+str(s["fence"]);s["leaseUntil"]=now+15;return s["fence"]
def finalize(s,x,fence,now,success=True,clarify=False,target_context=None,accepted_intent_revision=None):
    need(s["busy"] and fence==s["fence"] and now<min(s["idle"],s["absolute"],s["leaseUntil"]),"stale fence/expiry")
    independent=x["type"] in ("intent.submit","intent.resolve")
    if success:need(target_context is True if independent else s["context"],"target context not validated" if independent else "context changed")
    revision=accepted_intent_revision or "new-intent-"+str(fence)
    if success and not clarify and x["type"]!="page.next":need(revision!=s["intentRev"],"unchanged intent revision")
    if success and independent:s["context"]=True
    s["busy"]=False;s["rev"]="final-"+str(fence)
    if not success:s["phase"]="needs-resync";return
    s["idle"]=min(now+900,s["absolute"])
    if clarify:s["phase"]="pending";s["clarification"]="new-clarification";return
    s["phase"]="ready";s["presentation"]="new-presentation-"+str(fence)
    if x["type"]!="page.next":s["intentRev"]=revision
    if x["type"]=="state.resync":s["seen"]=0
for name,base,phase,expected,mods in f["stateCases"]:
    s=state(phase);x=copy.deepcopy(f["bases"][base]);now=mods.get("now",1000)
    for k,v in mods.items():
        if k in ("baseRevision","presentationId","clarificationId"):x["binding"][k]=v
        elif k=="intentRevision":x["payload"]["baseRevision"]=v
        elif k=="recordIds":x["payload"]["recordIds"]=v
        elif k=="changeProposal":x["payload"]["proposal"]["constraints"]=[]
        elif k=="used":s["used"].add(x["eventId"])
        elif k!="now":s[k]=v
    actual=outcome(lambda:reserve(s,x,now))
    assert actual==expected,(name,actual,expected)
    print("state",name,actual)
# Sequential model of duplicate/competing reservation, late commit, failure, revision distinction.
s=state();x=copy.deepcopy(f["bases"]["next"]);old=s["intentRev"];fence=reserve(s,x,1000)
y=copy.deepcopy(x);y["eventId"]="event_1123456789abcdefghi"
assert outcome(lambda:reserve(s,y,1000))=="reject";print("transition competing reservation reject")
finalize(s,x,fence,1001);assert s["intentRev"]==old and s["rev"]!="s1" and s["presentation"]!="presentation-001";print("transition page revision accept")
assert outcome(lambda:reserve(s,x,1002))=="reject";print("transition duplicate completed reject")
assert outcome(lambda:finalize(s,x,fence,1002))=="reject";print("transition delayed finalize reject")
s=state("pending");x=copy.deepcopy(f["bases"]["confirm"]);fence=reserve(s,x,1000);finalize(s,x,fence,1001,False)
assert s["phase"]=="needs-resync" and s["clarification"] is None and outcome(lambda:reserve(s,x,1002))=="reject";print("transition confirmation failure consumes accept")
s=state();x=copy.deepcopy(f["bases"]["next"]);fence=reserve(s,x,1000);assert outcome(lambda:finalize(s,x,fence,1900))=="reject";print("transition expiration before finalize reject")
s=state();x=copy.deepcopy(f["bases"]["next"]);fence=reserve(s,x,1000);assert outcome(lambda:finalize(s,x,fence,1015))=="reject";print("transition lease expiry reject")
s=state();x=copy.deepcopy(f["bases"]["resync"]);fence=reserve(s,x,1000);finalize(s,x,fence,1001);assert s["seen"]==0 and s["intentRev"]!="intent-001";print("transition explicit resync accept")
print("Offline event/schema/state oracle passed; live atomic store, owner/CSRF, transport, security, budget and renderer tests pending.")
