"""Focused bool/int regressions at confirmation, patch and cache-key gates."""
import contextlib,io,json,copy,runpy
from pathlib import Path
from jsonschema import ValidationError
root=Path(__file__).resolve().parents[2]
with contextlib.redirect_stdout(io.StringIO()):
    E=runpy.run_path(str(root/'event/fixtures/verify.py'))
    I=runpy.run_path(str(root/'intent/fixtures/verify.py'))
    P=runpy.run_path(str(root/'plan/fixtures/verify.py'))
def reject(fn):
    try:fn()
    except (ValueError, ValidationError, KeyError,TypeError):return True
    return False
for n,b in ((1,True),(0,False)):
    x=copy.deepcopy(E['f']['bases']['confirm']);s=E['state']('pending')
    s['proposal']['constraints'][0]['value']=n
    x['payload']['proposal']['constraints'][0]['value']=b
    assert reject(lambda:E['reserve'](s,x,1000))
    print('confirm typed substitution reject',n)
    f=json.loads((root/'intent/fixtures/commerce.json').read_text());old=f['resolved']
    old['constraints'][0]['value']=n;new=copy.deepcopy(old);new['revision']='intent-002'
    before=copy.deepcopy(old['constraints'][0]);before['value']=b
    patch={'baseRevision':old['revision'],'change':{'op':'remove','before':before}};new['constraints']=[]
    assert reject(lambda:I['update_case'](old,patch,new))
    print('patch typed substitution reject',n)
    c=json.loads((root/'plan/fixtures/cache-cases.json').read_text())['bases']['exact']
    c['current']['intentKey']['constraints'][0]['value']=n;c['entry']['intentKey']['constraints'][0]['value']=n
    P['cache_check'](c)
    c['entry']['intentKey']['constraints'][0]['value']=b
    assert reject(lambda:P['cache_check'](c))
    print('cache typed substitution reject',n)
print('Typed boundary gates passed.')
