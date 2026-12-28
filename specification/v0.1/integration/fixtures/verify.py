"""Offline end-to-end contract composition, not an HTTP server or A2UI renderer."""
import contextlib, io, runpy, copy, json, re, hashlib
from pathlib import Path
from urllib.parse import urlencode, quote, parse_qs, urlsplit
from jsonschema import Draft202012Validator
from typed_json import equal
root=Path(__file__).resolve().parents[2]
def read(p):return json.loads((root/p).read_text())
with contextlib.redirect_stdout(io.StringIO()):
    I=runpy.run_path(str(root/'intent/fixtures/verify.py'))
    R=runpy.run_path(str(root/'resource/fixtures/verify.py'))
    P=runpy.run_path(str(root/'presentation/fixtures/verify.py'))
    E=runpy.run_path(str(root/'event/fixtures/verify.py'))
cases=read('event/fixtures/cases.json')
profile=cases['response']['clientProfile']
def proposal(i):return {k:i[k] for k in ('domainId','resourceId','intentId','goal','recordIds','constraints','requirements','preferences')}
def project(f):
    m,i,e=f['manifest'],f['intent'],f['effective']
    r=next(x for x in m['resources'] if x['id']==i['resourceId'])
    schema=m['schemas'][r['schemaId']]['definition']['properties']
    sem=m['semantics'][r['semanticsId']]['definition']
    intents=[]
    for x in m['intents']:
        if x['resourceId']!=r['id'] or x['operation'] not in e['operations'] or x['operation'] not in r['capabilities'] or x['operation'] not in m['capabilities']:continue
        d=x['definition']
        filters={k:[o for o in ops if o in e['filterable'].get(k,[]) and o in sem['query']['filterable'].get(k,[])] for k,ops in d['allowedFilters'].items()}
        intents.append(dict(intentId=x['id'],goal=d['goal'],label=d['label'],filterable={k:v for k,v in filters.items() if v},sortable=[k for k in d['allowedSort'] if k in e['sortable'] and k in sem['query']['sortable']]))
    return dict(domainId=i['domainId'],resourceId=r['id'],fields={k:dict(dataSchema=v,semantic=sem['fields'][k]) for k,v in schema.items()},intents=intents)
def validate_interaction(f,x):
    E['validate']('interaction',x)
    if not equal(project(f),x):raise ValueError('interaction projection mismatch')
def registry(f,configured=None):
    i=f['intent'];r=configured if configured is not None else read('integration/fixtures/registry.json')
    Draft202012Validator(read('domain/schemas/registry.schema.json')).validate(r)
    assert r['revision']==i['context']['registryRevision']
    assert len({d['domainId'] for d in r['domains']})==len(r['domains'])
    d=next((d for d in r['domains'] if d['domainId']==i['domainId'] and d['enabled']),None)
    if d is None:raise ValueError('DOMAIN_NOT_ALLOWED')
    assert f['manifest']['domainId']==d['domainId']
    assert d['origin']=='https://'+d['domainId'] and d['origin'] in d['allowedOrigins']
    assert len({(x['resourceId'],x['operation']) for x in d['allowedOperations']})==len(d['allowedOperations'])
    assert set(f['effective']['operations'])<={x['operation'] for x in d['allowedOperations'] if x['resourceId']==i['resourceId']}
    for x in d['allowedOperations']:
        assert all(seg not in ('.','..') for seg in x['path'].split('/'))
        assert x['path'].endswith('/{id}')==(x['operation']=='resource.get')
    return d
def rest(d,op):
    q=op['request']
    assert q['domainId']==d['domainId']
    grant=next(x for x in d['allowedOperations'] if x['resourceId']==q['resourceId'] and x['operation']==op['type'])
    assert grant['method']=='GET' and d['origin'] in d['allowedOrigins']
    path=grant['path']
    if op['type']=='resource.get':
        assert re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,127}',q['id'])
        path=path.replace('{id}',quote(q['id'],safe=''))
        return d['origin']+path
    # Canonical parameter values preserve JSON type and ordered arrays.
    payload={k:q[k] for k in ('filters','sort','pagination')}
    args={'q':json.dumps(payload,ensure_ascii=False,separators=(',',':'),sort_keys=True)}
    url=d['origin']+path+'?'+urlencode(args,quote_via=quote)
    assert len(url.encode())<=8192
    params=parse_qs(urlsplit(url).query)
    assert set(params)=={'q'} and len(params['q'])==1 and equal(json.loads(params['q'][0]),payload)
    return url
