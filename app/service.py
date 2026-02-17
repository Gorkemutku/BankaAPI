import logging
import uuid
from sqlalchemy.orm import Session
from . import models, schemas

# 1. Logging Ayarları (Hangi işlemin ne zaman yapıldığını takip etmek için)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# --- HESAP OLUŞTURMA İŞLEMİ ---
def create_new_account(db: Session, account_data: schemas.AccountCreate):
    logger.info(f"Yeni hesap açma isteği geldi: {account_data.owner_name}")

    # İş Kuralı: Bakiye negatif olamaz
    if account_data.balance < 0:
        logger.warning(f"Hesap açma reddedildi: Negatif bakiye denemesi ({account_data.balance})")
        return None
    
    # Yeni hesap objesi oluşturma (Repository katmanına hazırlık)
    db_account = models.Account(
        owner_name=account_data.owner_name,
        balance=account_data.balance,
        account_number=str(uuid.uuid4())[:8] # Benzersiz 8 haneli hesap no
    )
    
    db.add(db_account)
    db.commit()
    db.refresh(db_account)
    
    logger.info(f"Hesap başarıyla oluşturuldu: ID={db_account.id}, AccNo={db_account.account_number}")
    return db_account

# --- PARA TRANSFERİ İŞLEMİ ---
def make_transfer(db: Session, transfer: schemas.TransferRequest):
    # 1. Gönderen ve alıcı hesaplarını veritabanından çek
    sender = db.query(models.Account).filter(models.Account.id == transfer.sender_id).first()
    receiver = db.query(models.Account).filter(models.Account.id == transfer.receiver_id).first()

    # 2. Güvenlik Kontrolleri
    if not sender or not receiver:
        logger.error("Transfer başarısız: Hesaplardan biri bulunamadı.")
        return {"error": "Hesap bulunamadı"}
    
    if sender.balance < transfer.amount:
        logger.warning(f"Transfer başarısız: Yetersiz bakiye. Gönderen ID: {sender.id}, Bakiye: {sender.balance}")
        return {"error": "Hesap bakiyesi yetersiz"}

    # 3. Mantıksal İşlem (Para Transferi)
    try:
        sender.balance -= transfer.amount
        receiver.balance += transfer.amount

        # 4. Değişiklikleri Veritabanına Kaydet
        db.commit()
        logger.info(f"TRANSFER BAŞARILI: {transfer.amount} TL. {sender.id} -> {receiver.id}")
        return {"message": "Transfer işlemi başarıyla tamamlandı"}
    
    except Exception as e:
        db.rollback() # Hata olursa işlemleri geri al (Bankacılıkta kritik!)
        logger.error(f"Transfer sırasında sistem hatası oluştu: {str(e)}")
        return {"error": "İşlem sırasında bir hata oluştu"}