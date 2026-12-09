from pwdlib import PasswordHash
from api.schemas.user import UserCreate, password



password_hash = PasswordHash.recommended()

hashed = password_hash.hash(password)

is_valid = password_hash.verify(password, hashed)