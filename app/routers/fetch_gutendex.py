import requests
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.crud import create_book
from app.schemas import BookCreate

router = APIRouter(prefix="/books", tags=["Gutendex Import"])

GUTENDEX_URL = "https://gutendex.com/books"
TARGET_BOOKS = 1664
MIN_WORDS = 10000


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def download_txt(formats: dict) -> str | None:
    """
    Récupère le texte brut depuis les formats disponibles.
    Gutendex suit la structure Project Gutenberg :
    prioriser 'text/plain; charset=utf-8'.
    """
    txt_url = None
    for mime, url in formats.items():
        if "text/plain" in mime:
            txt_url = url
            break

    if not txt_url:
        return None

    try:
        r = requests.get(txt_url, timeout=10)
        if r.status_code == 200:
            return r.text
    except:
        return None

    return None


@router.post("/fetch-gutendex")
def fetch_gutendex(db: Session = Depends(get_db)):
    count_imported = 0
    next_url = GUTENDEX_URL

    while next_url and count_imported < TARGET_BOOKS:
        print(f"Fetching: {next_url}")
        response = requests.get(next_url)
        data = response.json()

        for book in data["results"]:
            if count_imported >= TARGET_BOOKS:
                break

            title = book["title"]
            authors = ", ".join(a["name"] for a in book.get("authors", []))
            subjects = ", ".join(book.get("subjects", []))
            summaries = book.get("summaries", [])
            summary = " ".join(summaries) if summaries else None
            download_count = book.get("download_count", 0)
            
            formats = book.get("formats", {})  


            text = download_txt(formats)
            if not text:
                continue

            wc = len(text.split())
            if wc < MIN_WORDS:
                continue

            create_book(
                db,
                BookCreate(
                    title=title,
                    author=authors or "Unknown",
                    content=text,
                    subjects=subjects,
                    download_count=download_count,
                    summary=summary
                )
            )

            count_imported += 1
            print(f"Imported: {title} ({wc} words)")

        next_url = data.get("next")

    return {
        "imported": count_imported,
        "target": TARGET_BOOKS
    }