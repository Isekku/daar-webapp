"""
Algorithme Knuth-Morris-Pratt (KMP)
Cours DAAR - Recherche de motifs dans un texte.

Complexité :
- Prétraitement (calcul du tableau pi / fonction de préfixe) : O(m) où m = len(motif)
- Recherche dans le texte : O(n) où n = len(texte)
- Complexité temporelle totale : O(n + m)
- Espace mémoire auxiliaire : O(m)
"""

from typing import List, Tuple

def compute_pi(pattern: str) -> List[int]:
    """
    Calcule la table des préfixes (fonction pi ou LPS : Longest Prefix Suffix).
    pi[q] est la longueur du plus long préfixe propre de pattern[0..q]
    qui est également un suffixe de pattern[0..q].
    """
    m = len(pattern)
    if m == 0:
        return []
    
    pi = [0] * m
    k = 0  # longueur du préfixe courant
    
    for q in range(1, m):
        while k > 0 and pattern[k] != pattern[q]:
            k = pi[k - 1]
        if pattern[k] == pattern[q]:
            k += 1
        pi[q] = k
        
    return pi


def kmp_search(pattern: str, text: str, max_matches: int = None, case_sensitive: bool = False) -> List[int]:
    """
    Recherche toutes les occurrences de `pattern` dans `text`.
    Retourne la liste des indices de début de chaque occurrence dans `text`.
    
    :param pattern: Motif recherché
    :param text: Texte cible
    :param max_matches: Limite maximale d'occurrences à renvoyer (optionnel)
    :param case_sensitive: Sensibilité à la casse (par défaut False pour un moteur de recherche)
    :return: Liste des indices de départ
    """
    if not pattern or not text:
        return []
        
    pattern_proc = pattern if case_sensitive else pattern.lower()
    text_proc = text if case_sensitive else text.lower()
    
    m = len(pattern_proc)
    n = len(text_proc)
    
    if m > n:
        return []
        
    pi = compute_pi(pattern_proc)
    matches = []
    
    q = 0  # nombre de caractères du motif qui correspondent
    for i in range(n):
        while q > 0 and pattern_proc[q] != text_proc[i]:
            q = pi[q - 1]
        if pattern_proc[q] == text_proc[i]:
            q += 1
        if q == m:
            matches.append(i - m + 1)
            if max_matches and len(matches) >= max_matches:
                break
            q = pi[q - 1]
            
    return matches


def kmp_count(pattern: str, text: str, case_sensitive: bool = False) -> int:
    """
    Compte le nombre total d'occurrences de `pattern` dans `text`.
    """
    return len(kmp_search(pattern, text, max_matches=None, case_sensitive=case_sensitive))


def extract_snippets(text: str, match_indices: List[int], pattern_len: int, context_chars: int = 60, max_snippets: int = 3) -> List[str]:
    """
    Extrait des extraits de texte (snippets) autour des occurrences trouvées,
    avec ellipses (...) pour un affichage propre dans l'interface utilisateur.
    """
    snippets = []
    text_len = len(text)
    
    for idx in match_indices[:max_snippets]:
        start = max(0, idx - context_chars)
        end = min(text_len, idx + pattern_len + context_chars)
        
        snippet = text[start:end].replace("\r", " ").replace("\n", " ").strip()
        prefix = "..." if start > 0 else ""
        suffix = "..." if end < text_len else ""
        snippets.append(f"{prefix}{snippet}{suffix}")
        
    return snippets
