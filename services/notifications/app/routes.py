import os, json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from uuid import UUID
from fastapi import APIRouter, Depends, Response, HTTPException
from fastapi.security import HTTPBearer
from sqlalchemy import text
from .database import session
from .schemas import CreateNotification, NotificationOut, Delivery, Update
from . import controllers, services
router = APIRouter()
path = '/api/notifications'

def current(auth=Depends(HTTPBearer())):
    url = os.getenv('USERS_URL','http://users:3000') + '/api/users/me'
    try:
        with urlopen(Request(url, headers={'Authorization':'Bearer '+auth.credentials}),timeout=2) as r:
            return json.load(r)
    except HTTPError as e:
        raise HTTPException(401 if e.code == 401 else 503)
    except (URLError,TimeoutError):
        raise HTTPException(503)

@router.get(path+'/health')
def health(db=Depends(session)):
    db.execute(text('SELECT 1'))
    return {'service': 'notifications', 'status': 'ok'}

@router.post('/internal/inbox',status_code=204,include_in_schema=False)
def deliver(data:Delivery,db=Depends(session)):
    services.deliver(db,data)

@router.get(path,response_model=list[NotificationOut])
def list_items(db=Depends(session),user=Depends(current)):
    return services.list_notifications(db,user['_id'])

@router.post(path,response_model=NotificationOut,status_code=201)
def create_item(data:CreateNotification,response:Response,db=Depends(session),user=Depends(current)):
    item = services.create_notification(db,data,user)
    response.headers['Location'] = f'{path}/{item.id}'
    return item

@router.get(path+'/{item_id}',response_model=NotificationOut)
def get_item(item_id:UUID,db=Depends(session),user=Depends(current)):
    return controllers.get_item(db,item_id,user)

@router.patch(path+'/{item_id}',response_model=NotificationOut)
def update_item(item_id:UUID,data:Update,db=Depends(session),user=Depends(current)):
    return controllers.mark_read(db,controllers.get_item(db,item_id,user))

@router.delete(path+'/{item_id}',status_code=204)
def delete_item(item_id:UUID,db=Depends(session),user=Depends(current)):
    controllers.remove(db,controllers.get_item(db,item_id,user))
