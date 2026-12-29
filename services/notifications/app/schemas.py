from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class CreateNotification(BaseModel):
    model_config = ConfigDict(extra='forbid')
    registration_id: str = Field(pattern=r'^[a-fA-F0-9]{24}$')
    message: str = Field(min_length=1, max_length=1000)

class Delivery(CreateNotification):
    owner: str = Field(pattern=r'^[a-fA-F0-9]{24}$')
    recipient: str
    status: Literal['confirmed','cancelled']

class Update(BaseModel):
    status: Literal['read']

class NotificationOut(CreateNotification):
    model_config = ConfigDict(from_attributes=True)
    id: str
    recipient: str
    status: Literal['unread','read']
    created_at: datetime
