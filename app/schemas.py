from pydantic import BaseModel

# Ortak alanlar
class AccountBase(BaseModel):
    owner_name: str
    balance: float

    class Config:
        from_attributes = True

# Yeni hesap oluştururken (Input)
class AccountCreate(AccountBase):
    pass

# Hesabı geri dönerken (Output) - Hata buradaki ismin eksikliğinden kaynaklanıyor
class AccountDisplay(AccountBase):
    id: int
    account_number: str
# Para transferi için gerekli veriler
class TransferRequest(BaseModel):
    sender_id: int
    receiver_id: int
    amount: float    