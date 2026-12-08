from datetime import date,datetime,timedelta
from secrets import token_urlsafe
from zoneinfo import ZoneInfo
from fastapi import FastAPI,Depends,HTTPException,Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .config import settings
from .database import Base,engine,get_db,SessionLocal
from . import models,schemas
from .security import create_token,require_admin
from .emailer import notify_new_booking,notify_cancellation
Base.metadata.create_all(bind=engine)
JST=ZoneInfo("Asia/Tokyo")
def now_jst(): return datetime.now(JST).replace(tzinfo=None)
app=FastAPI(title="TAKUMI Booking API",version="1.0.0")
app.add_middleware(CORSMiddleware,allow_origins=settings.allowed_origins,allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
def seed():
    db=SessionLocal()
    try:
        if db.query(models.Service).count()==0:
            db.add_all([models.Service(name=n,duration_minutes=d,price_yen=p,description=desc) for n,d,p,desc in [
                ("カット",60,5500,"シャンプー・ブロー込み"),("カラー",120,8800,"髪の状態に合わせてご提案"),("カット＋カラー",150,13200,"カットとカラーのセット"),("トリートメント",45,4400,"髪質に合わせたケア"),("ヘッドスパ",45,4950,"リラックスヘッドスパ")]])
            db.commit()
    finally: db.close()
seed()
@app.get("/")
def root(): return {"name":"TAKUMI Booking API","docs":"/docs"}
@app.get("/api/health")
def health(): return {"status":"ok"}
@app.get("/api/services",response_model=list[schemas.ServiceOut])
def services(db:Session=Depends(get_db)): return db.query(models.Service).filter(models.Service.active==1).order_by(models.Service.id).all()
def hm(v): return tuple(map(int,v.split(":")))
@app.get("/api/availability")
def availability(day:date=Query(...),service_id:int=Query(...),db:Session=Depends(get_db)):
    if day<now_jst().date(): return {"date":day.isoformat(),"slots":[]}
    s=db.query(models.Service).filter_by(id=service_id,active=1).first()
    if not s: raise HTTPException(404,detail="メニューが見つかりません")
    oh,om=hm(settings.business_open); ch,cm=hm(settings.business_close)
    cur=datetime.combine(day,datetime.min.time()).replace(hour=oh,minute=om); close=datetime.combine(day,datetime.min.time()).replace(hour=ch,minute=cm)
    slots=[]; now=now_jst(); step=max(10,settings.slot_interval_minutes)
    while cur+timedelta(minutes=s.duration_minutes)<=close:
        end=cur+timedelta(minutes=s.duration_minutes)
        conflict=db.query(models.Booking).filter(models.Booking.status=="confirmed",models.Booking.start_at<end,models.Booking.end_at>cur).first()
        if cur>now and not conflict: slots.append(cur.strftime("%H:%M"))
        cur+=timedelta(minutes=step)
    return {"date":day.isoformat(),"slots":slots}
@app.post("/api/bookings",status_code=201)
def book(data:schemas.BookingCreate,db:Session=Depends(get_db)):
    s=db.query(models.Service).filter_by(id=data.service_id,active=1).first()
    if not s: raise HTTPException(404,detail="メニューが見つかりません")
    start=data.start_at.replace(second=0,microsecond=0); end=start+timedelta(minutes=s.duration_minutes)
    oh,om=hm(settings.business_open); ch,cm=hm(settings.business_close)
    if start<=now_jst(): raise HTTPException(400,detail="過去の日時は予約できません")
    if start<start.replace(hour=oh,minute=om) or end>start.replace(hour=ch,minute=cm): raise HTTPException(400,detail="営業時間外の予約です")
    if start.minute%max(10,settings.slot_interval_minutes)!=0: raise HTTPException(400,detail="予約可能な時間を選択してください")
    conflict=db.query(models.Booking).filter(models.Booking.status=="confirmed",models.Booking.start_at<end,models.Booking.end_at>start).first()
    if conflict: raise HTTPException(409,detail="この時間は既に予約されています")
    b=models.Booking(customer_name=data.customer_name.strip(),phone=data.phone.strip(),email=data.email,service_id=s.id,start_at=start,end_at=end,status="confirmed",cancel_token=token_urlsafe(24),note=data.note)
    db.add(b)
    try: db.commit(); db.refresh(b)
    except Exception: db.rollback(); raise HTTPException(409,detail="予約を確定できませんでした。空き状況を再確認してください")
    notify_new_booking(b,s.name)
    return {"message":"予約を受け付けました","booking_id":b.id,"cancel_token":b.cancel_token,"service_name":s.name,"start_at":b.start_at,"end_at":b.end_at}
@app.get("/api/bookings/cancel/{token}")
def get_cancel(token:str,db:Session=Depends(get_db)):
    b=db.query(models.Booking).filter_by(cancel_token=token).first()
    if not b: raise HTTPException(404,detail="予約が見つかりません")
    s=db.query(models.Service).filter_by(id=b.service_id).first()
    return {"booking_id":b.id,"customer_name":b.customer_name,"service_name":s.name if s else "","start_at":b.start_at,"status":b.status}
@app.delete("/api/bookings/cancel/{token}")
def cancel(token:str,db:Session=Depends(get_db)):
    b=db.query(models.Booking).filter_by(cancel_token=token).first()
    if not b: raise HTTPException(404,detail="予約が見つかりません")
    if b.status!="confirmed": raise HTTPException(400,detail="この予約はキャンセルできません")
    b.status="cancelled"; db.commit(); s=db.query(models.Service).filter_by(id=b.service_id).first(); notify_cancellation(b,s.name if s else "")
    return {"message":"予約をキャンセルしました"}
@app.post("/api/admin/login",response_model=schemas.TokenOut)
def login(data:schemas.LoginIn):
    if data.username!=settings.admin_username or data.password!=settings.admin_password: raise HTTPException(401,detail="ユーザー名またはパスワードが違います")
    return {"access_token":create_token(data.username)}
@app.get("/api/admin/bookings")
def admin_bookings(day:date|None=None,status:str|None=None,db:Session=Depends(get_db),_:str=Depends(require_admin)):
    q=db.query(models.Booking)
    if day:
        start=datetime.combine(day,datetime.min.time()); q=q.filter(models.Booking.start_at>=start,models.Booking.start_at<start+timedelta(days=1))
    if status: q=q.filter(models.Booking.status==status)
    result=[]
    for b in q.order_by(models.Booking.start_at.desc()).all():
        s=db.query(models.Service).filter_by(id=b.service_id).first()
        result.append({"id":b.id,"customer_name":b.customer_name,"phone":b.phone,"email":b.email,"service_id":b.service_id,"service_name":s.name if s else "","start_at":b.start_at,"end_at":b.end_at,"status":b.status,"note":b.note})
    return result
@app.patch("/api/admin/bookings/{booking_id}")
def update_booking(booking_id:int,data:schemas.StatusUpdate,db:Session=Depends(get_db),_:str=Depends(require_admin)):
    if data.status not in {"confirmed","cancelled","completed"}: raise HTTPException(400,detail="無効な予約状態です")
    b=db.query(models.Booking).filter_by(id=booking_id).first()
    if not b: raise HTTPException(404,detail="予約が見つかりません")
    old=b.status; b.status=data.status; db.commit()
    if data.status=="cancelled" and old!="cancelled":
        s=db.query(models.Service).filter_by(id=b.service_id).first(); notify_cancellation(b,s.name if s else "")
    return {"message":"更新しました","status":b.status}
