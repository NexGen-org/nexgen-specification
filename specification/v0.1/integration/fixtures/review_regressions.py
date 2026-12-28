"""Additional review probes; test existing contract invariants, not actual network."""
import contextlib, copy, io, json, runpy, re
from pathlib import Path
from jsonschema import Draft202012Validator
root=Path(__file__).resolve().parents[2]
def load(p):return json.loads((root/p).read_text())
def walk(x):
    if isinstance(x,dict):
        if 'pattern' in x:yield x['pattern']
        for v in x.values():yield from walk(v)
    elif isinstance(x,list):
        for v in x:yield from walk(v)
samples=['shop.example.com','https://shop.example.com','/nexgen/products','/nexgen/products/{id}','record-001','shop','0.1.0','a'*64,'event_0123456789abcdefghi','/slots/s001','s001','text-001']
for p in root.glob('*/schemas/*.json'):
    for pattern in set(walk(json.loads(p.read_text()))):
        if not pattern.startswith('^'):continue
        assert not pattern.endswith('$'),pattern
        for v in samples:
            if re.search(pattern,v):
                for tail in ('\n','\r','\x00','é'):
                    assert not re.search(pattern,v+tail),(p,pattern,v,tail)
    print(p.name,'strict end accept')
with contextlib.redirect_stdout(io.StringIO()):
    P=runpy.run_path(str(root/'plan/fixtures/verify.py'))
    E=runpy.run_path(str(root/'event/fixtures/verify.py'))
f=load('plan/fixtures/commerce.json');f['executionResponses']['results'][0]['response']['items'][0]['data']['name']='';f['validatedResult']['records'][0]['data']['name']=''
assert P['run'](f)[:2]==('reject','result');print('empty primary label reject')
s=E['state']();s['context']=False;x=copy.deepcopy(E['f']['bases']['submit']);x['binding']=copy.deepcopy(E['f']['bases']['update']['binding'])
x['payload']['proposal']=load('intent/fixtures/real-estate.json')['proposal']
assert E['outcome'](lambda:E['reserve'](s,x,1000))=='accept';print('explicit new domain stale old context reservation accept')
s=E['state']();s['context']=False;x=copy.deepcopy(E['f']['bases']['update'])
assert E['outcome'](lambda:E['reserve'](s,x,1000))=='reject';print('update stale context reject')
print('Independent review overlap regression probes passed; new target authorization remains a runtime gate.')
