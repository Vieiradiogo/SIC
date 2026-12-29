from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from uuid import uuid5, NAMESPACE_URL
from .models import Notification

def list_notifications(db, owner):
    return db.scalars(select(Notification).where(Notification.owner == owner)
                      .order_by(Notification.created_at.desc()).limit(100)).all()

def create_notification(db, data, user):
    item = Notification(**data.model_dump(),owner=user['_id'],recipient=user['email'])
    db.add(item)
    db.commit()
    return item

def deliver(db, data):
    key = str(uuid5(NAMESPACE_URL, 'campus/'+data.registration_id+'/'+data.status))
    db.add(Notification(id=key, **data.model_dump(exclude={'status'})))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        if db.get(Notification,key) is None:
            raise

def get_notification(db, item_id, owner):
    return db.scalar(select(Notification).filter_by(id=item_id,owner=owner))
