from sqlalchemy import create_engine  # <--- BURASI ÇOK ÖNEMLİ, 'all' kısmını sildik
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./banka.db"

# create_engine olarak düzeltildi
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()