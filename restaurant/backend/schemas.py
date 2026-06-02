from pydantic import BaseModel
from typing import Optional


class DishCreate(BaseModel):
    name: str
    price: float
    category: str = ""
    image: str = ""
    description: str = ""


class DishUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[float] = None
    category: Optional[str] = None
    image: Optional[str] = None
    description: Optional[str] = None
    is_available: Optional[int] = None


class OrderItemCreate(BaseModel):
    dish_id: int
    dish_name: str
    price: float
    quantity: int = 1
    flavor: str = ""
    remark: str = ""


class OrderCreate(BaseModel):
    table_no: str
    items: list[OrderItemCreate]
