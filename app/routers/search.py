# app/routers/search.py

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.search.search_engine import SearchEngine
from app.models import Book
from app.services.export_index import export_inverted_index_to_json
from app.services.persist_index import persist_inverted_index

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

@router.get("/index")
def get_inverted_index(
    term: str | None = Query(default=None, description="Terme exact"),
    prefix: str | None = Query(default=None, description="Filtre par préfixe"),
    limit: int = Query(default=100, ge=1, le=5000, description="Nombre de termes renvoyés"),
    offset: int = Query(default=0, ge=0, description="Décalage dans la liste des termes"),
    docs_limit: int = Query(default=50, ge=1, le=5000, description="Max documents par terme"),
    include_stats: bool = Query(default=True)
):
    """
    Retourne une portion de la table d'index inversé:
      term -> [{doc_id, tf}]  (tronqué à docs_limit)
    """
    if engine.index is None or engine.index.index is None:
        raise HTTPException(status_code=400, detail="Index not built yet. Call POST /search/build first.")

    inv = engine.index.index  # dict(term -> dict(doc_id -> tf))

    # 1) Filtrage de la liste des termes
    if term:
        terms = [term] if term in inv else []
    else:
        all_terms = inv.keys()
        if prefix:
            all_terms = [t for t in all_terms if t.startswith(prefix)]
        else:
            all_terms = list(all_terms)
        # tri alpha pour stabilité
        all_terms.sort()
        terms = all_terms[offset: offset + limit]

    # 2) Construction de la réponse
    results = []
    for t in terms:
        postings = inv.get(t, {})
        # on tronque la liste des docs pour éviter de renvoyer des payloads gigantesques
        # convertit en liste de dicts triée par doc_id (stabilité), puis limite
        docs = sorted(postings.items(), key=lambda x: x[0])[:docs_limit]
        results.append({
            "term": t,
            "df": len(postings),                 # document frequency
            "postings": [{"doc_id": d, "tf": tf} for d, tf in docs]
        })

    response = {"results": results}

    if include_stats:
        response["stats"] = {
            "vocab_size": len(engine.index.vocab),
            "documents_indexed": len(engine.index.doc_lengths),
            "returned_terms": len(terms),
            "offset": offset,
            "limit": limit,
        }

    return response


@router.post("/export-index")
def export_index():
    if engine.index is None:
        raise HTTPException(status_code=400, detail="Index not built")
    export_inverted_index_to_json(engine)
    return {"status": "exported"}


@router.get("/spell")
def spell(q: str):
    if engine.index is None:
        return {"error": "Index not built yet. Call /search/build first."}

    suggestion = engine.spell(q)
    return {
        "original": q,
        "suggestion": suggestion
    }


@router.post("/persist-index")
def persist_index(db: Session = Depends(get_db)):
    if engine.index is None:
        raise HTTPException(status_code=400, detail="Index non construit. Appelle /search/build d'abord.")

    persist_inverted_index(engine, db)
    return {"status": "Index inversé et table des index stockés dans MySQL"}

@router.post("/load-index")
def load_index(db: Session = Depends(get_db)):
    engine.load_from_db(db)
    return {"status": "index loaded from database"}