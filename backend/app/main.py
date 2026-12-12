from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy import create_engine, Column, Integer, String, Boolean, Date, ForeignKey, UniqueConstraint
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from jose import jwt, JWTError
from passlib.context import CryptContext
from datetime import date, datetime, timedelta
from calendar import monthrange
from pydantic import BaseModel
from typing import Optional
import os, json

DATABASE_URL=os.getenv('DATABASE_URL','sqlite:///./roster.db')
connect_args={'check_same_thread':False} if DATABASE_URL.startswith('sqlite') else {}
engine=create_engine(DATABASE_URL,connect_args=connect_args,pool_pre_ping=True)
SessionLocal=sessionmaker(bind=engine,autocommit=False,autoflush=False)
Base=declarative_base(); SECRET_KEY=os.getenv('SECRET_KEY','change-this-secret-before-deployment'); ALGORITHM='HS256'
pwd=CryptContext(schemes=['bcrypt'],deprecated='auto'); oauth2=OAuth2PasswordBearer(tokenUrl='/api/auth/login')
app=FastAPI(title='Smart Roster Management API',version='1.0.0',description='Constraint-aware monthly workforce roster manager')
app.add_middleware(CORSMiddleware,allow_origins=os.getenv('CORS_ORIGINS','*').split(','),allow_credentials=True,allow_methods=['*'],allow_headers=['*'])

class User(Base):
 __tablename__='users'; id=Column(Integer,primary_key=True); username=Column(String,unique=True,index=True); password_hash=Column(String); role=Column(String,default='manager')
class Pod(Base):
 __tablename__='pods'; id=Column(Integer,primary_key=True); name=Column(String,unique=True); lead=Column(String)
class Employee(Base):
 __tablename__='employees'; id=Column(Integer,primary_key=True); name=Column(String); email=Column(String,unique=True); pod_id=Column(Integer,ForeignKey('pods.id')); active=Column(Boolean,default=True); preferred_off=Column(String,default='Sunday')
class Brand(Base):
 __tablename__='brands'; id=Column(Integer,primary_key=True); name=Column(String,unique=True); description=Column(String,default=''); active=Column(Boolean,default=True)
class Process(Base):
 __tablename__='processes'; id=Column(Integer,primary_key=True); name=Column(String,unique=True)
class Assignment(Base):
 __tablename__='assignments'; id=Column(Integer,primary_key=True); employee_id=Column(Integer,ForeignKey('employees.id')); brand_id=Column(Integer,ForeignKey('brands.id')); process_id=Column(Integer,ForeignKey('processes.id')); min_staff=Column(Integer,default=1); operating_rule=Column(String,default='365'); shift=Column(String,default='09:00-18:00'); active=Column(Boolean,default=True)
class Leave(Base):
 __tablename__='leaves'; id=Column(Integer,primary_key=True); employee_id=Column(Integer,ForeignKey('employees.id')); start_date=Column(Date); end_date=Column(Date); leave_type=Column(String,default='planned'); status=Column(String,default='approved'); note=Column(String,default='')
class Holiday(Base):
 __tablename__='holidays'; id=Column(Integer,primary_key=True); holiday_date=Column(Date,unique=True); name=Column(String)
class RosterEntry(Base):
 __tablename__='roster_entries'; id=Column(Integer,primary_key=True); roster_month=Column(String,index=True); work_date=Column(Date,index=True); employee_id=Column(Integer,ForeignKey('employees.id')); brand_id=Column(Integer,ForeignKey('brands.id'),nullable=True); process_id=Column(Integer,ForeignKey('processes.id'),nullable=True); status=Column(String,default='WORK'); shift=Column(String,default='09:00-18:00'); note=Column(String,default='')

Base.metadata.create_all(bind=engine)
def db():
 s=SessionLocal()
 try: yield s
 finally: s.close()
def token_for(user): return jwt.encode({'sub':user.username,'exp':datetime.utcnow()+timedelta(hours=12)},SECRET_KEY,algorithm=ALGORITHM)
def current_user(token:str=Depends(oauth2),s:Session=Depends(db)):
 try: username=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM]).get('sub')
 except JWTError: raise HTTPException(401,'Invalid or expired token')
 u=s.query(User).filter_by(username=username).first()
 if not u: raise HTTPException(401,'User not found')
 return u
def manager(u=Depends(current_user)):
 if u.role not in ('manager','admin'): raise HTTPException(403,'Manager access required')
 return u

