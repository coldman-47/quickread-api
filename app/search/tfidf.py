import math
import numpy as np

class TFIDF:
    def __init__(self, inverted_index, total_docs: int):
        self.index = inverted_index
        self.total_docs = total_docs
        self.vocab_list = list(inverted_index.vocab)
        self.word_to_id = {w: i for i, w in enumerate(self.vocab_list)}

        self.tfidf_matrix = None

    def compute(self):
        vocab_size = len(self.vocab_list)
        doc_ids = list(self.index.doc_lengths.keys())
        doc_count = len(doc_ids)

        M = np.zeros((doc_count, vocab_size))
        id_to_row = {doc_id: i for i, doc_id in enumerate(doc_ids)}

        for term, postings in self.index.index.items():
            col = self.word_to_id[term]
            df = len(postings)
            idf = math.log(self.total_docs / df)

            for doc_id, tf in postings.items():
                row = id_to_row[doc_id]
                M[row, col] = tf * idf

        self.tfidf_matrix = M
        self.doc_ids = doc_ids
        return M

    def vectorize_query(self, tokens):
        v = np.zeros(len(self.vocab_list))
        freq = {}
        for t in tokens:
            freq[t] = freq.get(t, 0) + 1

        for t, tf in freq.items():
            if t in self.word_to_id:
                col = self.word_to_id[t]
                df = len(self.index.get_documents(t))
                if df > 0:
                    idf = math.log(self.total_docs / df)
                    v[col] = tf * idf
        return v