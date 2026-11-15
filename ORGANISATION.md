# Projet DAAR 2 : Moteur de Recherche de Bibliothèque

**Binôme :**
- Sekou Cissé
- Marius Filaudeau

**Date limite de rendu :** Dimanche 22 Novembre 2026 à 23h59  
**Format du rendu :** Archive `daar-projet2-CISSE-FILAUDEAU.zip` (Taille max : 30 Mo sur Moodle)  
**Éléments à rendre :** Code source complet + Rapport PDF (10 à 15 pages max, 12 recommandées) + Vidéo pitch (5 min avec démo multi-appareils).

---

## 1. Barème et Coefficients de notation

* **Rapport écrit (40%)** :
  * Définition formelle des problèmes et structures de données (index inversé, NFA, graphe de Jaccard).
  * Analyse théorique approfondie des algorithmes (KMP, RegEx/Aho-Ullman, Graphe de Jaccard, Centralité PageRank).
  * Méthode de testbeds (1 664 livres Gutenberg, nettoyage en-têtes) et benchmarks de performance avec courbes et diagrammes.
  * Discussion sur la pertinence et conclusion.
* **Vidéo Pitch 5 min (30%)** :
  * Présentation des membres et objectifs (~1 min).
  * Architecture générale et choix techniques (~2 min).
  * **Démonstration en direct obligatoire** sur au moins 2 machines connectées en réseau (PC + Smartphone) (~2 min).
* **Réalisation technique (30%)** :
  * Respect des contraintes : $\ge 1 664$ livres de $\ge 10\,000$ mots, recherche mot-clé, recherche regex, ranking (Jaccard + PageRank), suggestions.

---

## 2. Statut d'avancement des Tâches

### ✅ Sekou Cissé (Partie Technique — 100% Terminée)
1. **Pipeline Data & Corpus** :
   - Extraction et nettoyage de **1 664 livres Gutenberg** de plus de 10 000 mots chacun (moyenne : 76 514 mots).
   - Fichiers textuels stockés dans `backend/data/books/` et métadonnées dans `backend/data/metadata.json`.
2. **Moteur d'indexation & Algorithmes DAAR** :
   - Index inversé : **407 366 termes uniques** indexés.
   - **KMP (Knuth-Morris-Pratt)** : fonction $\pi$ en $\Theta(m)$ et recherche en $\Theta(n)$ avec extraction automatique d'extraits textuels (*snippets*).
   - **RegEx (Aho-Ullman / Thompson)** : Shunting-Yard, NFA avec $\epsilon$-transitions, fermeture transitive et matching exact sur vocabulaire ou texte intégral.
   - **Graphe de Jaccard** : calcul des coefficients $J(A, B)$ et graphe d'adjacence pondéré.
   - **PageRank** : résolution par puissance itérée ($\alpha = 0.85$, tolérance $10^{-6}$).
   - **Ranking Hybride** : combinaison dynamique ajustable $\beta \cdot \text{TF-IDF} + (1 - \beta) \cdot \text{PageRank}$.
   - **Suggestions** : recommandation par voisinage direct dans le graphe de Jaccard.
3. **Serveur API (FastAPI) & Frontend Responsive** :
   - Serveur haute performance (`backend/api/main.py`) avec temps de réponse de **~5 à 7 ms**.
   - Interface Web/Mobile moderne (`frontend/index.html`) avec switch KMP/RegEx, curseur PageRank, liseuse modale et volet de suggestions.
   - Script de lancement réseau en une commande `./run.sh` avec détection automatique de l'IP Wi-Fi.
4. **Validation & Benchmarks** :
   - **17 tests unitaires automatisés** réussis (`pytest backend/tests/`).
   - Génération des graphiques haute définition pour le rapport dans `report/figures/` (`kmp_vs_naive.png`, `regex_perf.png`, `pagerank_convergence.png`).

---

### 🚀 Marius Filaudeau (Rapport Écrit & Préparation de la Vidéo)

Comme Sekou a entièrement terminé la partie technique, Marius prend en charge la rédaction du rapport et la préparation de la vidéo pitch (70% de la note finale) :

1. **Rédaction du Rapport (12 pages recommandées)** :
   - Suivre le guide complet détaillé dans [GUIDE_PROJET_ET_RAPPORT.md](file:///Users/isekku/Desktop/Semestre%203/DAAR/Projet/daar-webapp/GUIDE_PROJET_ET_RAPPORT.md).
   - Intégrer les définitions mathématiques, algorithmiques et les complexités fournies.
   - Insérer les 3 graphiques de performance déjà générés dans `report/figures/` et rédiger leur interprétation.
   - Structurer l'analyse fonctionnelle (use cases, wireframes de l'UI mobile/desktop, tableau comparatif des technologies).
2. **Préparation de la Vidéo Pitch (5 minutes chrono)** :
   - Préparer les diapositives de présentation (~5 à 7 slides).
   - Rédiger la trame et le script minuté de la vidéo.
   - Organiser la séquence de démo en direct avec Sekou (Sekou sur le Mac, Marius sur le smartphone connecté sur l'IP locale).

---

### 🤝 En commun (Dernière ligne droite)

1. **Tournage de la vidéo pitch (5 min)** : Enregistrement de la démo live avec les deux écrans connectés.
2. **Relecture finale du rapport** : Vérifier le respect strict des 12-15 pages (les pages 16+ ne sont pas lues).
3. **Packaging final** : Vérifier que l'archive `daar-projet2-CISSE-FILAUDEAU.zip` pèse moins de 30 Mo et déposer sur Moodle avant le dimanche 22 novembre 2026 à 23h59.