@app.on_event('startup')
def seed():
 s=SessionLocal()
 try:
  if not s.query(User).first(): s.add(User(username='admin',password_hash=pwd.hash('Roster@123'),role='admin'))
  if s.query(Employee).count()==0:
   pod_names=[('Alpha Pod','Aarav Mehta'),('Beta Pod','Diya Rao'),('Gamma Pod','Kabir Shah'),('Delta Pod','Ananya Iyer')]
   pods=[]
   for n,l in pod_names: p=Pod(name=n,lead=l); s.add(p); pods.append(p)
   s.flush()
   processes=[]
   for n in ['Customer Support','Abandoned Cart Conversion','Retention','NDR Management','Order Operations']:
    x=Process(name=n); s.add(x); processes.append(x)
   brands=[]
   brand_names=["Aster Living","Mira Naturals","Nova Wear","Urban Pantry","Kaira Beauty","Zenvy Home","Orchid Wellness","Veda Organics","Loom Studio","Clover Kids","Amber & Oak","Blue Finch","Cedar & Sage","Dawn Market","Everly Goods","Fable Foods","Grove Active","Haven House","Indigo Lane","Juniper Co","Kindred Skin","Luna Craft"]
   for name in brand_names:
    b=Brand(name=name,description='Sample D2C brand'); s.add(b); brands.append(b)
   s.flush()
   names=['Aarav Mehta','Diya Rao','Kabir Shah','Ananya Iyer','Rohan Kulkarni','Meera Nair','Ishaan Joshi','Sana Khan','Vivaan Patil','Tara Menon','Arjun Das','Kiara Shetty','Reyansh Gupta','Ira Desai','Aditya Rao','Myra Shah','Krish Bhat','Aanya Kapoor','Dev Malhotra','Riya Sen','Neil Fernandes','Sara Thomas','Yash Jain','Nisha Pillai','Omkar Patil','Avni Rao','Rudra Bose','Mahi Kulkarni','Veer Sinha','Pihu Nair','Samar Roy','Anvi Shah']
   emps=[]
   for i,n in enumerate(names):
    e=Employee(name=n,email=f'employee{i+1}@example.com',pod_id=pods[i%4].id,preferred_off=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'][i%7]); s.add(e); emps.append(e)
   s.flush()
   # 18/22 brands (81.8%) are single-resource. Each dedicated employee handles all three processes.
   for i in range(18):
    rule='365' if i%3==0 else ('NO_HOLIDAY' if i%3==1 else 'WEEKDAYS')
    for pi in range(3): s.add(Assignment(employee_id=emps[i].id,brand_id=brands[i].id,process_id=processes[pi].id,min_staff=1,operating_rule=rule,shift='09:00-18:00'))
   # Four multi-resource brands, each staffed by three employees. The first employee overlaps CS and ACC.
   for brand_idx in range(18,22):
    base=18+(brand_idx-18)*3
    rule='365' if brand_idx%2==0 else 'NO_HOLIDAY'
    for j in range(3):
     process_ids=[0,1] if j==0 else [j]
     for pidx in process_ids:
      s.add(Assignment(employee_id=emps[base+j].id,brand_id=brands[brand_idx].id,process_id=processes[pidx].id,min_staff=1,operating_rule=rule,shift='09:00-18:00'))
   # Two employees remain in the unassigned backup pool for manager allocation during a change event.
   for d,n in [(date(2026,12,25),'Christmas'),(date(2027,1,1),'New Year'),(date(2027,1,26),'Republic Day')]: s.add(Holiday(holiday_date=d,name=n))
  s.commit()
 finally: s.close()

@app.get('/api/health')
def health(): return {'status':'ok','service':'Smart Roster API'}
@app.post('/api/auth/login')
def login(form:OAuth2PasswordRequestForm=Depends(),s:Session=Depends(db)):
 u=s.query(User).filter_by(username=form.username).first()
 if not u or not pwd.verify(form.password,u.password_hash): raise HTTPException(401,'Incorrect username or password')
 return {'access_token':token_for(u),'token_type':'bearer','username':u.username,'role':u.role}
@app.get('/api/auth/me')
def me(u=Depends(current_user)): return {'username':u.username,'role':u.role}
@app.get('/api/dashboard')
def dashboard(s:Session=Depends(db),u=Depends(current_user)):
 return {'employees':s.query(Employee).filter_by(active=True).count(),'brands':s.query(Brand).filter_by(active=True).count(),'processes':s.query(Process).count(),'pods':s.query(Pod).count(),'assignments':s.query(Assignment).filter_by(active=True).count(),'approved_leaves':s.query(Leave).filter_by(status='approved').count(),'roster_entries':s.query(RosterEntry).count()}
@app.get('/api/master-data')
def master(s:Session=Depends(db),u=Depends(current_user)):
 return {'employees':[{'id':x.id,'name':x.name,'email':x.email,'pod_id':x.pod_id,'active':x.active,'preferred_off':x.preferred_off} for x in s.query(Employee).all()],'pods':[{'id':x.id,'name':x.name,'lead':x.lead} for x in s.query(Pod).all()],'brands':[{'id':x.id,'name':x.name,'description':x.description,'active':x.active} for x in s.query(Brand).all()],'processes':[{'id':x.id,'name':x.name} for x in s.query(Process).all()],'assignments':[{'id':x.id,'employee_id':x.employee_id,'brand_id':x.brand_id,'process_id':x.process_id,'min_staff':x.min_staff,'operating_rule':x.operating_rule,'shift':x.shift,'active':x.active} for x in s.query(Assignment).all()],'leaves':[{'id':x.id,'employee_id':x.employee_id,'start_date':str(x.start_date),'end_date':str(x.end_date),'leave_type':x.leave_type,'status':x.status,'note':x.note} for x in s.query(Leave).all()],'holidays':[{'id':x.id,'date':str(x.holiday_date),'name':x.name} for x in s.query(Holiday).all()]}
class EmployeeIn(BaseModel): name:str; email:str; pod_id:int; preferred_off:str='Sunday'
class LeaveIn(BaseModel): employee_id:int; start_date:date; end_date:date; leave_type:str='planned'; status:str='approved'; note:str=''
class AssignmentIn(BaseModel): employee_id:int; brand_id:int; process_id:int; min_staff:int=1; operating_rule:str='365'; shift:str='09:00-18:00'
class EntryEdit(BaseModel): status:str; note:Optional[str]='Manual edit'
@app.post('/api/employees')
def add_employee(x:EmployeeIn,s:Session=Depends(db),u=Depends(manager)):
 if s.query(Employee).filter_by(email=x.email).first(): raise HTTPException(400,'Email already exists')
 e=Employee(**x.model_dump()); s.add(e); s.commit(); return {'id':e.id,'message':'Employee created'}
@app.post('/api/assignments')
def add_assignment(x:AssignmentIn,s:Session=Depends(db),u=Depends(manager)):
 a=Assignment(**x.model_dump()); s.add(a); s.commit(); return {'id':a.id,'message':'Assignment created'}
@app.post('/api/leaves')
def add_leave(x:LeaveIn,s:Session=Depends(db),u=Depends(manager)):
 if x.end_date<x.start_date: raise HTTPException(400,'End date must be on or after start date')
 l=Leave(**x.model_dump()); s.add(l); s.commit(); return {'id':l.id,'message':'Leave saved. Regenerate or validate the affected roster.'}
@app.post('/api/rosters/generate')
def generate(payload:dict,s:Session=Depends(db),u=Depends(manager)):
 year=int(payload.get('year',date.today().year)); month=int(payload.get('month',date.today().month)); month_key=f'{year:04d}-{month:02d}'
 if month<1 or month>12: raise HTTPException(400,'Invalid month')
 s.query(RosterEntry).filter_by(roster_month=month_key).delete()
 days=monthrange(year,month)[1]; assignments=s.query(Assignment).filter_by(active=True).all(); holidays={h.holiday_date for h in s.query(Holiday).all()}; leaves=s.query(Leave).filter_by(status='approved').all(); employee_map={e.id:e for e in s.query(Employee).filter_by(active=True).all()}
 # Build one employee-day workload across all assignments. Configured weekly off is a hard availability constraint.
 entries=[]; conflicts=[]; counts={}
 for daynum in range(1,days+1):
  d=date(year,month,daynum); weekday=d.strftime('%A'); holiday=d in holidays
  active_by_key={}
  for a in assignments:
   e=employee_map.get(a.employee_id)
   if not e: continue
   if a.operating_rule=='WEEKDAYS' and weekday in ('Saturday','Sunday'): continue
   if a.operating_rule=='NO_HOLIDAY' and holiday: continue
   if a.operating_rule=='WEEKDAYS' and holiday: continue
   key=(a.brand_id,a.process_id); active_by_key.setdefault(key,[]).append((a,e))
  # Assign coverage by process. Prefer employees not already selected for another responsibility that day.
  assigned_emp=set(); day_rows=[]
  for (bid,pid),candidates in active_by_key.items():
   required=max(a.min_staff for a,e in candidates); eligible=[]
   for a,e in candidates:
    on_leave=any(l.employee_id==e.id and l.start_date<=d<=l.end_date for l in leaves)
    if not on_leave and e.preferred_off!=weekday: eligible.append((a,e))
   eligible.sort(key=lambda pair:(pair[1].preferred_off==weekday,pair[1].id in assigned_emp,pair[1].id))
   chosen=[]
   for a,e in eligible:
    if len(chosen)>=required: break
    # An employee can cover multiple assigned processes in a day, but cannot be double-booked into incompatible shifts.
    if any(x[1].id==e.id and x[0].shift!=a.shift for x in chosen): continue
    chosen.append((a,e)); assigned_emp.add(e.id)
   for a,e in chosen: day_rows.append((a,e,'WORK',''))
   if len(chosen)<required:
    conflicts.append({'date':str(d),'brand_id':bid,'process_id':pid,'type':'COVERAGE_GAP','severity':'critical','required':required,'available':len(chosen),'message':f'Coverage gap: requires {required}, only {len(chosen)} available.'})
  for a,e,st,note in day_rows:
   entries.append(RosterEntry(roster_month=month_key,work_date=d,employee_id=e.id,brand_id=a.brand_id,process_id=a.process_id,status=st,shift=a.shift,note=note))
  # Add one OFF marker per employee-day not otherwise scheduled, distinguishing leave/public holiday/preferred off.
  for eid,e in employee_map.items():
   if eid in assigned_emp: continue
   on_leave=any(l.employee_id==eid and l.start_date<=d<=l.end_date for l in leaves)
   status_text='LEAVE' if on_leave else ('HOLIDAY' if holiday else ('WEEKLY_OFF' if e.preferred_off==weekday else 'OFF'))
   # One marker per employee; null brand/process means no active allocation for that date.
   entries.append(RosterEntry(roster_month=month_key,work_date=d,employee_id=eid,brand_id=None,process_id=None,status=status_text,shift='',note=''))
 s.add_all(entries); s.commit()
 return {'month':month_key,'entries_created':len(entries),'conflict_count':len(conflicts),'conflicts':conflicts,'message':'Roster generated. Review validation before publishing.'}
@app.get('/api/rosters/{month_key}')
def get_roster(month_key:str,s:Session=Depends(db),u=Depends(current_user)):
 rows=s.query(RosterEntry).filter_by(roster_month=month_key).order_by(RosterEntry.work_date,RosterEntry.employee_id).all()
 em={x.id:x.name for x in s.query(Employee).all()}; br={x.id:x.name for x in s.query(Brand).all()}; pr={x.id:x.name for x in s.query(Process).all()}
 return [{'id':r.id,'date':str(r.work_date),'employee_id':r.employee_id,'employee':em.get(r.employee_id,'Unknown'),'brand_id':r.brand_id,'brand':br.get(r.brand_id,'—'),'process_id':r.process_id,'process':pr.get(r.process_id,'—'),'status':r.status,'shift':r.shift,'note':r.note} for r in rows]
@app.get('/api/rosters/{month_key}/validate')
def validate(month_key:str,s:Session=Depends(db),u=Depends(current_user)):
 rows=s.query(RosterEntry).filter_by(roster_month=month_key).all(); issues=[]
 # Re-evaluate each active requirement against the actual roster, including employee leave and availability.
 for a in s.query(Assignment).filter_by(active=True).all():
  for daynum in range(1,monthrange(int(month_key[:4]),int(month_key[5:7]))[1]+1):
   d=date(int(month_key[:4]),int(month_key[5:7]),daynum); wd=d.strftime('%A'); holiday=s.query(Holiday).filter_by(holiday_date=d).first()
   if a.operating_rule=='WEEKDAYS' and wd in ('Saturday','Sunday'): continue
   if a.operating_rule in ('NO_HOLIDAY','WEEKDAYS') and holiday: continue
   n=sum(1 for r in rows if r.work_date==d and r.brand_id==a.brand_id and r.process_id==a.process_id and r.status=='WORK')
   if n<a.min_staff and not any(i['date']==str(d) and i['brand_id']==a.brand_id and i['process_id']==a.process_id for i in issues):
    issues.append({'date':str(d),'brand_id':a.brand_id,'process_id':a.process_id,'type':'COVERAGE_GAP','severity':'critical','required':a.min_staff,'available':n,'message':f'Coverage gap: {n}/{a.min_staff} staff.'})
 return {'month':month_key,'valid':len(issues)==0,'issue_count':len(issues),'issues':issues}
@app.patch('/api/roster-entries/{entry_id}')
def edit_entry(entry_id:int,x:EntryEdit,s:Session=Depends(db),u=Depends(manager)):
 r=s.query(RosterEntry).filter_by(id=entry_id).first()
 if not r: raise HTTPException(404,'Roster entry not found')
 if x.status not in ['WORK','OFF','WEEKLY_OFF','LEAVE','HOLIDAY']: raise HTTPException(400,'Unsupported status')
 r.status=x.status; r.note=x.note or ''; s.commit(); return {'message':'Entry updated. Run validation to check impact.'}
