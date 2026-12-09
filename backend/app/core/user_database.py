from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


DATABSE_URL = 'PostgreSQL:///./users.db'

engine = create_engine(DATABSE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocmmit=False, autoflush=False, bind=engine)