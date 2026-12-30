"""Independent review closure probes, offline only. Run without -O."""
import contextlib, copy, io, json, runpy, re, hashlib
from pathlib import Path
from jsonschema import Draft202012Validator, ValidationError
from typed_json import equal, matches, normalize
root=Path(__file__).resolve().parents[2]
def load(p):return json.loads((root/p).read_text())
def walk(x):
    if isinstance(x,dict):
        if 'pattern' in x:yield x['pattern']
        for v in x.values():yield from walk(v)
    elif isinstance(x,list):
        for v in x:yield from walk(v)
samples=['shop.example.com','https://shop.example.com','/nexgen/products','/nexgen/products/{id}','record-001','shop','0.1.0','a'*64,'event_0123456789abcdefghi','/slots/s001','s001','text-001','text_001']
for p in sorted(root.glob('*/schemas/*.json')):
    for pattern in set(walk(json.loads(p.read_text()))):
        if not pattern.startswith('^'):continue
        validator=Draft202012Validator({'type':'string','pattern':pattern})
        valid=[v for v in samples if validator.is_valid(v)]
        assert valid,pattern
        for v in valid:
            for bad in ('\n','\r','\x00','é','\u2028','\u2029'):
                assert not validator.is_valid(v+bad),(p,pattern,v,bad)
    print(p.name,'strict end accept')
with contextlib.redirect_stdout(io.StringIO()):
    G=runpy.run_path(str(root/'integration/fixtures/verify.py'))
P=G['P'];E=G['E'];I=G['I'];R=G['R'];profile=G['profile']
def rejected(fn):
    try:fn()
    except (AssertionError,ValueError,ValidationError,KeyError,StopIteration,TypeError):return True
    return False