def surface(p):
    model=p['dataModel'];slots=[]
    for k in ('constraints','requirements','preferences','unappliedPreferences','effectiveSort','scope'):
        slots.append(k+': '+json.dumps(model[k],ensure_ascii=False,sort_keys=True))
    if not model['records']:slots.append('該当なし')
    for row in model['records']:
        slots.append(row['id'])
        for k in p['ir']['fields']:
            if k in row['data']:
                slots.append(model['fields'][k]['label']+': '+str(P['render_value'](row['data'][k],model['fields'][k])))
            else:slots.append(model['fields'][k]['label']+': —')
    keys=['s'+str(i+1).zfill(3) for i in range(len(slots))]
    ids=['text-'+str(i+1).zfill(3) for i in range(len(slots))]
    return {'version':'1.0','createSurface':{'surfaceId':'surface-002','catalogId':profile['catalogId'],'components':[{'id':'root','component':'Column','children':ids}]+[{'id':id,'component':'Text','text':{'@path':'/slots/'+k}} for id,k in zip(ids,keys)],'dataModel':{'slots':dict(zip(keys,slots))}}}
def verify(f, event=None,previous=None, configured=None):
    i=f['intent'];d=registry(f,configured);R['validate_definition'](f['manifest'])
    assert I['run'](dict(manifest=f['manifest'],effective=f['effective'],context=f['context'],proposal=proposal(i),resolved=i))[0]=='accept'
    assert P['prior']['run'](f)[0]=='accept',P['prior']['run'](f)
    ds,sort=P['prior']['validate_plan'](f)
    for op in f['validatedPlan']['operations']:rest(d,op)
    p=P['generate'](f,sort);P['check'](f,sort,p,profile)
    response=copy.deepcopy(cases['response']);response['intent']=proposal(i);response['intentRevision']=i['revision'];response['interaction']=project(f)
    rows=p['dataModel']['records'];scope=p['dataModel']['scope']
    response['controls']={'recordIds':[r['id'] for r in rows],'navigation':[{'goal':x['goal'],'intentId':x['intentId'],'label':x['label']} for x in response['interaction']['intents'] if i['goal'] in ('browse','search') and ((x['goal']=='detail' and rows) or (x['goal']=='compare' and len(rows)>=2))],'continuationAllowed':scope.get('continuationAllowed',False)}
    response['surface']=surface(p)
    if event:
        E['validate']('event',event);response['eventId']=event['eventId']
        if event['type']=='intent.submit':assert equal(event['payload']['proposal'],proposal(i))
        if event['type']=='intent.default':assert event['payload']['domainId']==i['domainId'] and i['source']=='default'
        if event['type']=='resource.navigate':assert event['payload']['recordIds']==i['recordIds'] and event['payload']['intentId']==i['intentId']
        if previous is not None:
            s=E['state']();s.update(visible=set(previous['controls']['recordIds']),continuation=previous['controls']['continuationAllowed'],intentRev=previous['intentRevision'],presentation=previous['presentationId'],rev=previous['state']['revision'],used={previous['eventId']},fence=int(previous['state']['revision'].split('-')[-1]) if previous['state']['revision'].startswith('final-') else 0)
            assert event['binding']['stateRef']==previous['state']['stateRef']
            fence=E['reserve'](s,event,1000);E['finalize'](s,event,fence,1001,target_context=True,accepted_intent_revision=i['revision'])
            assert s['phase']=='ready' and s['intentRev']==i['revision'] and s['rev']!=previous['state']['revision'] and s['presentation']!=previous['presentationId']
            response['state']['revision']=s['rev'];response['presentationId']=s['presentation']
            if event['type']=='page.next':assert i['revision']==previous['intentRevision']
            else:assert i['revision']!=previous['intentRevision']
    E['validate']('response',response)
    validate_interaction(f,response['interaction']);assert equal(response['intent'],proposal(i))
    assert response['controls']['recordIds']==[r['id'] for r in f['validatedResult']['records']]
    return response
def bind(e,previous):
    e['binding']={'kind':'active','stateRef':previous['state']['stateRef'],'baseRevision':previous['state']['revision'],'presentationId':previous['presentationId']}
    e['eventId']='event_'+hashlib.sha256((previous['eventId']+e['type']+json.dumps(e['payload'],sort_keys=True)).encode()).hexdigest()[:24]
    return e
def evt(name):return copy.deepcopy(cases['bases'][name])
def revision(f,rev):
    f['intent']['revision']=rev
    for k in ('validatedPlan','validatedResult'):f[k]['intentRevision']=rev
def search_event(f):
    e=evt('submit');e['payload']['proposal']=proposal(f['intent']);return e
