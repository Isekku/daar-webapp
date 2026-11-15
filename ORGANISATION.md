# Projet DAAR 2 : Moteur de Recherche de Bibliothèque

**Binôme :**
- Sekou Cissé
- Marius Filaudeau

**Date limite de rendu :** Dimanche 22 Novembre 2026 à 23h59  
**Format du rendu :** Archive `daar-projet2-CISSE-FILAUDEAU.zip` (Taille max : 30 Mo)  
**Éléments à rendre :** Code source complet + Rapport PDF (10 à 15 pages max, 12 recommandées) + Vidéo pitch (5 min avec démo multi-appareils).

---

## 1. Barème de notation

* **Rapport écrit (40%)** :
  * Définition formelle des problèmes et structures de données.
  * Analyse théorique des algorithmes (KMP, RegEx/Aho-Ullman, Graphe de Jaccard, Centralité PageRank).
  * Méthode de testbeds et benchmarks de performance (courbes, diagrammes bâton avec moyenne + écart type).
  * Retours sur la pertinence et conclusions.
* **Vidéo Pitch 5 min (30%)** :
  * Présentation des membres et objectifs (~1 min).
  * Architecture générale et choix techniques (~2 min).
  * **Démonstration en direct obligatoire** sur au moins 2 machines connectées en réseau (PC + Smartphone) (~2 min).
* **Réalisation technique (30%)** :
  * Code source modulaire, commenté et propre.
  * Respect des contraintes : $\ge 1664$ livres de $\ge 10\,000$ mots, recherche mot-clé, recherche regex, ranking (Jaccard + PageRank), suggestions.

---

## 2. Répartition des Tâches

### A. Sekou Cissé (Backend, Data & Algorithmes)
1. **Pipeline Data** :
   - Récupération et filtrage de $\ge 1664$ livres Gutenberg (> 10 000 mots).
   - Nettoyage des textes (en-têtes / pieds de page Gutenberg) et stockage optimisé.
2. **Moteur d'indexation & Recherche** :
   - Index inversé (tokenisation, fréquence, positions).
   - Algorithme **KMP** (Knuth-Morris-Pratt) pour le matching exact et l'extraction d'extraits/snippets.
   - Algorithme **RegEx** (parseur d'expression régulière + automate de Thompson / Aho-Ullman).
3. **Graphe de Similarité & Classement** :
   - Calcul des coefficients de Jaccard entre les livres.
   - Implémentation du **PageRank** (méthode de la puissance itérée).
   - Module de suggestions (voisins dans le graphe de Jaccard).
4. **API Serveur (FastAPI)** :
   - Endpoints REST documentés (`/search`, `/regex`, `/suggest`, `/books/{id}`).
5. **Benchmarks & Données du Rapport** :
   - Scripts de mesure de performance (temps d'exécution, complexité spatiale/temporelle).
   - Génération automatique des graphiques statistiques pour le rapport.

---

### B. Marius Filaudeau (Frontend, Ergonomie & Rapport Initial)
1. **Frontend Web / Mobile Responsive** :
   - Interface moderne et rapide (compatible desktop + smartphone via réseau local).
   - Barre de recherche avec autocomplétion et switch "Recherche mot-clé" / "Recherche RegEx".
   - Affichage des résultats avec surlignage des termes, score TF-IDF et score PageRank.
   - Volet latéral / cartes de suggestions (livres similaires).
2. **Préparation du Rapport** :
   - Rédaction de la section d'introduction (objectifs, membres).
   - Analyse fonctionnelle : Use cases, User stories, Wireframes / Maquettes.
   - Tableau comparatif des technologies (justification des choix par rapport à l'état de l'art).
   - Bilan des ressources déployées (tableau jour-homme / Scrum backlog).
3. **Préparation de la Vidéo Pitch (5 min)** :
   - Élaboration du script et du minutage précis (1 min intro, 2 min technique, 2 min démo).
   - Préparation des slides de support.

---

### C. En commun (Phase finale)
1. **Relecture et finalisation du rapport** : Intégration des parties théoriques, benchmarks et captures d'écran (objectif 12 pages).
2. **Tournage de la vidéo pitch de 5 min** : Enregistrement de la démo en direct avec un PC (serveur + client) et un smartphone connecté sur l'IP locale.
3. **Packaging final** : Vérification du respect de la limite des 30 Mo et dépôt Moodle.

---

## 3. Planning indicatif sur 7 jours

| Jour | Objectifs |
| :--- | :--- |
| **J1 (Aujourd'hui)** | Setup environnement, script de téléchargement & indexation des 1664 livres Gutenberg. |
| **J2** | Implémentation de KMP, Automate RegEx, et création de l'API FastAPI de base. |
| **J3** | Calcul du Graphe de Jaccard et de l'algorithme PageRank + suggestions. |
| **J4** | Branchement Frontend (Marius) avec l'API + validation multi-appareils (PC/Mobile). |
| **J5** | Campagne de tests de charge et benchmarks (génération des courbes pour le rapport). |
| **J6** | Rédaction et mise en page du rapport de 12 pages (LaTeX / Typst / Markdown). |
| **J7** | Tournage de la vidéo pitch (5 min), packaging du zip final (<30 Mo) et dépôt Moodle. |
