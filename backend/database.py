from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "postgresql://postgres:8711@localhost:5432/career_guidance_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# from sqlalchemy.orm import configure_mappers
# import logging

# def validate_mappers():
#     try:
#         configure_mappers()
#         logging.info("SQLAlchemy mappers validated successfully.")
#     except Exception as e:
#         logging.error("SQLAlchemy mapper validation failed.")
#         raise
