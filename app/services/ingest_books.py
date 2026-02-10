import os
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.crud import create_book
from app.schemas import BookCreate

BOOKS_FOLDER = "data/books"

def ingest_books(limit=1664, min_words=10000):
    db: Session = SessionLocal()

    files = sorted(os.listdir(BOOKS_FOLDER))[:limit]

    for f in files:
        path = os.path.join(BOOKS_FOLDER, f)
        with open(path, "r", encoding="utf-8") as file:
            content = file.read()

        wc = len(content.split())
        if wc < min_words:
            continue

        book = BookCreate(
            title=f.replace(".txt", ""),
            author="Unknown",
            content=content
        )

        create_book(db, book)

    db.close()

if __name__ == "__main__":
    ingest_books()