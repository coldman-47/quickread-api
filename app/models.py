from sqlalchemy import Column, Integer, String, Text
from app.database import Base

class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), index=True, unique=True, nullable=False)
    author = Column(String(255), nullable=True)
    word_count = Column(Integer)
    content = Column(Text)  # texte complet
    summary = Column(Text, nullable=True)
    subjects = Column(Text, nullable=True)      # CSV ou JSON string
    download_count = Column(Integer, default=0)
    cover_image = Column(String(500), nullable=True)