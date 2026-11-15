"""
Calcul de la similarité de Jaccard et construction du Graphe de Jaccard.
Cours DAAR.

Définitions :
- Soit S(A) l'ensemble des termes (ou k-shingles) caractéristiques du document A.
- Similarité de Jaccard : J(A, B) = |S(A) ∩ S(B)| / |S(A) ∪ S(B)|
- Distance de Jaccard : d_J(A, B) = 1 - J(A, B)

Graphe de Jaccard G = (V, E, W) :
- V : ensemble des documents (livres)
- E : arêtes reliant les paires (A, B) dont J(A, B) >= seuil (ou k plus proches voisins)
- W : poids de l'arête w(A, B) = J(A, B)
"""

import re
from typing import Set, Dict, List, Tuple
from collections import Counter

# Stopwords de base en anglais et français pour filtrer le bruit et garder le vocabulaire sémantique
STOPWORDS = {
    "the", "be", "to", "of", "and", "a", "in", "that", "have", "i", "it", "for", "not", "on", "with",
    "he", "as", "you", "do", "at", "this", "but", "his", "by", "from", "they", "we", "say", "her",
    "she", "or", "an", "will", "my", "one", "all", "would", "there", "their", "what", "so", "up",
    "out", "if", "about", "who", "get", "which", "go", "me", "when", "make", "can", "like", "time",
    "no", "just", "him", "know", "take", "people", "into", "year", "your", "good", "some", "could",
    "them", "see", "other", "than", "then", "now", "look", "only", "come", "its", "over", "think",
    "also", "back", "after", "use", "two", "how", "our", "work", "first", "well", "way", "even",
    "new", "want", "because", "any", "these", "give", "day", "most", "us", "is", "was", "are", "were",
    "de", "la", "le", "et", "les", "des", "en", "un", "une", "du", "que", "dans", "qui", "ce", "il",
    "a", "au", "par", "pour", "sur", "pas", "plus", "avec", "est", "sont", "ont", "elle", "se", "had",
    "been", "has", "said", "did", "were", "where", "much", "must", "many", "before", "might", "shall"
}

def tokenize_to_set(text: str, min_word_len: int = 4, max_features: int = 200) -> Set[str]:
    """
    Transforme un texte en ensemble de caractéristiques sémantiques (empreinte de document).
    On filtre les stopwords et on retient les termes les plus caractéristiques.
    """
    raw_words = re.findall(r"\b[a-zA-Zà-ÿÀ-Ý]{%d,}\b" % min_word_len, text.lower())
    filtered_words = [w for w in raw_words if w not in STOPWORDS]

    counts = Counter(filtered_words)
    # Sélectionner les mots les plus fréquents du livre
    top_words = {word for word, _ in counts.most_common(max_features)}
    return top_words


def jaccard_similarity(set_a: Set[str], set_b: Set[str]) -> float:
    """
    Calcule le coefficient de similarité de Jaccard entre deux ensembles.
    J(A, B) = |A ∩ B| / |A ∪ B|
    """
    if not set_a or not set_b:
        return 0.0
    
    intersection_size = len(set_a.intersection(set_b))
    if intersection_size == 0:
        return 0.0
        
    union_size = len(set_a) + len(set_b) - intersection_size
    return float(intersection_size) / float(union_size)


def build_jaccard_graph(docs_features: Dict[str, Set[str]], top_k_neighbors: int = 5, threshold: float = 0.03) -> Dict[str, Dict[str, float]]:
    """
    Construit le graphe de similarité de Jaccard optimisé sous forme de liste d'adjacence pondérée.
    Utilise un index inversé de termes pour ne comparer que les paires de livres partageant du vocabulaire.

    :param docs_features: Dictionnaire {doc_id: set_of_words}
    :param top_k_neighbors: Nombre max de voisins principaux par nœud
    :param threshold: Seuil minimal de similarité
    :return: Graphe {doc_u: {doc_v: weight, ...}}
    """
    doc_ids = list(docs_features.keys())
    graph: Dict[str, Dict[str, float]] = {doc_id: {} for doc_id in doc_ids}

    # Index inversé des features pour trouver les candidats instantanément : word -> list of doc_ids
    term_to_docs: Dict[str, List[str]] = {}
    for doc_id, words in docs_features.items():
        for w in words:
            if w not in term_to_docs:
                term_to_docs[w] = []
            term_to_docs[w].append(doc_id)

    # Calcul des similarités pour chaque document
    for doc_id, words_i in docs_features.items():
        # Identifier les candidats potentiels (qui partagent au moins un mot caractéristique)
        candidate_counts: Dict[str, int] = {}
        for w in words_i:
            for other_id in term_to_docs.get(w, []):
                if other_id != doc_id:
                    candidate_counts[other_id] = candidate_counts.get(other_id, 0) + 1

        scores = []
        len_i = len(words_i)
        for cand_id, intersection_size in candidate_counts.items():
            words_j = docs_features[cand_id]
            union_size = len_i + len(words_j) - intersection_size
            sim = float(intersection_size) / float(union_size)
            if sim >= threshold:
                scores.append((cand_id, sim))

        scores.sort(key=lambda x: x[1], reverse=True)
        for neighbor_id, weight in scores[:top_k_neighbors]:
            graph[doc_id][neighbor_id] = round(weight, 5)

    return graph
