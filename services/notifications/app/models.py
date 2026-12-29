from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import Column, String, DateTime, Text
from .database import Base
class Notification(Base):
    __tablename__ = 'inbox'
    owner = Column(String(24), nullable=False, index=True)
    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    registration_id = Column(String(24), nullable=False)
    recipient = Column(String(254), nullable=False)
    message = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default='unread')
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
