# app/search/stopwords_en.py
# Articles
ARTICLES_EN = {
    "the", "a", "an"
}

# Auxiliaries: be / have / do (formes fréquentes + participes)
AUX_BE = {
    "be", "am", "is", "are", "was", "were", "being", "been",
    # contractions courantes
    "m", "s", "re"  # I'm, he's, we're -> tokens 'm','s','re' selon la tokenisation
}
AUX_HAVE = {
    "have", "has", "had", "having",
    # contractions
    "ve"  # I've, we've, they've -> 've'
}
AUX_DO = {
    "do", "does", "did", "doing",
}

# Modal auxiliaries
MODALS = {
    "can", "could", "may", "might", "must",
    "shall", "should", "will", "would"
}

STOPWORDS_EN = ARTICLES_EN | AUX_BE | AUX_HAVE | AUX_DO | MODALS