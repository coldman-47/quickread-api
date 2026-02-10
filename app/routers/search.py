from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.search.search_engine import SearchEngine
from app.models import Book

router = APIRouter(prefix="/search", tags=["Search Engine"])

engine = SearchEngine()
is_built = False

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/build")
def build_index(db: Session = Depends(get_db)):
    global is_built
    engine.build(db)
    is_built = True
    return {"status": "index built"}

@router.get("/")
def search(q: str, top_k: int = 10, db: Session = Depends(get_db)):
    if not is_built:
        engine.build(db)

    results = engine.search(q, top_k)

    output = []
    for doc_id, score in results:
        book = db.query(Book).filter(Book.id == doc_id).first()
        if book:
            output.append({
                "id": doc_id,
                "title": book.title,
                "author": book.author,
                "score": score
            })
    return output