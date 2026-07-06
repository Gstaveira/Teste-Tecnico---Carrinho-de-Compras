from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

#URL do banco no Docker
SQLALCHEMY_DATABASE_URL = "postgresql://admin:adminpassword@localhost:5432/shopping_cart"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()