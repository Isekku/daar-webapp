import pytest
from backend.algorithms.regex_engine import RegExMatcher, regex_to_postfix

def test_regex_to_postfix():
    assert regex_to_postfix("ab") == "ab."
    assert regex_to_postfix("a|b") == "ab|"
    assert regex_to_postfix("a*b") == "a*b."
    assert regex_to_postfix("(a|b)*c") == "ab|*c."

def test_regex_literal_matching():
    matcher = RegExMatcher("bonjour")
    assert matcher.matches("bonjour") is True
    assert matcher.matches("bon") is False
    assert matcher.matches("bonjours") is False

def test_regex_alternation():
    matcher = RegExMatcher("chat|chien")
    assert matcher.matches("chat") is True
    assert matcher.matches("chien") is True
    assert matcher.matches("oiseau") is False

def test_regex_kleene_star():
    matcher = RegExMatcher("ab*c")
    assert matcher.matches("ac") is True
    assert matcher.matches("abc") is True
    assert matcher.matches("abbc") is True
    assert matcher.matches("abbbc") is True
    assert matcher.matches("adc") is False

def test_regex_plus_operator():
    matcher = RegExMatcher("ab+c")
    assert matcher.matches("ac") is False
    assert matcher.matches("abc") is True
    assert matcher.matches("abbc") is True

def test_regex_optional_operator():
    matcher = RegExMatcher("colou?r")
    assert matcher.matches("color") is True
    assert matcher.matches("colour") is True
    assert matcher.matches("colouur") is False

def test_regex_complex_expression():
    matcher = RegExMatcher("(daar|info)+2026")
    assert matcher.matches("daar2026") is True
    assert matcher.matches("infodaar2026") is True
    assert matcher.matches("2026") is False

def test_regex_search_in_text():
    matcher = RegExMatcher("algorithme?")
    text = "Le cours porte sur la recherche d'un algorithme rapide."
    assert matcher.search_in_text(text) is True
