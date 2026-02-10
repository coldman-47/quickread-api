from sqlalchemy.orm import Session
from app import models, schemas

def create_book(db: Session, book: schemas.BookCreate):
    wc = len(book.content.split())

    db_book = models.Book(
        title=book.title,
        author=book.author,
        content=book.content,
        word_count=wc,
        summary=book.summary,
        subjects=book.subjects,
        download_count=book.download_count

    )
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

def list_books(db: Session, min_words: int = 0):
    return db.query(models.Book).filter(models.Book.word_count >= min_words).all()