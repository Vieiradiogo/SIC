"""Gerar uma stack com segredos externos e verificações de saúde."""
import json
from pathlib import Path
names=['gateway','users','events','registrations','notifications']
stack={'version':'3.8','services':{},'secrets':{},'networks':{'campus':{'driver':'overlay'}}}
for name in names:
    svc={'image':'${REGISTRY}/campus-'+name+':${TAG}','networks':['campus'],
         'deploy':{'replicas':2,'placement':{'max_replicas_per_node':1},
                   'restart_policy':{'condition':'any','delay':'3s'},
                   'update_config':{'parallelism':1,'failure_action':'rollback'}}}
    stack['services'][name]=svc
    url='http://127.0.0.1:3000/api/'+name+'/health'
    if name=='gateway':
        svc['ports']=['8080:8080']
        check=['CMD','wget','-qO-','http://127.0.0.1:8080/health']
    elif name=='notifications':
        check=['CMD','python','-c',f"import urllib.request; urllib.request.urlopen('{url}',timeout=3)"]
    else:
        check=['CMD','node','-e',f"fetch('{url}').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"]
    svc['healthcheck']={'test':check,'interval':'10s','timeout':'5s','retries':3,'start_period':'25s'}
    if name!='gateway':
        secrets=['DATABASE_URL' if name=='notifications' else 'MONGO_URL']
        if name=='users':secrets.append('JWT_SECRET')
        svc['secrets']=[]
        for key in secrets:
            source='campus_'+name+'_'+key.lower()
            stack['secrets'][source]={'external':True}
            svc['secrets'].append({'source':source,'target':key})
Path('stack.yml').write_text(json.dumps(stack,indent=2)+'\n')