def browse(f):
    f=copy.deepcopy(f);i=f['intent'];i.update(source='default',intentId='browse',goal='browse',constraints=[],preferences={'sort':[]})
    sort=next(x['definition']['defaultSort'] for x in f['manifest']['intents'] if x['id']=='browse')
    for k in ('candidate','validatedPlan'):f[k]['operations'][0]['request'].update(filters=[],sort=sort)
    return f
for name in ('commerce','real-estate'):
    f,sort=P['source'](name);b=browse(f);e=evt('default');e['payload']['domainId']=b['intent']['domainId']
    initial=verify(b,e);print(name,'default browse accept')
    revision(f,'intent-002');se=search_event(f);bind(se,initial);response=verify(f,se,initial);assert f['intent']['source']=='explicit';print(name,'explicit search after browse accept')
    up=copy.deepcopy(f);revision(up,'intent-003')
    patch={'baseRevision':f['intent']['revision'],'change':{'op':'replace','before':copy.deepcopy(f['intent']['constraints'][0]),'after':copy.deepcopy(f['intent']['constraints'][0])}}
    patch['change']['after']['value']=99000;up['intent']['constraints'][0]['value']=99000
    for k in ('candidate','validatedPlan'):up[k]['operations'][0]['request']['filters'][0]['value']=99000
    I['update_case'](f['intent'],patch,up['intent']);e=evt('update');e['payload']=patch
    bind(e,response);response=verify(up,e,response);print(name,'condition update accept')
for name in ('compare','detail','zero-results','verified-continuation'):
    f,_=P['source'](name)
    if name in ('compare','detail'):
        prior,_=P['source']('commerce');prior['intent']['requirements']=copy.deepcopy(f['intent']['requirements']);prior['intent']['preferences']=copy.deepcopy(f['intent']['preferences']);previous=verify(prior,search_event(prior));revision(f,'intent-002');assert equal(prior['intent']['constraints'],f['intent']['constraints']) and equal(prior['intent']['requirements'],f['intent']['requirements']) and equal(prior['intent']['preferences'],f['intent']['preferences'])
        e=evt('navigate');e['payload']={'target':f['intent']['goal'],'intentId':f['intent']['intentId'],'recordIds':f['intent']['recordIds']}
        bind(e,previous);verify(f,e,previous)
    elif name=='verified-continuation':
        prior=copy.deepcopy(f);cont=prior.pop('continuation')
        for k in ('candidate','validatedPlan'):prior[k]['operations'][0]['request']=copy.deepcopy(cont['previousRequest'])
        base=read('plan/fixtures/commerce.json')
        prior['executionResponses']=base['executionResponses'];raw=prior['executionResponses']['results'][0]['response'];raw['page']=cont['previousPage'];raw['collectionRevision']=cont['collectionRevision']
        prior['validatedResult']=base['validatedResult'];prior['validatedResult']['scope']={'kind':'page',**cont['previousPage'],'collectionRevision':cont['collectionRevision'],'continuationAllowed':True}
        previous=verify(prior,search_event(prior));e=evt('next');bind(e,previous);verify(f,e,previous)
    else:verify(f,search_event(f))
    print(name,'integrated accept')
mapping=read('event/error-mapping.json')
for internal,code in mapping['internalToPublic'].items():
    E['validate']('problem',dict(code=code,requestId='request-001',**mapping['public'][code]))
    assert code in mapping['public']
E['validate']('problem',dict(code=mapping['unknown'],requestId='request-001',**mapping['public'][mapping['unknown']]))
print('error mapping accept',len(mapping['internalToPublic']),'internal codes')
f,_=P['source']('commerce');v=project(f);f['effective']['filterable']={};f['effective']['sortable']=[];f['effective']['operations']=['resource.query'];restricted=project(f)
assert all(not x['filterable'] and not x['sortable'] and x['goal'] in ('browse','search') for x in restricted['intents'])
assert not equal(v,restricted)
print('interaction permission intersection accept')
for name,mut in [('label',lambda x:x['intents'][0].update(label='invented')),('filter',lambda x:x['intents'][0]['filterable'].update(price=['eq'])),('field',lambda x:x['fields'].pop('price')),('duplicate',lambda x:x['intents'].append({**x['intents'][0],'label':'different'}))]:
    x=copy.deepcopy(restricted);mut(x)
    assert E['outcome'](lambda:validate_interaction(f,x))=='reject',name
    print('interaction',name,'reject')
x=copy.deepcopy(cases['response']);del x['interaction']
assert E['outcome'](lambda:E['validate']('response',x))=='reject';print('missing interaction reject')
x=copy.deepcopy(cases['clarification']);x['interaction']=restricted
assert E['outcome'](lambda:E['validate']('response',x))=='reject';print('clarification interaction reject')

print('Offline integrated contract composition passed; live HTTP, A2UI SDK, DNS, policy/state stores pending.')
