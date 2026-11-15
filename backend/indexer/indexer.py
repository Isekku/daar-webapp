"""
Indexeur inversé et gestionnaire de corpus.
Permet d'indexer les 1664 livres textuels, de calculer les scores TF-IDF,
de générer le graphe de Jaccard et de calculer les scores PageRank.
"""

import os
import json
import math
import re
from typing import Dict, List, Set, Tuple, Any

from backend.algorithms.jaccard import tokenize_to_set, jaccard_similarity, build_jaccard_graph
from backend.algorithms.pagerank import compute_pagerank
from backend.algorithms.kmp import kmp_search, extract_snippets

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
BOOKS_DIR = os.path.join(DATA_DIR, "books")
METADATA_FILE = os.path.join(DATA_DIR, "metadata.json")
INDEX_CACHE_FILE = os.path.join(DATA_DIR, "inverted_index.json")
GRAPH_CACHE_FILE = os.path.join(DATA_DIR, "jaccard_graph.json")
PAGERANK_CACHE_FILE = os.path.join(DATA_DIR, "pagerank.json")

class SearchEngineIndex:
    def __init__(self):
        self.metadata: List[Dict[str, Any]] = []
        self.docs_meta: Dict[str, Dict[str, Any]] = {}
        # inverted_index: word -> {doc_id: term_frequency}
        self.inverted_index: Dict[str, Dict[str, int]] = {}
        # doc_lengths: doc_id -> total_word_count
        self.doc_lengths: Dict[str, int] = {}
        # jaccard_graph: doc_id -> {neighbor_id: similarity}
        self.jaccard_graph: Dict[str, Dict[str, float]] = {}
        # pagerank_scores: doc_id -> score in [0, 1]
        self.pagerank_scores: Dict[str, float] = {}
        
    def load_or_build(self, force_rebuild: bool = False):
        """
        Charge l'index et le graphe depuis le cache disque s'ils existent,
        sinon les construit à partir des fichiers textes.
        """
        if not os.path.exists(METADATA_FILE):
            raise FileNotFoundError(f"Fichier de métadonnées introuvable: {METADATA_FILE}. Lancez prepare_dataset.py d'abord.")

        with open(METADATA_FILE, "r", encoding="utf-8") as f:
            self.metadata = json.load(f)
            self.docs_meta = {doc["id"]: doc for doc in self.metadata}

        if (not force_rebuild and 
            os.path.exists(INDEX_CACHE_FILE) and 
            os.path.exists(GRAPH_CACHE_FILE) and 
            os.path.exists(PAGERANK_CACHE_FILE)):
            print("Chargement des caches existants (index inversé, graphe, PageRank)...")
            with open(INDEX_CACHE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.inverted_index = data["index"]
                self.doc_lengths = data["doc_lengths"]
            with open(GRAPH_CACHE_FILE, "r", encoding="utf-8") as f:
                self.jaccard_graph = json.load(f)
            with open(PAGERANK_CACHE_FILE, "r", encoding="utf-8") as f:
                self.pagerank_scores = json.load(f)
            print(f"Caches chargés avec succès ({len(self.metadata)} livres, {len(self.inverted_index)} termes uniques) !")
        else:
            self.build_all()

    def build_all(self):
        """
        Construit l'index inversé, le graphe de Jaccard et le PageRank.
        """
        # Si l'index inversé existe déjà sur disque, le charger pour gagner du temps
        if os.path.exists(INDEX_CACHE_FILE):
            print("Chargement de l'index inversé existant depuis le disque...")
            with open(INDEX_CACHE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.inverted_index = data["index"]
                self.doc_lengths = data["doc_lengths"]
            print(f"Index inversé chargé ({len(self.inverted_index)} termes).")
        else:
            print(f"Construction de l'index inversé sur {len(self.metadata)} livres...")
            for i, meta in enumerate(self.metadata):
                doc_id = meta["id"]
                file_path = os.path.join(BOOKS_DIR, meta["file"])
                if not os.path.exists(file_path):
                    continue
                    
                with open(file_path, "r", encoding="utf-8") as f:
                    text = f.read()

                tokens = re.findall(r"\b[a-zA-Zà-ÿÀ-Ý0-9]{2,}\b", text.lower())
                self.doc_lengths[doc_id] = len(tokens)

                term_freqs: Dict[str, int] = {}
                for t in tokens:
                    term_freqs[t] = term_freqs.get(t, 0) + 1

                for t, count in term_freqs.items():
                    if t not in self.inverted_index:
                        self.inverted_index[t] = {}
                    self.inverted_index[t][doc_id] = count

                if (i + 1) % 200 == 0 or (i + 1) == len(self.metadata):
                    print(f"Indexé {i + 1}/{len(self.metadata)} livres...")

            with open(INDEX_CACHE_FILE, "w", encoding="utf-8") as f:
                json.dump({"index": self.inverted_index, "doc_lengths": self.doc_lengths}, f)
            print("Index inversé sauvegardé.")

        # Extraction des features de chaque livre pour le graphe de Jaccard
        print("Extraction des caractéristiques pour le graphe de Jaccard...")
        docs_features: Dict[str, Set[str]] = {}
        for i, meta in enumerate(self.metadata):
            doc_id = meta["id"]
            file_path = os.path.join(BOOKS_DIR, meta["file"])
            if os.path.exists(file_path):
                with open(file_path, "r", encoding="utf-8") as f:
                    text = f.read(100000) # Lire les 100k premiers caractères
                docs_features[doc_id] = tokenize_to_set(text, min_word_len=4, max_features=150)

        # Construction du graphe de Jaccard optimisé
        print("Construction du graphe de Jaccard optimisé...")
        self.jaccard_graph = build_jaccard_graph(docs_features, top_k_neighbors=6, threshold=0.03)
        with open(GRAPH_CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(self.jaccard_graph, f)
        print("Graphe de Jaccard sauvegardé.")

        # Calcul du PageRank
        print("Calcul des scores PageRank...")
        self.pagerank_scores = compute_pagerank(self.jaccard_graph, alpha=0.85)
        with open(PAGERANK_CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(self.pagerank_scores, f)
        print("PageRank calculé et sauvegardé.")

    def search_keyword(self, query: str, top_k: int = 20, alpha_rank: float = 0.7) -> List[Dict[str, Any]]:
        """
        Recherche par mot-clé avec KMP pour les extraits et classement combiné TF-IDF + PageRank.
        Score = alpha_rank * TF_IDF + (1 - alpha_rank) * PageRank
        """
        terms = re.findall(r"\b[a-zA-Zà-ÿÀ-Ý0-9]{2,}\b", query.lower())
        if not terms:
            return []

        N = len(self.docs_meta)
        doc_scores: Dict[str, float] = {}
        matched_terms_per_doc: Dict[str, Set[str]] = {}

        for term in terms:
            postings = self.inverted_index.get(term, {})
            df = len(postings)
            if df == 0:
                continue
            idf = math.log((N + 1) / (df + 0.5)) + 1.0

            for doc_id, tf in postings.items():
                doc_len = self.doc_lengths.get(doc_id, 1000)
                tf_norm = tf / (doc_len + 100)
                score = tf_norm * idf
                doc_scores[doc_id] = doc_scores.get(doc_id, 0.0) + score
                if doc_id not in matched_terms_per_doc:
                    matched_terms_per_doc[doc_id] = set()
                matched_terms_per_doc[doc_id].add(term)

        if not doc_scores:
            return []

        max_tfidf = max(doc_scores.values()) if doc_scores else 1.0
        
        ranked_results = []
        for doc_id, tfidf_raw in doc_scores.items():
            tfidf_scaled = tfidf_raw / max_tfidf if max_tfidf > 0 else 0
            pr_score = self.pagerank_scores.get(doc_id, 0.0)
            
            final_score = alpha_rank * tfidf_scaled + (1.0 - alpha_rank) * pr_score

            meta = self.docs_meta[doc_id]
            ranked_results.append({
                "doc_id": doc_id,
                "title": meta["title"],
                "author": meta["author"],
                "language": meta["language"],
                "word_count": meta["word_count"],
                "score": round(final_score, 4),
                "tfidf_score": round(tfidf_scaled, 4),
                "pagerank": round(pr_score, 4),
                "matched_terms": list(matched_terms_per_doc.get(doc_id, []))
            })

        ranked_results.sort(key=lambda x: x["score"], reverse=True)
        top_results = ranked_results[:top_k]

        # Utilisation de KMP pour extraire les extraits textuels en direct
        first_term = terms[0]
        for item in top_results:
            file_path = os.path.join(BOOKS_DIR, f"{item['doc_id']}.txt")
            if os.path.exists(file_path):
                with open(file_path, "r", encoding="utf-8") as f:
                    text_content = f.read(50000)
                matches = kmp_search(first_term, text_content, max_matches=2)
                snippets = extract_snippets(text_content, matches, len(first_term), context_chars=60)
                item["snippets"] = snippets
            else:
                item["snippets"] = []

        return top_results

    def get_suggestions(self, doc_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Retourne les livres suggérés (voisins directs dans le graphe de Jaccard).
        """
        neighbors = self.jaccard_graph.get(doc_id, {})
        sorted_neighbors = sorted(neighbors.items(), key=lambda x: x[1], reverse=True)
        
        suggestions = []
        for n_id, sim in sorted_neighbors[:limit]:
            meta = self.docs_meta.get(n_id)
            if meta:
                suggestions.append({
                    "doc_id": n_id,
                    "title": meta["title"],
                    "author": meta["author"],
                    "jaccard_similarity": sim,
                    "pagerank": self.pagerank_scores.get(n_id, 0.0)
                })
        return suggestions
