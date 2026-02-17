from sqlalchemy import Column, Integer, String, Float
from .database import Base

class Account(Base):
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    owner_name = Column(String)  # Hesap sahibinin adı
    account_number = Column(String, unique=True, index=True) # Hesap No
    balance = Column(Float, default=0.0) # Bakiye