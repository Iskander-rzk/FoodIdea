from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .config import DATABASE_URL
import datetime


DATABSE_URL = 'postgresql: DATABASE_URL'

engine = create_engine(DATABSE_URL, connect_args={"check_same_thread": False})

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password = Column(String(100), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)
session = Session()

new_user = User(username="Sandy", email="sandy@gmail.com", password="cool-cola")
session.add(new_user)
session.commit()

all_users = session.query(User).all()

user = session.query(User).filter_by(username="Sandy").first()

session.close()