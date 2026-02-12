# app/search/spellcheck.py
from typing import Set, Dict, List


# -----------------------------------------------------
# 1) Extraction des n-grammes (bigrams par défaut)
# -----------------------------------------------------
def ngrams(word: str, n: int = 2) -> Set[str]:
    """
    Retourne les n-grammes d’un mot.
    Exemple: "philosophy" -> {"ph","hi","il","lo","os","so","op","ph","hy"}
    """
    word = word.lower().replace("’", "'").strip()
    if len(word) < n:
        return {word}
    return {word[i:i+n] for i in range(len(word) - n + 1)}


# -----------------------------------------------------
# 2) Similarité de Jaccard
# -----------------------------------------------------
def jaccard_similarity(a: Set[str], b: Set[str]) -> float:
    if not a or not b:
        return 0.0
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else 0.0


# -----------------------------------------------------
# 3) Distance de Levenshtein (implémentation locale)
# -----------------------------------------------------
def levenshtein(a: str, b: str) -> int:
    """
    Distance d’édition classique (O(n*m)).
    """
    a, b = a.lower(), b.lower()

    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)

    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]

    for i in range(len(a) + 1):
        dp[i][0] = i
    for j in range(len(b) + 1):
        dp[0][j] = j

    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            cost = 0 if a[i-1] == b[j-1] else 1

            dp[i][j] = min(
                dp[i-1][j] + 1,    # suppression
                dp[i][j-1] + 1,    # insertion
                dp[i-1][j-1] + cost  # substitution
            )

    return dp[-1][-1]


# -----------------------------------------------------
# 4) Pré‑filtrage via Jaccard + index n‑grammes
# -----------------------------------------------------
def jaccard_candidates(word: str,
                       ngram_index: Dict[str, Set[str]],
                       top_k: int = 50) -> List[str]:
    """
    Retourne les meilleurs candidats basés sur la similarité Jaccard.
    """
    target = ngrams(word, 2)
    candidates = set()

    # Récupère tous les termes partageant au moins un bigramme
    for ng in target:
        if ng in ngram_index:
            candidates |= ngram_index[ng]

    if not candidates:
        return []

    scored = []
    for c in candidates:
        score = jaccard_similarity(target, ngrams(c, 2))
        if score > 0:
            scored.append((c, score))

    if not scored:
        return []

    scored.sort(key=lambda x: x[1], reverse=True)
    return [term for term, _ in scored[:top_k]]


# -----------------------------------------------------
# 5) Correction finale : Levenshtein sur les meilleurs candidats Jaccard
# -----------------------------------------------------
def best_correction(word: str,
                    vocab: Set[str],
                    ngram_index: Dict[str, Set[str]]) -> str | None:
    """
    Combine Jaccard (pré-filtrage) + Levenshtein (choix final).
    """
    if not vocab:
        return None

    # 1) Candidats Jaccard
    candidates = jaccard_candidates(word, ngram_index)
    if not candidates:
        return None

    # 2) Meilleure correction via Levenshtein
    best = min(candidates, key=lambda c: levenshtein(word, c))
    return best