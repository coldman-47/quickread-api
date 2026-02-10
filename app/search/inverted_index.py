from collections import defaultdict
import re

TOKEN_PATTERN = re.compile(r"\b\w+\b", re.UNICODE)

def tokenize(text: str):
    return TOKEN_PATTERN.findall(text.lower())

class InvertedIndex:
    def __init__(self):
        self.index = defaultdict(dict)  # term → {doc_id: frequency}
        self.doc_lengths = {}  # doc_id → number of tokens
        self.vocab = set()

    def add_document(self, doc_id: int, text: str):
        tokens = tokenize(text)
        self.doc_lengths[doc_id] = len(tokens)

        freq = defaultdict(int)
        for tok in tokens:
            freq[tok] += 1

        for term, count in freq.items():
            self.index[term][doc_id] = count
            self.vocab.add(term)

    def get_documents(self, term: str):
        return self.index.get(term, {})