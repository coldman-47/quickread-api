# app/services/load_index.py
from sqlalchemy.orm import Session
from app.models_index import IndexTerm, IndexPosting
from app.search.inverted_index import InvertedIndex
from app.search.tfidf import TFIDF
from app.search.spellcheck import ngrams

class DBIndexLoader:

    @staticmethod
    def load(db: Session):
        """
        Recharge l’inverted index en RAM depuis MySQL.
        """
        # 1) Charger tous les termes
        terms = db.query(IndexTerm).all()

        # 2) Charger tous les postings
        postings = db.query(IndexPosting).all()

        # 3) Construire l’InvertedIndex
        idx = InvertedIndex(stopwords=set())  # stopwords déjà filtrés lors de l’indexation

        # remplir manuellement
        idx.index = {}           # term -> {doc_id: tf}
        idx.vocab = set()
        idx.doc_lengths = {}     # recalculé plus bas

        # préparer mapping term_id -> term_str
        term_map = {t.id: t.term for t in terms}
        idx.vocab = set(t.term for t in terms)

        # créer structure vide
        for t in idx.vocab:
            idx.index[t] = {}

        # remplir postings
        for p in postings:
            term = term_map[p.term_id]
            idx.index[term][p.doc_id] = p.tf

        # recalculer doc_lengths
        doc_lengths = {}
        for term, docs in idx.index.items():
            for doc_id, tf in docs.items():
                doc_lengths[doc_id] = doc_lengths.get(doc_id, 0) + tf
        idx.doc_lengths = doc_lengths

        return idx