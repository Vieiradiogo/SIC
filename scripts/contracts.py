"""Gerar contratos e coleção de demonstração a partir dos mesmos exemplos."""
from pathlib import Path
import json
def write(path,data):
    Path(path).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
collection={'info':{'name':'CampusEventos • demo','schema':'https://schema.getpostman.com/json/collection/v2.1.0/collection.json'},
'variable':[{'key':'base','value':'http://127.0.0.1:8080'}],'item':[]}
def add(label,path,method='get',example=None,private=True,save=None):
    req={'method':method.upper(),'url':'{{base}}'+path,'header':[]}
    if private: req['header'].append({'key':'Authorization','value':'Bearer {{token}}'})
    if example:
        req['header'].append({'key':'Content-Type','value':'application/json'})
        req['body']={'mode':'raw','raw':json.dumps(example,ensure_ascii=False)}
    item={'name':label,'request':req}
    js=['pm.test("Sucesso",()=>pm.expect(pm.response.code).to.be.within(200,299))']
    if save: js.append(f'pm.collectionVariables.set("{save}",pm.response.json().'+('token' if save=='token' else 'id' if save=='notification' else '_id')+')')
    item['event']=[{'listen':'test','script':{'type':'text/javascript','exec':js}}]
    collection['item'].append(item)
    return item

auth=dict(email='demo@example.test',password='ExemploLocal123!')
query={'query':'{ events { id title startsAt available } }'}
examples={
'users':(dict(auth,name='Ana Silva'),dict(name='Ana Costa'),'user'),
'events':(dict(title='Workshop de Cloud',startsAt='2030-01-15T14:00:00Z',location='Auditório',capacity=30),dict(capacity=25),'event'),
'registrations':(dict(eventId='{{event}}'),dict(status='cancelled'),'registration'),
'notifications':(dict(registration_id='{{registration}}',message='Levar portátil'),dict(status='read'),'notification')}
add('Gateway','/health',private=False)
for name,(create,patch,key) in examples.items():
    root='/api/'+name
    paths={}
    def op(method,suffix,title,example=None,private=True,code=200):
        spec={'summary':title,'security':[{'jwt':[]}] if private else [],
              'responses':{str(code):{'description':'Sucesso'},'400':{'description':'Pedido inválido'},'503':{'description':'Dependência indisponível'}}}
        if private or suffix=='/login': spec['responses']['401']={'description':'Credenciais inválidas'}
        if suffix=='/{id}':
            spec['parameters']=[dict(name='id',required=True,schema={'type':'string'},**{'in':'path'})]
            spec['responses']['404']={'description':'Registo inexistente ou privado'}
            if name=='users':spec['responses']['403']={'description':'Perfil privado'}
        if method!='get':spec['responses']['409']={'description':'Duplicado ou conflito de estado'}
        if name=='registrations' and method=='post':spec['responses']['202']={'description':'Reserva pendente. Consultar por ID.'}
        if example:
            props={k:{'type':'integer' if type(v)==int else 'string','example':'507f1f77bcf86cd799439011' if str(v).startswith('{{') else v} for k,v in example.items()}
            schema=dict(type='object',properties=props,minProperties=1)
            if method!='patch' or name=='registrations':schema['required']=list(props)
            if suffix=='/graphql': props.update(variables={'type':'object'},operationName={'type':'string'})
            spec['requestBody']={'required':True,'content':{'application/json':{'schema':schema}}}
        paths.setdefault(root+suffix,{})[method]=spec
    op('get','/health','Prontidão',private=False)
    op('get','','Listar registos acessíveis',private=name!='events')
    op('get','/{id}','Consultar por ID',private=name!='events')
    op('post','','Criar',create,name!='users',201)
    op('patch','/{id}','Cancelar' if name=='registrations' else 'Atualizar',patch if name=='registrations' else {k:v for k,v in create.items() if k!='password'})
    op('delete','/{id}','Eliminar',code=204)
    add(name+' • estado',root+'/health',private=False)
    add(name+' • criar',root,'post',create,name!='users',key)
    if name=='users':
        op('post','/login','Obter JWT por uma hora',auth,False)
        op('get','/me','Perfil atual')
        add('Autenticar',root+'/login','post',auth,False,'token')
        add('Perfil',root+'/me')
    if name=='events':
        op('post','/graphql','Consultar events ou event(id: ID!)',query,False)
        add('Vagas por GraphQL',root+'/graphql','post',query,False)
    add(name+' • listar',root)
    path=root+'/{{'+key+'}}'
    add(name+' • consultar',path)
    if name!='registrations':add(name+' • alterar',path,'patch',patch)
    if name!='notifications':
        write('services/'+name+'/openapi.json',{'openapi':'3.0.3','info':{'title':'CampusEventos • '+name,'version':'1.0.0'},'paths':paths,
        'components':{'securitySchemes':{'jwt':{'type':'http','scheme':'bearer','bearerFormat':'JWT'}}}})
add('Cancelar após confirmação','/api/registrations/{{registration}}','patch',{'status':'cancelled'})
add('Consultar mensagens','/api/notifications')['event'].append({'listen':'prerequest','script':{'type':'text/javascript','exec':['setTimeout(()=>{},6500)']}})
for name,(_,_,key) in reversed(examples.items()):
    add(name+' • eliminar','/api/'+name+'/{{'+key+'}}','delete')
write('docs/postman.json',collection)
