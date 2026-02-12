# app/models_index.py
from sqlalchemy import Column, Integer, String, ForeignKey, BigInteger, Index
from sqlalchemy.orm import relationship
from app.database import Base

class IndexTerm(Base):
    __tablename__ = "index_terms"
    id = Column(Integer, primary_key=True)
    term = Column(String(255), unique=True, index=True, nullable=False)
    df = Column(Integer, nullable=False)

    postings = relationship("IndexPosting", back_populates="term_rel", cascade="all, delete-orphan")


class IndexPosting(Base):
    __tablename__ = "index_postings"
    id = Column(BigInteger, primary_key=True)
    term_id = Column(Integer, ForeignKey("index_terms.id", ondelete="CASCADE"), nullable=False, index=True)
    doc_id = Column(Integer, nullable=False, index=True)
    tf = Column(Integer, nullable=False)

    term_rel = relationship("IndexTerm", back_populates="postings")


# Index composite pour vitesse + unicité
Index("ix_postings_term_doc", IndexPosting.term_id, IndexPosting.doc_id, unique=True)