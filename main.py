from fastapi import FastAPI, Path, HTTPException, Depends,Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
import jwt
from security import SECRET_KEY, ALGORITHM
from sqlalchemy.orm import Session
from database import SessionLocal 
from model import PatientDB, UserDB
from schemas import PatientCreate, PatientUpdate, PatientOut, UserCreate, Token
from security import hash_password, verify_password, create_access_token
from typing import Optional
from fastapi.responses import JSONResponse



app = FastAPI()


@app.exception_handler(HTTPException)

def global_http_exception_handler(request:Request, exc:HTTPException):

    return JSONResponse(
        status_code= exc.status_code,
        content={
            "success":False,
            "status_code": exc.status_code,
            "error_message":exc.detail,
            "route":request.url.path
        }
    )
# Database session manage karne ke liye dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Swagger UI mein Authorize lock button lane aur endpoint batane ke liye contract
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Protected routes ka main Bouncer - Yeh token read karke pura User object return karta hai
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except jwt.ExpiredSignatureError:
        # Revision Note: status_code hamesha lowercase mein hota hai (STATUS_CODE galat tha)
        raise HTTPException(status_code=401, detail="Token has expired! Please login again")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid or fake token")
    
    user = db.query(UserDB).filter(UserDB.username == username).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    
    return user

@app.post("/create", status_code=201)
def create_patient(patient: PatientCreate, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    existing = db.query(PatientDB).filter(PatientDB.id == patient.id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Patient already exist")
    
    # Naye patient ko current logged-in user ki ID (owner_id) ke sath tag karke save kar rahe hain
    new_patient = PatientDB(**patient.model_dump(), owner_id=current_user.id)
    db.add(new_patient)
    db.commit()
    return {"message": "Patient created successfully"}

@app.get("/patient/{patient_id}", response_model=PatientOut)
def get_patient(patient_id: str = Path(...), db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    # Security Rule: Sirf wahi patient dikhao jo is logged-in doctor (owner_id) ka hai
    patient = db.query(PatientDB).filter(PatientDB.id == patient_id, PatientDB.owner_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found or unauthorized")
    
    return patient

@app.put("/edit/{patient_id}")
def update_patient(patient_id: str, patient_update: PatientUpdate, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    # 1. Pehle sirf Query binao (abhi .first() mat lagao) aur check karo ki owner_id match ho
    query = db.query(PatientDB).filter(PatientDB.id == patient_id, PatientDB.owner_id == current_user.id)
    
    # 2. Check karo ki patient exist karta hai ya nahi aur authorized hai ya nahi
    if not query.first():
        raise HTTPException(status_code=404, detail="Patient Not Found or unauthorized")
    
    # 3. Dictionary banao
    update_data = patient_update.model_dump(exclude_unset=True)
    
    # 4. QUERY par update function call karo, patient object par nahi!
    query.update(update_data)

    # 5. Save kar do
    db.commit()
    
    return {"message": "Patient Updated successfully"}

@app.delete("/delete/{patient_id}")
def delete_patient(patient_id: str, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)):
    # Security Rule: Doctor sirf apne hi patient ko delete kar sakta hai
    patient = db.query(PatientDB).filter(PatientDB.id == patient_id, PatientDB.owner_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient Not Found or unauthorized")
    
    db.delete(patient)
    db.commit()

@app.get("/view")
def view_patients(db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user),city: Optional[str]=None,min_age:Optional[int]=None,sort_by:Optional[str]=None,skip:int=0,limit:int=10):
    # Data Isolation: Purani list ki jagah ab filter laga kar sirf current doctor ke patients return honge
    query= db.query(PatientDB).filter(PatientDB.owner_id == current_user.id)

    if city:
        query= query.filter(PatientDB.city==city)
    
    if min_age:
        query= query.filter(PatientDB.age>=min_age)

    
    if sort_by=="age":
        query= query.order_by(PatientDB.age.asc())
    elif sort_by=="name":
        query= query.order_by(PatientDB.name.asc())

    if limit==0:
        return query.all()
    

    query= query.offset(skip).limit(limit)

    return query.all()


@app.post("/register", status_code=201)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(UserDB).filter(UserDB.username == user.username).first()
    if existing_user:
        # Revision Note: FastAPI error context mein 'detail' key use karta hai, 'details' nahi
        raise HTTPException(status_code=400, detail="UserName already registered")
    
    hashed_pwd = hash_password(user.password)
    new_user = UserDB(username=user.username, hashed_password=hashed_pwd)
    db.add(new_user)
    db.commit()
    return {"message": "User registered successfully"}

@app.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # OAuth2PasswordRequestForm ke wajah se ab data JSON nahi, Form Data format mein accept hoga
    db_user = db.query(UserDB).filter(UserDB.username == form_data.username).first()
    
    if not db_user:
        raise HTTPException(status_code=400, detail="Invalid username or password")
    
    if not verify_password(form_data.password, db_user.hashed_password):
        raise HTTPException(status_code=400, detail="Invalid username or password")
    
    access_token = create_access_token(data={"sub": db_user.username})
    return {"access_token": access_token, "token_type": "bearer"}


