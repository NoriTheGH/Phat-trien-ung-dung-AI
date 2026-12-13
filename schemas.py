from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict


class OrderCreate(BaseModel):
    customer_name: str
    product_description: str
    status: Optional[str] = "Pending"


class OrderUpdate(BaseModel):
    customer_name: Optional[str] = None
    product_description: Optional[str] = None
    status: Optional[str] = None


class OrderLogResponse(BaseModel):
    log_id: int
    order_id: int
    email_content: str
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class OrderResponse(BaseModel):
    order_id: int
    customer_name: str
    product_description: str
    priority: str
    status: str
    created_at: Optional[datetime] = None
    logs: List[OrderLogResponse] = []

    model_config = ConfigDict(from_attributes=True)