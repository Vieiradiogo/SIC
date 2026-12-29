from fastapi import HTTPException
from . import services

def get_item(db, item_id, user):
    item = services.get_notification(db, str(item_id), user['_id'])
    if item is None:
        raise HTTPException(404, 'Notificação não encontrada.')
    return item

def mark_read(db,item):
    item.status = 'read'
    db.commit()
    return item

def remove(db,item):
    db.delete(item)
    db.commit()
