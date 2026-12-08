from datetime import datetime
from pydantic import BaseModel,Field,ConfigDict
class ServiceOut(BaseModel):
    id:int
    name:str
    duration_minutes:int
    price_yen:int
    description:str=""
    model_config=ConfigDict(from_attributes=True)
class BookingCreate(BaseModel):
    customer_name:str=Field(min_length=1,max_length=100)
    phone:str=Field(min_length=7,max_length=30)
    email:str=Field(min_length=5,max_length=255)
    service_id:int
    start_at:datetime
    note:str=Field(default="",max_length=1000)
class LoginIn(BaseModel):
    username:str
    password:str
class TokenOut(BaseModel):
    access_token:str
    token_type:str="bearer"
class StatusUpdate(BaseModel):
    status:str