def digest(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
for n,b in [(1,True),(0,False)]:
    assert not equal(n,b) and not matches(n,'eq',b) and not matches(n,'in',[b]) and equal(n,float(n))
    f,_=P['source']('commerce')
    raw=f['executionResponses']['results'][0]['response']['items'][0]['data'];out=f['validatedResult']['records'][0]['data']
    raw['stock']=n;out['stock']=n
    ds,sort=P['prior']['validate_plan'](f);P['prior']['validate_results'](f,ds,sort)
    pres=P['generate'](f,sort);P['check'](f,sort,pres,profile)
    bad=copy.deepcopy(f);bad['validatedResult']['records'][0]['data']['stock']=b
    assert P['prior']['run'](bad)[:2]==('reject','result')
    pres['dataModel']['records'][0]['data']['stock']=b
    assert rejected(lambda:P['check'](f,sort,pres,profile))
    # Valid genuine booleans and optional field omission, never reinterpreted as integer.
    props=f['manifest']['schemas']['product']['definition']['properties'];props['available']={'type':'boolean'}
    f['manifest']['semantics']['product']['definition']['fields']['available']={'kind':'boolean','label':'販売可'}
    raw['available']=b;out['available']=b
    assert P['prior']['run'](f)[0]=='accept'
    pres=P['generate'](f,sort);P['check'](f,sort,pres,profile)
    bad=copy.deepcopy(f);bad['validatedResult']['records'][0]['data']['available']=n
    assert P['prior']['run'](bad)[:2]==('reject','result')
    pres['dataModel']['records'][0]['data'].pop('available')
    assert rejected(lambda:P['check'](f,sort,pres,profile))
    pres=P['generate'](f,sort);pres['dataModel']['records'][0]['data']['available']=n
    assert rejected(lambda:P['check'](f,sort,pres,profile))
    assert not equal({}, {'x':b}) and not equal('',n) and not equal(None,b)
    print('typed integer/boolean and missing/empty',n,b,'accept')
f,_=P['source']('commerce');f['executionResponses']['results'][0]['response']['items'][0]['data']['name']='';f['validatedResult']['records'][0]['data']['name']=''
assert P['prior']['run'](f)[:2]==('reject','result')
ds,sort=P['prior']['validate_plan'](f);pres=P['generate'](f,sort);assert rejected(lambda:P['check'](f,sort,pres,profile));print('empty primary label rejected at Result and Presentation')
# Schema AND independent pre-URL safe ID gate.
f,_=P['source']('detail');op=f['validatedPlan']['operations'][0];d=G['registry'](f)
for bad in ('\n','\r','\x00','é','/'):
    x=copy.deepcopy(op);x['request']['id']+=bad
    assert rejected(lambda:P['prior']['validate'](P['prior']['rs'],'get',x['request']))
    assert rejected(lambda:G['rest'](d,x))
print('record ID pre-URL reject')
# Static golden with content-bound synthetic digests and pinned input/output.
g=load('integration/fixtures/golden-commerce.json');f=g['fixture'];event=g['event']
assert digest(f['manifest'])==f['context']['snapshotDigest'] and digest(f['intent'])==f['intentDigest']
assert equal(G['verify'](copy.deepcopy(f),copy.deepcopy(event)),g['expectedResponse'])
ds,sort=P['prior']['validate_plan'](f);assert equal(P['generate'](f,sort),g['expectedPresentation'])
print('fixed golden exact response/presentation binding accept')
for name,mut in [('constraint dropped',lambda x:x['candidate']['operations'][0]['request']['filters'].clear()),('manifest revision',lambda x:x['manifest'].update(revision='changed')),('resource ID',lambda x:x['candidate']['operations'][0]['request'].update(resourceId='other')),('result value',lambda x:x['validatedResult']['records'][0]['data'].update(stock=0)),('intent digest',lambda x:x['validatedResult'].update(intentDigest='c'*64))]:
    bad=copy.deepcopy(f);mut(bad)
    assert rejected(lambda:G['verify'](bad,copy.deepcopy(event))),name
    print('integrated',name,'reject')
previous=G['verify'](copy.deepcopy(f),copy.deepcopy(event))
nf,_=P['source']('real-estate');G['revision'](nf,'intent-002');ev=G['bind'](G['search_event'](nf),previous)
stale=copy.deepcopy(ev);stale['binding']['baseRevision']='stale'
assert rejected(lambda:G['verify'](copy.deepcopy(nf),stale,previous));print('integrated stale event reject')
# New target validation, no previous Context equality for explicit request.
def target_transition(f,e,reg=None):
    s=E['state']();s.update(context=False,rev=previous['state']['revision'],presentation=previous['presentationId'],ref=previous['state']['stateRef'])
    fence=E['reserve'](s,e,1000)
    try:G['registry'](f,reg);response=G['verify'](copy.deepcopy(f),copy.deepcopy(e),previous,reg)
    except (ValueError,AssertionError,ValidationError):
        E['finalize'](s,e,fence,1001,False);assert s['phase']=='needs-resync' and s['presentation'] is None
        return None
    E['finalize'](s,e,fence,1001,target_context=True);assert s['phase']=='ready' and s['context']
    return response
assert target_transition(nf,ev)['intent']['domainId']=='realestate.example.com';print('new domain stale previous context accept')
registry=load('integration/fixtures/registry.json')
for kind in ('unregistered','disabled'):
    r=copy.deepcopy(registry)
    if kind=='unregistered':r['domains'].pop()
    else:r['domains'][1]['enabled']=False
    assert target_transition(nf,ev,r) is None;print('new domain',kind,'reject')
s=E['state']();s['context']=False;x=copy.deepcopy(E['f']['bases']['update'])
assert rejected(lambda:E['reserve'](s,x,1000));print('update stale context reject')
s=E['state']();s.update(context=False,rev=previous['state']['revision'],presentation=previous['presentationId'],ref=previous['state']['stateRef'])
fence=E['reserve'](s,ev,1000);assert rejected(lambda:E['finalize'](s,ev,fence,1001));print('new domain cannot finalize without new context reject')
# Expected terminal mapping independently specified; no upstream detail/status forwarding.
mapping=load('event/error-mapping.json')
expected={
 'RESOURCE_NOT_FOUND':('RESOURCE_NOT_FOUND',404,'correct-input'),
 'MANIFEST_TIMEOUT':('MANIFEST_TIMEOUT',504,'retry-explicit'),
 'MANIFEST_INVALID':('MANIFEST_INVALID',502,'none'),
 'MANIFEST_LIMIT_EXCEEDED':('MANIFEST_INVALID',502,'none'),
 'REGISTRY_INVALID':('INTERNAL_ERROR',500,'none'),
 'DOMAIN_NOT_ALLOWED':('OPERATION_NOT_ALLOWED',403,'none'),
 'DESTINATION_NOT_ALLOWED':('OPERATION_NOT_ALLOWED',403,'none'),
 'UNKNOWN_INTERNAL':('INTERNAL_ERROR',500,'none')
}
for internal,(code,status,recovery) in expected.items():
    actual=mapping['internalToPublic'].get(internal,mapping['unknown'])
    p=mapping['public'][actual];assert (actual,p['status'],p['recovery'])==(code,status,recovery)
    E['validate']('problem',dict(code=actual,requestId='request-001',**p));print('terminal mapping',internal,'accept')
# Stale selected record cannot produce partial success: mock 404 terminal error, not 200 zero-result.
g,_=P['source']('detail');g['executionResponses']['results'].clear()
assert P['prior']['run'](g)[:2]==('reject','result')
print('selected record gone partial result reject')
print('Independent review offline closure probes passed; actual HTTP, auth, browser and runtime gates pending.')
