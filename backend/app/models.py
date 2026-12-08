from sqlalchemy import Column,Integer,String,DateTime,ForeignKey,Text
from .database import Base
class Service(Base):
    __tablename__="services"
    id=Column(Integer,primary_key=True,index=True)
    name=Column(String(100),nullable=False)
    duration_minutes=Column(Integer,nullable=False,default=60)
    price_yen=Column(Integer,nullable=False,default=0)
    description=Column(Text,default="")
    active=Column(Integer,nullable=False,default=1)
class Booking(Base):
    __tablename__="bookings"
    id=Column(Integer,primary_key=True,index=True)
    customer_name=Column(String(100),nullable=False)
    phone=Column(String(30),nullable=False)
    email=Column(String(255),nullable=False)
    service_id=Column(Integer,ForeignKey("services.id"),nullable=False)
    start_at=Column(DateTime,nullable=False,index=True)
    end_at=Column(DateTime,nullable=False)
    status=Column(String(20),nullable=False,default="confirmed")
    cancel_token=Column(String(64),nullable=False,unique=True,index=True)
    note=Column(Text,default="")
