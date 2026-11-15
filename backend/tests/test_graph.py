import pytest
from backend.algorithms.jaccard import jaccard_similarity, tokenize_to_set, build_jaccard_graph
from backend.algorithms.pagerank import compute_pagerank

def test_jaccard_similarity():
    s1 = {"algorithm", "search", "graph", "tree"}
    s2 = {"algorithm", "search", "network", "matrix"}
    # intersection: {'algorithm', 'search'} (2)
    # union: 6
    sim = jaccard_similarity(s1, s2)
    assert abs(sim - (2.0 / 6.0)) < 1e-5

    assert jaccard_similarity(s1, s1) == 1.0
    assert jaccard_similarity(s1, set()) == 0.0

def test_tokenize_to_set():
    text = "The algorithm is fast. The algorithm is effective!"
    words = tokenize_to_set(text)
    assert "algorithm" in words
    assert "fast" in words
    assert "effective" in words
    assert "the" not in words # stopwords removed
    assert "is" not in words

def test_pagerank_computation():
    # Simple 3-node directed triangle graph
    graph = {
        "A": {"B": 1.0},
        "B": {"C": 1.0},
        "C": {"A": 1.0}
    }
    pr = compute_pagerank(graph)
    assert len(pr) == 3
    # Symmetric graph -> equal ranks
    assert abs(pr["A"] - pr["B"]) < 1e-4
    assert abs(pr["B"] - pr["C"]) < 1e-4

def test_pagerank_hub_and_spoke():
    # Node "Hub" referenced by all other nodes
    graph = {
        "A": {"Hub": 1.0},
        "B": {"Hub": 1.0},
        "C": {"Hub": 1.0},
        "Hub": {"A": 0.5, "B": 0.5}
    }
    pr = compute_pagerank(graph)
    # "Hub" must have highest PageRank
    assert pr["Hub"] > pr["A"]
    assert pr["Hub"] > pr["B"]
    assert pr["Hub"] > pr["C"]
