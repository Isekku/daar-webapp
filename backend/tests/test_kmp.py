import pytest
from backend.algorithms.kmp import compute_pi, kmp_search, kmp_count, extract_snippets

def test_compute_pi():
    # Test classic textbook example
    assert compute_pi("ababaca") == [0, 0, 1, 2, 3, 0, 1]
    assert compute_pi("aaaa") == [0, 1, 2, 3]
    assert compute_pi("abcd") == [0, 0, 0, 0]
    assert compute_pi("") == []
    assert compute_pi("a") == [0]

def test_kmp_search_basic():
    text = "bacbababaabcbab"
    pattern = "ababaca"
    assert kmp_search(pattern, text) == []

    text2 = "abracadabra"
    assert kmp_search("abra", text2) == [0, 7]
    assert kmp_search("cad", text2) == [4]
    assert kmp_search("xyz", text2) == []

def test_kmp_case_insensitive():
    text = "Le Projet Gutenberg est fantastique. Gutenberg offre des livres."
    matches = kmp_search("gutenberg", text, case_sensitive=False)
    assert len(matches) == 2
    assert matches[0] == 10
    assert matches[1] == 37

def test_kmp_overlapping_matches():
    text = "aaaaa"
    pattern = "aaa"
    # Overlapping occurrences at 0, 1, 2
    assert kmp_search(pattern, text) == [0, 1, 2]
    assert kmp_count(pattern, text) == 3

def test_extract_snippets():
    text = "Once upon a time in a magical library, there was a book about algorithms. It was very popular."
    pattern = "algorithms"
    matches = kmp_search(pattern, text)
    snippets = extract_snippets(text, matches, len(pattern), context_chars=15)
    assert len(snippets) == 1
    assert "book about algorithms. It was" in snippets[0]
