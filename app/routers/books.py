from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import asc, desc
from app.database import SessionLocal
from app.models import Book
from app.schemas import BookResponse

router = APIRouter(prefix="/books", tags=["Books Advanced Search"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/", response_model=list[BookResponse])
def search_books(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=500),

    # tri
    sort_by: str = Query("id", regex="^(id|title|author|word_count|download_count)$"),
    order: str = Query("asc", regex="^(asc|desc)$"),

    # filtres optionnels
    title: str | None = None,
    author: str | None = None,
    min_words: int | None = None,
    subjects: str | None = None,

    db: Session = Depends(get_db),
):
    """
    Endpoint avancé : pagination + tri + filtres.
    """

    query = db.query(Book)

    # --------------------
    # Filtres
    # --------------------
    if title:
        query = query.filter(Book.title.ilike(f"%{title}%"))

    if author:
        query = query.filter(Book.author.ilike(f"%{author}%"))

    if min_words:
        query = query.filter(Book.word_count >= min_words)

    if subjects:
        query = query.filter(Book.subjects.ilike(f"%{subjects}%"))

    # --------------------
    # Tri dynamique
    # --------------------
    sort_column = getattr(Book, sort_by)
    if order == "asc":
        query = query.order_by(asc(sort_column))
    else:
        query = query.order_by(desc(sort_column))

    # --------------------
    # Pagination
    # --------------------
    offset = (page - 1) * size
    query = query.offset(offset).limit(size)

    result = query.all()
    return result

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import StreamingResponse
import httpx
from urllib.parse import urlparse

app = FastAPI()

# Optional: restrict allowed domains for security
ALLOWED_DOMAINS = {"http://localhost:4200"}

@router.get("/image-proxy")
async def image_proxy(url: str = Query(...)):
    parsed = urlparse(url)

    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=10.0)

        if response.status_code != 200:
            raise HTTPException(status_code=400, detail="Image fetch failed")

        content_type = response.headers.get("content-type", "image/jpeg")

        return StreamingResponse(
            iter([response.content]),
            media_type=content_type,
            headers={
                "Access-Control-Allow-Origin": "*",
                "Cache-Control": "public, max-age=86400"
            }
        )

    except Exception:
        raise HTTPException(status_code=500, detail="Error fetching image")
