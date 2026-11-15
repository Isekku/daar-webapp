"""
Serveur API FastAPI pour le Moteur de Recherche DAAR.
Expose les fonctionnalités de recherche (KMP, RegEx Aho-Ullman),
classement (PageRank) et suggestions (Graphe de Jaccard).
"""

import time
import os
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.indexer.indexer import SearchEngineIndex, BOOKS_DIR
from backend.algorithms.regex_engine import RegExMatcher
from backend.algorithms.kmp import kmp_search, extract_snippets

app = FastAPI(
    title="DAAR Search Engine API",
    description="Moteur de recherche documentaire textuel pour bibliothèque (Projet DAAR)",
    version="1.0.0"
)

# Activer CORS pour permettre les requêtes depuis un smartphone ou un client tiers
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = SearchEngineIndex()

@app.on_event("startup")
def startup_event():
    print("Démarrage du moteur de recherche DAAR...")
    engine.load_or_build(force_rebuild=False)
    print("Moteur de recherche prêt à répondre aux requêtes !")

@app.get("/api/search")
def search(
    q: str = Query(..., description="Chaîne de recherche ou expression régulière"),
    mode: str = Query("keyword", pattern="^(keyword|regex)$", description="Mode de recherche: 'keyword' ou 'regex'"),
    scan_fulltext: bool = Query(False, description="Pour le mode regex: True pour scanner tout le texte (plus lent), False pour filtrer le vocabulaire"),
    alpha: float = Query(0.7, ge=0.0, le=1.0, description="Pondération TF-IDF vs PageRank (1.0 = pur TF-IDF, 0.0 = pur PageRank)"),
    limit: int = Query(20, ge=1, le=100, description="Nombre maximum de résultats")
):
    """
    Point d'entrée principal de recherche :
    - Mode keyword : recherche par mot-clé (KMP pour snippets + TF-IDF normalisé + PageRank).
    - Mode regex : recherche par automate fini Aho-Ullman / Thompson.
    """
    start_time = time.time()

    if mode == "keyword":
        results = engine.search_keyword(query=q, top_k=limit, alpha_rank=alpha)
    else:
        # Mode RegEx
        try:
            matcher = RegExMatcher(q)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Expression régulière invalide: {str(e)}")

        matched_doc_ids = set()

        if not scan_fulltext:
            # Mode rapide : test sur le vocabulaire de l'index inversé
            matched_words = []
            for word in engine.inverted_index.keys():
                if matcher.matches(word):
                    matched_words.append(word)

            doc_counts: Dict[str, int] = {}
            for w in matched_words:
                for doc_id, count in engine.inverted_index[w].items():
                    doc_counts[doc_id] = doc_counts.get(doc_id, 0) + count

            # Créer la liste des résultats classés par occurrences et PageRank
            raw_results = []
            for doc_id, count in doc_counts.items():
                meta = engine.docs_meta[doc_id]
                pr = engine.pagerank_scores.get(doc_id, 0.0)
                # Score combinant occurrences et PageRank
                score = alpha * min(count / 10.0, 1.0) + (1.0 - alpha) * pr
                raw_results.append({
                    "doc_id": doc_id,
                    "title": meta["title"],
                    "author": meta["author"],
                    "language": meta["language"],
                    "word_count": meta["word_count"],
                    "score": round(score, 4),
                    "occurrences": count,
                    "pagerank": round(pr, 4),
                    "matched_words": matched_words[:5],
                    "snippets": []
                })
            raw_results.sort(key=lambda x: x["score"], reverse=True)
            results = raw_results[:limit]
        else:
            # Mode Full-Text Scan : scanner chaque livre directement
            raw_results = []
            for meta in engine.metadata:
                doc_id = meta["id"]
                file_path = os.path.join(BOOKS_DIR, meta["file"])
                if os.path.exists(file_path):
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()
                    if matcher.search_in_text(content):
                        pr = engine.pagerank_scores.get(doc_id, 0.0)
                        raw_results.append({
                            "doc_id": doc_id,
                            "title": meta["title"],
                            "author": meta["author"],
                            "language": meta["language"],
                            "word_count": meta["word_count"],
                            "score": round(pr, 4),
                            "pagerank": round(pr, 4),
                            "snippets": []
                        })
                if len(raw_results) >= limit:
                    break
            results = raw_results

    elapsed_ms = round((time.time() - start_time) * 1000, 2)

    return {
        "query": q,
        "mode": mode,
        "scan_fulltext": scan_fulltext,
        "total_results": len(results),
        "execution_time_ms": elapsed_ms,
        "results": results
    }

@app.get("/api/suggestions/{doc_id}")
def get_suggestions(doc_id: str, limit: int = 5):
    """
    Retourne les livres suggérés à partir du graphe de Jaccard.
    """
    if doc_id not in engine.docs_meta:
        raise HTTPException(status_code=404, detail="Livre introuvable")

    suggestions = engine.get_suggestions(doc_id, limit=limit)
    return {
        "source_doc": engine.docs_meta[doc_id],
        "suggestions": suggestions
    }

@app.get("/api/books/{doc_id}")
def get_book(doc_id: str):
    """
    Retourne les métadonnées et un aperçu du texte du livre.
    """
    if doc_id not in engine.docs_meta:
        raise HTTPException(status_code=404, detail="Livre introuvable")

    meta = engine.docs_meta[doc_id]
    file_path = os.path.join(BOOKS_DIR, meta["file"])
    preview = ""
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            preview = f.read(15000)

    return {
        "metadata": meta,
        "pagerank": engine.pagerank_scores.get(doc_id, 0.0),
        "preview": preview,
        "neighbors": engine.jaccard_graph.get(doc_id, {})
    }

@app.get("/api/stats")
def get_stats():
    """
    Statistiques globales du corpus et de l'index pour le rapport et la démo.
    """
    top_pr = sorted(engine.pagerank_scores.items(), key=lambda x: x[1], reverse=True)[:5]
    top_pr_docs = [
        {"id": d_id, "score": score, "title": engine.docs_meta.get(d_id, {}).get("title", "")}
        for d_id, score in top_pr
    ]
    return {
        "total_books": len(engine.metadata),
        "total_unique_terms": len(engine.inverted_index),
        "average_word_count": int(sum(m["word_count"] for m in engine.metadata) / max(len(engine.metadata), 1)),
        "top_pagerank_books": top_pr_docs
    }

# Servir les fichiers statiques du Frontend
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "frontend")
if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

    @app.get("/")
    def serve_frontend():
        index_file = os.path.join(FRONTEND_DIR, "index.html")
        if os.path.exists(index_file):
            return FileResponse(index_file)
        return {"message": "Frontend en cours d'installation"}
