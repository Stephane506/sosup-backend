import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base
from typing import Annotated
from fastapi import Depends

# 🔐 ON INITIALISE LE SECURITE ICI POUR EVITER LES ERREURS CIRCULAIRES
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

# Votre configuration initiale (ne change pas)
DATABASE_URI = os.getenv(
    "DATABASE_URL", 
    "postgresql://postgres:stephane%402001@localhost:5432/sosup_preprod"
)

# DEFINITION DE ENGINE
engine = create_engine(DATABASE_URI)

# DEFINITION DE LA SESSION
SessionLocal = sessionmaker(
    autoflush=False,
    autocommit=False,
    bind=engine
)

# DECLARATION DE LA BASE
Base = declarative_base()

# DECLARATION DE LA FONCTION D'ACCÈS
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# DECLARATION DE LA DEPENDANCE
db_dependency = Annotated[Session, Depends(get_db)]
