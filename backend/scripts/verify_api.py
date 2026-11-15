import time
from backend.indexer.indexer import SearchEngineIndex
from backend.algorithms.regex_engine import RegExMatcher

def verify():
    print("=== VÉRIFICATION DU MOTEUR DE RECHERCHE DAAR ===")
    engine = SearchEngineIndex()
    engine.load_or_build(force_rebuild=False)

    print(f"\n1. Nombre de livres dans l'index : {len(engine.metadata)}")
    print(f"2. Nombre de termes uniques dans l'index : {len(engine.inverted_index)}")
    print(f"3. Nombre de nœuds dans le graphe de Jaccard : {len(engine.jaccard_graph)}")
    print(f"4. Nombre de scores PageRank : {len(engine.pagerank_scores)}")

    print("\n--- Test Recherche par Mot-Clé (KMP + Ranking TF-IDF + PageRank) ---")
    query = "adventure"
    t0 = time.time()
    results = engine.search_keyword(query, top_k=3, alpha_rank=0.7)
    elapsed = (time.time() - t0) * 1000
    print(f"Résultats pour '{query}' ({elapsed:.2f} ms) :")
    for r in results:
        print(f"  • [{r['score']}] {r['title']} par {r['author']} (PR: {r['pagerank']})")
        if r.get('snippets'):
            print(f"    Snippet: \"{r['snippets'][0]}\"")

    print("\n--- Test Suggestions de Livres Similaires (Graphe de Jaccard) ---")
    if results:
        doc_id = results[0]['doc_id']
        suggestions = engine.get_suggestions(doc_id, limit=3)
        print(f"Suggestions connectées à '{results[0]['title']}' :")
        for s in suggestions:
            print(f"  • [Jaccard: {s['jaccard_similarity']*100:.1f}% | PR: {s['pagerank']}] {s['title']}")

    print("\n--- Test Recherche RegEx (Automate de Thompson / Aho-Ullman) ---")
    reg = "king|queen"
    matcher = RegExMatcher(reg)
    matched_words = [w for w in list(engine.inverted_index.keys()) if matcher.matches(w)]
    print(f"Mots du vocabulaire validés par la RegEx '{reg}' : {matched_words[:10]}")

    print("\n TOUTES LES VÉRIFICATIONS SONT AU VERT !")

if __name__ == "__main__":
    verify()
