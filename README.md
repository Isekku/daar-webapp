# GutenSearch — Moteur de Recherche de Bibliothèque (Projet DAAR 2)

Projet réalisé dans le cadre de l'UE **DAAR** (Développement d'Algorithmes et Applications Réparties) - Sorbonne Université.

**Auteurs (Binôme) :**
- **Sekou Cissé**
- **Marius Filaudeau**

---

## 1. Fonctionnalités et Algorithmes DAAR Implémentés

1. **Couche Data (Corpus Gutenberg)** :
   - Bibliothèque de **1 664 livres** sous format textuel net (en-têtes et métadonnées nettoyées).
   - Chaque livre contient strictement au moins **10 000 mots** (corpus total de plus de 100 millions de mots).
   - Index inversé contenant **407 366 termes uniques**.

2. **Recherche par mot-clé & Snippets (Algorithme KMP)** :
   - Implémentation "from-scratch" de l'algorithme **Knuth-Morris-Pratt** ($O(n+m)$).
   - Prétraitement de la table des préfixes $\pi$ (LPS).
   - Extraction dynamique et surlignage d'extraits textuels contextuels autour des occurrences.

3. **Recherche avancée par RegEx (Automate Aho-Ullman & Thompson)** :
   - Transformation infixe vers postfixe (algorithme Shunting-Yard).
   - Construction d'automates finis non-déterministes (NFA) avec $\epsilon$-transitions (méthode de Thompson).
   - Deux modes supportés :
     - **Mode Rapide** : filtrage de l'espace de vocabulaire de l'index inversé ($< 10$ ms).
     - **Mode Full-Text Scan** : balayage séquentiel du texte complet des documents (pour analyse de complexité et benchmarks).

4. **Classement et Centralité (Graphe de Jaccard & PageRank)** :
   - Construction du **graphe de Jaccard** basé sur la similarité sémantique :
     $$J(A, B) = \frac{|S(A) \cap S(B)|}{|S(A) \cup S(B)|}$$
   - Calcul de la centralité des livres par l'algorithme **PageRank** résolu par la méthode de la puissance itérée (damping factor $\alpha = 0.85$, tolérance $10^{-6}$).
   - Score de ranking hybride ajustable par l'utilisateur via curseur :
     $$\text{Score} = \beta \cdot \text{TF-IDF}_{\text{norm}} + (1 - \beta) \cdot \text{PageRank}_{\text{norm}}$$

5. **Système de Suggestions (Recommandation)** :
   - Exploration des voisins les plus proches dans le graphe de Jaccard pour suggérer des livres connexes.

6. **Application Web / Mobile Responsive** :
   - Interface moderne, rapide et optimisée pour smartphone et desktop.
   - Compatible avec la démonstration multi-machines en réseau local (ex: PC serveur + smartphone client).

---

## 2. Démarrage Rapide

### Prérequis
- Python 3.10+
- Environnement virtuel déjà configuré dans `.venv`

### Lancement de l'application
Exécutez simplement :
```bash
./run.sh
```

L'application affiche les adresses de connexion :
* **Sur cet ordinateur** : `http://localhost:8000`
* **Depuis votre smartphone ou un 2e ordinateur (même réseau Wi-Fi)** : `http://<VOTRE_IP_LOCALE>:8000`

---

## 3. Tests Unitaires et Validation

Pour exécuter la suite de tests automatisée (17 tests unitaires couvrant KMP, RegEx Thompson, Graphe de Jaccard et PageRank) :
```bash
.venv/bin/python -m pytest backend/tests/
```

---

## 4. Benchmarks et Graphiques pour le Rapport

Pour regénérer les graphiques haute résolution destinés au rapport (sauvegardés dans `report/figures/`) :
```bash
.venv/bin/python -m backend.scripts.benchmark
```
Les graphiques générés sont :
1. `report/figures/kmp_vs_naive.png` : Comparaison des temps d'exécution KMP vs Naïf en fonction de la taille du texte (avec moyennes et écarts-types).
2. `report/figures/regex_perf.png` : Comparaison des temps de recherche RegEx (Index vs Full-Text Scan).
3. `report/figures/pagerank_convergence.png` : Courbe de convergence de la puissance itérée PageRank ($||PR^{(t+1)} - PR^{(t)}||_1$).
