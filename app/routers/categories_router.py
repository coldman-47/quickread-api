from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from collections import Counter

from app.database import SessionLocal
from app.models import Book

router = APIRouter(prefix="/categories", tags=["Categories"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/")
def list_categories(
    limit: int = Query(100, ge=1, le=10000),
    min_count: int = Query(1, ge=1, description="Seules les catégories avec au moins ce nombre de livres"),
    case_sensitive: bool = Query(False, description="Normalisation insensible à la casse si False"),
    trim_spaces: bool = Query(True, description="Supprimer les espaces autour des catégories"),
    db: Session = Depends(get_db)
):
    """
    Retourne la liste des catégories (subjects) ordonnées par nombre de livres (desc).
    Basé sur Book.subjects (CSV). Pas de migration nécessaire.

    Paramètres:
      - limit: nb max de catégories retournées
      - min_count: filtre minimal sur le nombre de livres
      - case_sensitive: False = 'Science' et 'science' sont fusionnés
      - trim_spaces: True = supprime espaces autour des labels
    """
    rows = db.query(Book.id, Book.subjects).filter(Book.subjects.isnot(None)).all()

    counter = Counter()
    label_map = {}  # pour conserver une forme "jolie" si on passe en insensible à la casse

    for _, csv in rows:
        if not csv:
            continue
        for raw in csv.split(","):
            label = raw
            if trim_spaces:
                label = label.strip()
            if not label:
                continue
            key = label if case_sensitive else label.lower()
            counter[key] += 1
            # garder la première casse rencontrée pour l'affichage
            label_map.setdefault(key, label)

    # filtrer par min_count
    items = [(k, c) for k, c in counter.items() if c >= min_count]
    # tri desc par count, puis alpha pour stabilité
    items.sort(key=lambda x: (-x[1], label_map[x[0]]))

    # limite
    items = items[:limit]

    # construire la réponse
    result = [{"category": label_map[k], "count": c} for k, c in items]
    return result