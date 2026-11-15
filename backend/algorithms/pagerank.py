"""
Algorithme PageRank (Calcul de la Centralité de Graphe).
Cours DAAR - Moteur de recherche & Analyse de centralité.

Formule de la puissance itérée (Power Iteration) :
PR(u) = (1 - alpha) / N + alpha * SUM_{v ∈ In(u)} ( PR(v) * w(v, u) / OutDegree(v) )

où :
- N est le nombre total de nœuds
- alpha est le facteur d'amortissement (généralement 0.85)
- w(v, u) est le poids de l'arête (Jaccard)
- OutDegree(v) est la somme des poids sortants de v
"""

import numpy as np
from typing import Dict, List, Tuple

def compute_pagerank(graph: Dict[str, Dict[str, float]], alpha: float = 0.85, max_iter: int = 100, tol: float = 1e-6) -> Dict[str, float]:
    """
    Calcule le score PageRank pour chaque nœud du graphe par la méthode de la puissance itérée.

    :param graph: Liste d'adjacence {u: {v: poids, ...}}
    :param alpha: Facteur d'amortissement (damping factor, ex: 0.85)
    :param max_iter: Nombre maximal d'itérations
    :param tol: Tolérance de convergence (|PR_{t+1} - PR_t|_1 < tol)
    :return: Dictionnaire {doc_id: pagerank_score}
    """
    nodes = list(graph.keys())
    N = len(nodes)
    if N == 0:
        return {}
    if N == 1:
        return {nodes[0]: 1.0}

    node_to_idx = {node: i for i, node in enumerate(nodes)}

    # Construction de la matrice de transition stochastique M
    # M[j, i] est la probabilité de transition de node i vers node j
    M = np.zeros((N, N), dtype=np.float64)

    for u, neighbors in graph.items():
        i = node_to_idx[u]
        total_weight = sum(neighbors.values())
        if total_weight > 0:
            for v, weight in neighbors.items():
                j = node_to_idx[v]
                M[j, i] = weight / total_weight
        else:
            # Nœud sans voisin sortant (dangling node) : distribution uniforme
            M[:, i] = 1.0 / N

    # Initialisation uniforme du vecteur PageRank : p0 = [1/N, ..., 1/N]^T
    p = np.full(N, 1.0 / N, dtype=np.float64)
    teleport = np.full(N, (1.0 - alpha) / N, dtype=np.float64)

    # Itérations de la méthode de puissance
    for iteration in range(max_iter):
        p_next = alpha * np.dot(M, p) + teleport
        # Normalisation L1 pour parer aux dérives numériques
        p_next = p_next / np.sum(p_next)

        diff = np.sum(np.abs(p_next - p))
        p = p_next
        if diff < tol:
            break

    # Normalisation min-max ou [0, 1] pour une interprétation facile
    min_val, max_val = np.min(p), np.max(p)
    if max_val > min_val:
        p_scaled = (p - min_val) / (max_val - min_val)
    else:
        p_scaled = np.ones(N)

    return {nodes[i]: float(round(p_scaled[i], 6)) for i in range(N)}
