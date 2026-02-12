# app/services/export_index.py
import json

def export_inverted_index_to_json(engine, path="data/inverted_index.json"):
    inv = engine.index.index  # dict: term -> {doc_id: tf}
    # convertir les clés doc_id (int) en str pour JSON
    inv_serializable = {t: {str(d): tf for d, tf in postings.items()} for t, postings in inv.items()}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(inv_serializable, f, ensure_ascii=False)