from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import pandas as pd
from app.risk_engine import calculate_risk
import shutil
import os

from app.pdf_report import generate_pdf
from fastapi.responses import FileResponse
from app.database import engine
from app.models import Base, Supplier, User
from sqlalchemy.orm import Session
from app.database import SessionLocal

from app.auth import hash_password, verify_password, create_token
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

app = FastAPI()
templates = Jinja2Templates(directory="templates")
Base.metadata.create_all(bind=engine)

UPLOAD_PATH = "data/uploaded.csv"

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    with open(UPLOAD_PATH, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"message": "File uploaded successfully"}

@app.get("/analyze")
def analyze():
    file_path = UPLOAD_PATH if os.path.exists(UPLOAD_PATH) else "data/sample_suppliers.csv"
    df = pd.read_csv(file_path)
    results = calculate_risk(df)

    db: Session = SessionLocal()

    # Clear old data (optional for now)
    db.query(Supplier).delete()

    for r in results:
        supplier = Supplier(
            name=r["supplier"],
            risk_score=r["risk_score"],
            risk_level=r["risk_level"],
            flags=r["flags"]
        )
        db.add(supplier)

    db.commit()
    db.close()
    return {"results": results}

@app.get("/download/pdf")
def download_pdf():
    try:
        file_path = UPLOAD_PATH if os.path.exists(UPLOAD_PATH) else "data/sample_suppliers.csv"
        df = pd.read_csv(file_path)

        results = calculate_risk(df)

        pdf_path = generate_pdf(results)

        return FileResponse(
            path=pdf_path,
            media_type='application/pdf',
            filename="supplier_report.pdf"
        )

    except Exception as e:
        return {"error": str(e)}

@app.get("/history")
def get_history(token: str = Depends(oauth2_scheme)):
    db: Session = SessionLocal()

    suppliers = db.query(Supplier).all()

    db.close()

    return {
        "history": [
            {
                "name": s.name,
                "risk_score": s.risk_score,
                "risk_level": s.risk_level,
                "flags": s.flags
            }
            for s in suppliers
        ]
    }

@app.get("/create-user")
def create_user():
    try:
        db = SessionLocal()

        # CLEAR ALL USERS (clean reset for now)
        db.query(User).delete()
        db.commit()

        user = User(
            username="admin",
            password=hash_password("password123")
        )

        db.add(user)
        db.commit()
        db.close()

        return {"message": "User created clean"}

    except Exception as e:
        return {"error": str(e)}

@app.get("/login")
def login(username: str, password: str):
    db = SessionLocal()

    user = db.query(User).filter(User.username == username).first()

    if not user or not verify_password(password, user.password):
        return {"error": "Invalid credentials"}

    token = create_token({"sub": user.username})

    return {"access_token": token}

@app.get("/login-ui", response_class=HTMLResponse)
def login_ui(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})
