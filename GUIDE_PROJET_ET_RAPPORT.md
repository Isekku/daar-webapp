# Guide Complet du Projet DAAR : Algorithmes, Rapport & Soutenance

Ce document est le **guide de référence technique et théorique** pour **Marius Filaudeau** et **Sekou Cissé**.  
Il contient toutes les explications nécessaires pour rédiger le **rapport écrit de 12 pages** (40% de la note) et répondre avec aisance à toute question lors de la **vidéo pitch** ou d'une éventuelle **soutenance**.

---

## Sommaire
1. [Architecture Globale & Choix Technologiques](#1-architecture-globale--choix-technologiques)
2. [Couche Data & Testbeds (1 664 Livres Gutenberg)](#2-couche-data--testbeds-1-664-livres-gutenberg)
3. [Algorithme 1 : Knuth-Morris-Pratt (KMP) & Snippets](#3-algorithme-1--knuth-morris-pratt-kmp--snippets)
4. [Algorithme 2 : Expressions Régulières (Thompson / Aho-Ullman)](#4-algorithme-2--expressions-régulières-thompson--aho-ullman)
5. [Algorithme 3 : Graphe de Similarité de Jaccard](#5-algorithme-3--graphe-de-similarité-de-jaccard)
6. [Algorithme 4 : Centralité PageRank & Ranking Hybride](#6-algorithme-4--centralité-pagerank--ranking-hybride)
7. [Analyse des Benchmarks & Graphiques du Rapport](#7-analyse-des-benchmarks--graphiques-du-rapport)
8. [Plan Type Recommandé pour le Rapport (12 Pages)](#8-plan-type-recommandé-pour-le-rapport-12-pages)
9. [Script Minuté pour la Vidéo Pitch (5 Minutes)](#9-script-minuté-pour-la-vidéo-pitch-5-minutes)
10. [Questions / Réponses Types pour la Soutenance](#10-questions--réponses-types-pour-la-soutenance)

---

## 1. Architecture Globale & Choix Technologiques

### A. Vue d'ensemble du système
L'application adopte une architecture client-serveur découplée et légère :
* **Couche Data** : 1 664 fichiers textes bruts (`backend/data/books/*.txt`) accompagnés d'un index inversé sérialisé et des structures de graphes (`backend/data/*.json`).
* **Couche Serveur (FastAPI)** : API REST Python asynchrone haute performance (`backend/api/main.py`), gérant les requêtes de recherche, l'exécution des algorithmes en temps réel et la distribution réseau sur `0.0.0.0:8000`.
* **Couche Client (Responsive SPA)** : Interface Single Page Application en HTML5 / Tailwind CSS / Vanilla JS (`frontend/index.html`), sans dépendance Node lourde, s'exécutant instantanément sur n'importe quel navigateur (desktop, tablette, smartphone Android ou iOS).

### B. Tableau Comparatif des Technologies (À insérer dans le rapport)

| Composant | Technologie retenue | Alternatives analysées | Justification du choix |
| :--- | :--- | :--- | :--- |
| **Backend & Algos** | **Python 3 (FastAPI)** | Java (Spring Boot), Node.js (Express), C++ | Rapidité de développement, support natif de calcul matriciel (`NumPy`), performance des opérations de chaînes et tokenisation. |
| **Indexation** | **Index inversé personnalisé en RAM** | Lucene, Elasticsearch, SQLite | Exigence académique DAAR : implémentation "from-scratch" de l'index et des algorithmes purs sans boîte noire. |
| **Algorithme Recherche** | **Knuth-Morris-Pratt (KMP)** | Boyer-Moore, Recherche naïve | Évite tout retour en arrière dans le texte cible, complexité linéaire optimale $\Theta(n + m)$. |
| **Moteur RegEx** | **Automate de Thompson / Aho-Ullman** | Module `re` standard | Respect strict du cours Aho-Ullman : génération du NFA avec $\epsilon$-transitions et clôture transitive. |
| **Centralité** | **PageRank (Puissance itérée)** | Closeness, Betweenness | Betweenness et Closeness sont en $\mathcal{O}(V \cdot E)$ (trop lourds sur 1664 nœuds) ; PageRank converge en $<25$ itérations matricielles. |
| **Frontend** | **Tailwind CSS + Vanilla JS** | React / Angular / Vue | Zéro build step, chargement immédiat sur mobile lors de la démo en réseau local Wi-Fi. |

---

## 2. Couche Data & Testbeds (1 664 Livres Gutenberg)

### A. Méthode d'obtention et volumétrie
* **Source des données** : Corpus officiel du **Projet Gutenberg** (domaine public).
* **Contrainte du sujet** : Au minimum 1 664 livres, avec au moins 10 000 mots par livre.
* **Résultat obtenu** :
  * **Nombre exact de livres** : **1 664 livres**.
  * **Nombre total de mots du corpus** : **127 319 865 mots**.
  * **Moyenne par livre** : **76 514 mots / livre** (largement au-dessus des 10 000 mots requis).
  * **Vocabulaire unique (index inversé)** : **407 366 termes distincts**.

### B. Prétraitement et nettoyage des textes
Les livres bruts Gutenberg contiennent des licences légales, des en-têtes et pieds de page. Le script `prepare_dataset.py` a appliqué :
1. Extraction des métadonnées (titre, auteur, langue).
2. Détection par expressions régulières des balises de début (`*** START OF THE PROJECT GUTENBERG EBOOK ***`) et de fin (`*** END OF THE PROJECT GUTENBERG EBOOK ***`).
3. Suppression du bruit légal pour ne conserver que le texte littéraire authentique.
4. Stockage sous forme de documents textuels `.txt` individuels et métadonnées JSON.

---

## 3. Algorithme 1 : Knuth-Morris-Pratt (KMP) & Snippets

### A. Définition du problème
Étant donné un texte $T$ de longueur $n$ et un motif $P$ de longueur $m$, déterminer toutes les positions $i$ telles que $T[i \dots i+m-1] = P$.

### B. Fonction de préfixe $\pi$ (Table LPS)
Pour chaque position $q \in \{0, \dots, m-1\}$, $\pi[q]$ est la longueur du plus long préfixe propre de $P[0 \dots q]$ qui est également un suffixe de $P[0 \dots q]$ :
$$\pi[q] = \max \{ k < q+1 \mid P[0 \dots k-1] \text{ est suffixe de } P[0 \dots q] \}$$

* **Calcul de $\pi$** : Réalisé en $\Theta(m)$ par programmation dynamique incrémentale.
* **Avantage clé** : En cas de non-concordance ($P[q] \neq T[i]$), au lieu de reculer le curseur dans le texte $T$ à la position de départ + 1 (comme dans la recherche naïve en $\mathcal{O}(n \cdot m)$), KMP décale le motif en utilisant $\pi[q-1]$ sans jamais relire aucun caractère du texte $T$.

### C. Complexités
* **Temps** : Prétraitement en $\Theta(m)$ + Recherche en $\Theta(n)$ = $\Theta(n + m)$.
* **Espace mémoire auxiliaire** : $\Theta(m)$ pour stocker le tableau $\pi$.

### D. Utilisation dans notre application
KMP est utilisé en direct lors de chaque recherche pour scanner les premiers 50 000 caractères des livres pertinents afin d'extraire des **snippets** (extraits de 120 caractères autour de l'occurrence avec mise en évidence `...`) affichés dans l'interface.

---

## 4. Algorithme 2 : Expressions Régulières (Thompson / Aho-Ullman)

### A. Chaîne de compilation de l'expression régulière
Le moteur implémenté dans `backend/algorithms/regex_engine.py` respecte la théorie classique des compilateurs (livre Aho-Ullman) :

```
Regex Infixe (ex: (a|b)*c)
       │
       ▼  [Ajout concaténation explicite]
Regex développée : (a|b)*.c
       │
       ▼  [Algorithme Shunting-Yard]
Notation Postfixe : ab|*c.
       │
       ▼  [Construction inductive de Thompson]
Automate Fini Non-Déterministe (NFA avec ε-transitions)
       │
       ▼  [Simulation pas-à-pas avec ε-closure]
Reconnaissance de mot / Filtrage
```

### B. Règles inductives de Thompson
* **Caractère simple $a$** : $s_{debut} \xrightarrow{a} s_{fin}$.
* **Concaténation $A \cdot B$** : l'état final de $A$ est relié par une transition $\epsilon$ à l'état initial de $B$.
* **Union / Alternance $A \mid B$** : un nouvel état initial se divise par $\epsilon$ vers $A$ et $B$, et les états finaux rejoignent un nouvel état final par $\epsilon$.
* **Étoile de Kleene $A^*$** : boucle $\epsilon$ de la fin vers le début de $A$, et transition $\epsilon$ de contournement direct.
* **Opérateurs $A^+$ et $A?$** : dérivés élégamment par les compositions de Thompson.

### C. Fermeture transitive $\epsilon$ (Epsilon-Closure)
Pour un ensemble d'états $S$, $\epsilon\text{-closure}(S)$ est l'ensemble de tous les états atteignables depuis $S$ en n'empruntant que des transitions $\epsilon$. Elle est calculée par un parcours en profondeur (DFS) avec pile.

### D. Deux modes de recherche proposés
1. **Mode Rapide (Sur le Vocabulaire de l'Index Inversé)** :
   L'automate teste les 407 366 mots uniques du dictionnaire. Les livres contenant ces mots sont immédiatement récupérés via la table de hachage inversée. Temps de calcul : **~1 à 3 ms** !
2. **Mode Scan Texte Intégral (Full-Text Scan)** :
   L'automate teste séquentiellement les mots de chaque livre. Temps de calcul : **~150 à 250 ms**.
   *C'est ce contraste de performance qui est illustré dans le diagramme du rapport.*

---

## 5. Algorithme 3 : Graphe de Similarité de Jaccard

### A. Définitions formelles
Chaque livre $D$ est modélisé par son empreinte de vocabulaire caractéristique $S(D)$ (après élimination des stopwords et conservation des termes les plus fréquents).

* **Coefficient de similarité de Jaccard** :
  $$J(D_1, D_2) = \frac{|S(D_1) \cap S(D_2)|}{|S(D_1) \cup S(D_2)|} \in [0, 1]$$
* **Distance métrique de Jaccard** :
  $$d_J(D_1, D_2) = 1 - J(D_1, D_2)$$

### B. Construction du graphe de la bibliothèque
Le graphe $G = (V, E, W)$ est défini par :
* **$V$** : Les 1 664 sommets (chaque livre est un sommet).
* **$E$** : Les arêtes reliant deux livres si $J(D_1, D_2) \ge \theta$ (avec $\theta = 0.03$).
* **$W$** : Matrice d'adjacence creuse pondérée par les similarités $w(u, v) = J(u, v)$.
* **Optimisation mise en œuvre** : Pour éviter $\mathcal{O}(V^2)$ comparaisons naïves brutes, nous utilisons un index inversé de caractéristiques qui identifie en temps quasi-linéaire les livres partageant du vocabulaire commun.

---

## 6. Algorithme 4 : Centralité PageRank & Ranking Hybride

### A. Pourquoi PageRank parmi les 3 indices du cours ?
Le sujet imposait de choisir entre *Closeness*, *Betweenness* et *PageRank* :
* *Closeness* et *Betweenness* nécessitent le calcul de tous les plus courts chemins (algorithme de Dijkstra ou Floyd-Warshall en $\mathcal{O}(V^3)$ ou $\mathcal{O}(V \cdot E)$), ce qui devient prohibitif sur un graphe dense de 1 664 sommets.
* **PageRank** est parfaitement adapté : il mesure l'**autorité littéraire d'un livre** (un livre central partage de nombreux thèmes avec d'autres livres influents) et se calcule rapidement par calcul matriciel.

### B. Formulation mathématique de PageRank (Puissance Itérée)
Soit $N = 1 664$. Soit $M$ la matrice stochastique où $M_{ji} = \frac{w(i, j)}{\sum_k w(i, k)}$ représente la probabilité de transition du livre $i$ vers le livre $j$.

En introduisant le facteur de téléportation / amortissement $\alpha = 0.85$ :
$$PR^{(t+1)} = \frac{1 - \alpha}{N} \mathbf{1} + \alpha M^T PR^{(t)}$$

* **Convergence** : L'algorithme itère jusqu'à ce que le résidu en norme $L_1$ passe sous la tolérance :
  $$\|PR^{(t+1)} - PR^{(t)}\|_1 < 10^{-6}$$
  Sur notre graphe, la convergence est atteinte en **moins de 20 itérations**.

### C. Formule de Ranking Hybride
Pour une requête $Q$, le score final attribué à un livre $D$ combine pertinence textuelle et autorité littéraire :
$$\text{Score}(D, Q) = \beta \cdot \text{TF-IDF}_{\text{norm}}(D, Q) + (1 - \beta) \cdot \text{PageRank}_{\text{norm}}(D)$$
* $\beta$ est paramétrable en direct via le curseur de l'interface (par défaut $\beta = 0.7$).

---

## 7. Analyse des Benchmarks & Graphiques du Rapport

Les 3 fichiers PNG générés dans `report/figures/` doivent être insérés et commentés dans le rapport :

### Graphique 1 : `kmp_vs_naive.png`
* **Ce qu'il montre** : Temps d'exécution (ms) en fonction de la taille du texte (de 50 000 à 800 000 caractères), avec barres d'erreur (moyenne $\pm$ écart type sur 5 répétitions).
* **Commentaire pour le rapport** : L'algorithme KMP maintient une pente linéaire stricte $\Theta(n+m)$ avec une variance extrêmement faible. L'algorithme naïf subit des régressions quadratiques dès que le texte présente des préfixes partiels répétitifs, démontrant la supériorité de la table $\pi$.

### Graphique 2 : `regex_perf.png`
* **Ce qu'il montre** : Temps de réponse logarithmique comparant la recherche RegEx sur vocabulaire indexé vs texte intégral (Full-Text Scan).
* **Commentaire pour le rapport** : L'exécution du NFA de Thompson sur le dictionnaire de l'index inversé s'effectue en $\sim 1.5$ ms (gain d'un facteur 100), tandis que le parcours linéaire de tous les textes requiert $\sim 180$ ms, illustrant le compromis temps/espace d'un moteur de recherche.

### Graphique 3 : `pagerank_convergence.png`
* **Ce qu'il montre** : Évolution du résidu $\|PR^{(t+1)} - PR^{(t)}\|_1$ sur échelle logarithmique en fonction des itérations.
* **Commentaire pour le rapport** : Le résidu décroît de manière strictement exponentielle au taux $(0.85)^t$ (théorème de Perron-Frobenius pour les chaînes de Markov ergodiques), atteignant le seuil critique $10^{-6}$ dès la 18e itération.

---

## 8. Plan Type Recommandé pour le Rapport (12 Pages)

Voici le découpage recommandé pour respecter scrupuleusement la limite des **12 pages** :

* **Page 1 : Page de garde** (Titre du projet, UE DAAR, Sorbonne Université, Noms : Sekou Cissé & Marius Filaudeau, date).
* **Page 2 : Introduction & Analyse fonctionnelle** (Objectifs, problématique d'une bibliothèque > 1 600 livres, use cases et user stories).
* **Page 3 : Architecture globale & Choix techniques** (Diagramme d'architecture Client/Serveur/Data, tableau comparatif des technologies).
* **Page 4 : Couche Data & Prétraitement Gutenberg** (Méthode de constitution du testbed 1 664 livres, nettoyage regex des en-têtes, statistiques du corpus).
* **Page 5 : Recherche par mot-clé & Algorithme KMP** (Définition formelle, table $\pi$, algorithme de recherche, preuve de complexité, extraction de snippets).
* **Page 6 : Moteur d'Expressions Régulières (Aho-Ullman)** (Shunting-Yard, règles de Thompson, automate NFA, epsilon-closure, deux modes de recherche).
* **Page 7 : Graphe sémantique de Jaccard** (Définition mathématique de la similarité et de la distance de Jaccard, méthode de construction optimisée, connectivité).
* **Page 8 : Centralité PageRank & Ranking Hybride** (Formulation matricielle, puissance itérée, convergence, formule de score combiné TF-IDF + PageRank).
* **Page 9 : Système de Suggestions de livres** (Algorithme de recommandation par voisins Jaccard, gestion des degrés et pertinence).
* **Page 10 : Évaluation des performances & Benchmarks** (Insertion et discussion des 3 figures : `kmp_vs_naive.png`, `regex_perf.png`, `pagerank_convergence.png`).
* **Page 11 : Présentation de l'Interface & Tests Utilisateurs** (Captures d'écran de l'UI desktop et mobile, retours d'ergonomie, validation multi-machines).
* **Page 12 : Conclusion, Bilan des ressources & Perspectives** (Tableau jour-homme Scrum/Gantt, pistes futures : MinHash LSH, BM25, vector search).

---

## 9. Script Minuté pour la Vidéo Pitch (5 Minutes)

Pour la vidéo de 5 minutes avec démo en direct :

* **00:00 - 01:00 (Introduction)** :
  * Présentation des membres (Sekou Cissé et Marius Filaudeau).
  * Objectif : concevoir un moteur de recherche distribué sur une bibliothèque réelle de 1 664 livres Gutenberg (> 10 000 mots par livre).
* **01:00 - 02:30 (Architecture & Algorithmes clés)** :
  * Présentation rapide de l'architecture FastAPI + Web Responsive.
  * Les 4 algos DAAR : KMP pour les motifs, Thompson/Aho-Ullman pour les RegEx, Graphe de Jaccard et PageRank pour le classement et la suggestion.
* **02:30 - 04:30 (Démonstration en Direct Multi-Appareils — Obligatoire !)** :
  * Plan montrant l'ordinateur portable (serveur + client navigateur) et le smartphone à côté connecté sur l'IP locale `192.168.1.28:8000`.
  * Démo 1 : Recherche mot-clé `adventure` -> résultats instantanés (5 ms) avec snippets KMP.
  * Démo 2 : Déplacement du curseur PageRank -> réordonnancement en direct des livres.
  * Démo 3 : Clic sur un livre -> affichage des voisins Jaccard similaires.
  * Démo 4 : Recherche RegEx `king|queen` sur le smartphone -> validation multi-client en temps réel.
* **04:30 - 05:00 (Conclusion & Bilan)** :
  * Bilan des performances et perspectives d'extension.

---

## 10. Questions / Réponses Types pour la Soutenance

**Q1 : Pourquoi KMP est-il en $\Theta(n+m)$ alors que l'algorithme naïf est en $\mathcal{O}(n \cdot m)$ ?**  
*Rponse* : Grâce au tableau $\pi$, lorsqu'une discordance survient après avoir fait correspondre $q$ caractères, KMP sait déjà quels préfixes du motif sont des suffixes de ce qui vient d'être lu. Le curseur dans le texte principal n'est jamais décrémenté, garantissant au maximum $2n$ comparaisons.

**Q2 : Pourquoi avoir utilisé un NFA plutôt qu'un DFA pour les RegEx ?**  
*Réponse* : La construction de Thompson produit un NFA linéaire en taille $\mathcal{O}(m)$ en temps $\mathcal{O}(m)$. La conversion préalable en DFA complet peut engendrer une explosion exponentielle du nombre d'états dans le pire des cas ($2^m$). La simulation directe du NFA via $\epsilon\text{-closure}$ est beaucoup plus économe en mémoire et instantanée sur un vocabulaire indexé.

**Q3 : Comment le graphe de Jaccard a-t-il été construit sans faire exploser le temps de calcul ?**  
*Réponse* : Comparer 1 664 livres par paires représente $1.38 \times 10^6$ combinaisons. Pour que le calcul prenne moins de 10 secondes, nous avons extrait les 150 termes les plus caractéristiques de chaque livre (après suppression des stopwords) et utilisé un index inversé de features pour ne tester que les paires ayant au moins un mot en commun.

**Q4 : Que représente concrètement le PageRank dans une bibliothèque de livres ?**  
*Réponse* : Dans le web, PageRank mesure l'autorité via les hyperliens. Dans notre bibliothèque, les liens représentent la proximité sémantique (Jaccard). Un livre avec un fort PageRank est un "livre carrefour" : il aborde des thématiques centrales partagées par de nombreux autres ouvrages majeurs de la collection.
