# app/services/persist_index.py
from sqlalchemy.orm import Session
from app.models_index import IndexTerm, IndexPosting

def persist_inverted_index(engine, db: Session):
    inv = engine.index.index        # dict(term -> {doc_id: tf})
    vocab = engine.index.vocab      # set de mots

    # Effacer l’index existant
    db.query(IndexPosting).delete()
    db.query(IndexTerm).delete()
    db.commit()

    # Insert des termes
    term_objects = [
        IndexTerm(term=t, df=len(inv.get(t, {})))
        for t in vocab
    ]
    db.bulk_save_objects(term_objects)
    db.commit()

    # Reload pour avoir les IDs
    term_map = {t.term: t.id for t in db.query(IndexTerm).all()}

    # Insert des postings
    postings = []
    for term, docs in inv.items():
        tid = term_map[term]
        for doc_id, tf in docs.items():
            postings.append(
                IndexPosting(term_id=tid, doc_id=doc_id, tf=tf)
            )

        # flush tous les 100k pour RAM
        if len(postings) > 100_000:
            db.bulk_save_objects(postings)
            db.commit()
            postings = []

    if postings:
        db.bulk_save_objects(postings)
        db.commit()