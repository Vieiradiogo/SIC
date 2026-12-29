"""Usar apenas em ambiente de teste isolado."""
import argparse, json, time, secrets
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen, Request
from urllib.error import HTTPError

parser=argparse.ArgumentParser()
parser.add_argument('--base-url',default='http://127.0.0.1:8080')
base=parser.parse_args().base_url
def request(path,method='GET',body=None,token='',expected=200):
    headers={'Content-Type':'application/json'}
    if token: headers['Authorization']='Bearer '+token
    req=Request(base+'/api/'+path,method=method,headers=headers,data=json.dumps(body).encode() if body else None)
    try: r=urlopen(req,timeout=10)
    except HTTPError as e: r=e
    raw=r.read()
    if expected is None: return r.status, json.loads(raw)
    assert r.status==expected,(path,r.status,raw)
    return json.loads(raw) if raw and not path.endswith('docs/') else None

for name in ['users','events','registrations','notifications']:
    request(name+'/health')
    request(name+'/openapi.json')
    if name!='notifications': request(name+'/docs/')
request('users/me',expected=401)
# Um caminho codificado não pode contornar o gateway e chegar às rotas internas.
for method in ['PUT','DELETE']:
    try: status=urlopen(Request(base+'/internal/'+'0'*24+'/seats/..%2F..%2F..%2Fapi%2Fevents%2Fx',method=method),timeout=10).status
    except HTTPError as e: status=e.code; assert 'Rota desconhecida' in e.read().decode(),method
    assert status==404,(method,status)
tokens=[]
for i in range(2):
    auth={'email':secrets.token_hex(8)+'@example.test','password':secrets.token_hex(12)}
    user=request('users','POST',dict(auth,name='Teste'),expected=201)
    assert 'passwordHash' not in user
    request('users/login','POST',dict(auth,password='errada'),expected=401)
    tokens.append(request('users/login','POST',auth)['token'])
    assert request('users/me',token=tokens[-1])['_id']==user['_id']
event=request('events','POST',dict(title='Workshop',startsAt='2099-01-01',location='Campus',capacity=1),tokens[0],201)
eid=event['_id']
request('events/'+eid,'PATCH',{'capacity':2},tokens[1],404)
import os
from pathlib import Path
def signal(action,ack):
    if 'FAULT_DIR' not in os.environ:return
    folder=Path(os.environ['FAULT_DIR'])
    (folder/action).touch()
    for _ in range(120):
        if (folder/ack).exists():return
        time.sleep(.1)
    raise RuntimeError(action)
signal('stop','down')
with ThreadPoolExecutor(2) as pool:
    results=list(pool.map(lambda t: request('registrations','POST',{'eventId':eid},t,None),tokens))
assert sorted(s for s,_ in results)==[201,409],results
idx=next(i for i,(s,_) in enumerate(results) if s==201)
t=tokens[idx]
reg='registrations/'+results[idx][1]['_id']
request('users/'+request('users/me',token=t)['_id'],'DELETE',token=t,expected=409)
request(reg,token=tokens[1-idx],expected=404)
request('registrations','POST',{'eventId':eid},t,409)
request('events/'+eid,'DELETE',token=tokens[0],expected=409)
query='{event(id:"'+eid+'"){ available }}'
assert request('events/graphql','POST',{'query':query})['data']['event']=={'available':0}
def inbox(n):
    for _ in range(35):
        rows=request('notifications',token=t)
        if len(rows)==n:return rows
        time.sleep(1)
    raise AssertionError('Entrega falhou')
if 'FAULT_DIR' in os.environ:
    time.sleep(6)
    assert request(reg,token=t)['status']=='confirmed'
    signal('restart','up')
inbox(1)
assert request('notifications',token=tokens[1-idx])==[]
assert request(reg,'PATCH',{'status':'cancelled'},t)['status']=='cancelled'
assert request('events/'+eid)['available']==1
for row in inbox(2):
    path='notifications/'+row['id']
    request(path,'PATCH',{'status':'read'},t)
    request(path,'DELETE',token=t,expected=204)
request(reg,'DELETE',token=t,expected=204)
request('events/'+eid,'DELETE',token=tokens[0],expected=204)
for t in tokens:
    request('users/'+request('users/me',token=t)['_id'],'DELETE',token=t,expected=204)
    request('users/me',token=t,expected=401)
print('OK — JWT, isolamento, última vaga concorrente, GraphQL, caixa de entrada e cancelamento')
