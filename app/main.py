from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from . import models, schemas, database, service # service'i buraya ekledik

# Veritabanı tablolarını oluştur
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Banka API")

# DB Bağlantısı
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def home():
    return {"durum": "Banka Sistemi Aktif"}

# Yeni Hesap Oluşturma (Artık iş mantığı service.py içinde)
@app.post("/accounts/", response_model=schemas.AccountDisplay)
def create_account(account: schemas.AccountCreate, db: Session = Depends(get_db)):
    db_account = service.create_new_account(db, account)
    if db_account is None:
        # Bankacılık kuralı hatası
        raise HTTPException(status_code=400, detail="Bakiye negatif olamaz!")
    return db_account

# Belirli bir hesabı ID ile getirme
@app.get("/accounts/{account_id}", response_model=schemas.AccountDisplay)
def read_account(account_id: int, db: Session = Depends(get_db)):
    db_account = db.query(models.Account).filter(models.Account.id == account_id).first()
    if db_account is None:
        raise HTTPException(status_code=404, detail="Hesap bulunamadı!")
    return db_account
@app.post("/transfer/")
def transfer_money(transfer: schemas.TransferRequest, db: Session = Depends(get_db)):
    result = service.make_transfer(db, transfer)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result