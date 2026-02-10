import numpy as np
from .inverted_index import tokenize
from .tfidf import TFIDF
from sqlalchemy.orm import Session
from app.models import Book

class SearchEngine:
    def __init__(self):
        self.index = None
        self.tfidf = None

    def build(self, db: Session):
        from .inverted_index import InvertedIndex

        idx = InvertedIndex()

        books = db.query(Book).all()
        for b in books:
            idx.add_document(b.id, b.content)

        self.index = idx
        self.tfidf = TFIDF(idx, len(books))
        self.matrix = self.tfidf.compute()

    def search(self, query: str, top_k=10):
        tokens = tokenize(query)
        qvec = self.tfidf.vectorize_query(tokens)

        sims = []
        M = self.matrix
        norms_docs = np.linalg.norm(M, axis=1)
        norm_q = np.linalg.norm(qvec)

        if norm_q == 0:
            return []

        cosine_scores = (M @ qvec) / (norms_docs * norm_q + 1e-10)
        ranked = np.argsort(-cosine_scores)

        results = []
        for r in ranked[:top_k]:
            score = float(cosine_scores[r])
            doc_id = self.tfidf.doc_ids[r]
            results.append((doc_id, score))
        return results