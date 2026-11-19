# Script & Trame Minutée — Vidéo Pitch (5 Minutes Chrono)
## Projet DAAR 2 : Moteur de Recherche de Bibliothèque Numérique
**Binôme :** Sekou Cissé & Marius Filaudeau  
**UE :** Développement et Analyse d'Algorithmes de Recherche (Sorbonne Université)  
**Format :** Vidéo "Highlight Pitch" avec Démonstration Live Multi-Appareils  
**Durée Cible :** Exactement 5 minutes (300 secondes)

---

## 1. Fiche Technique de Tournage & Configuration

### A. Matériel & Environnement
* **Machine 1 (Serveur & Client Desktop) :** MacBook Pro (Sekou aux commandes du clavier).
* **Machine 2 (Client Mobile) :** Smartphone iOS ou Android (Marius tenant l'appareil bien visible à côté de l'écran du Mac).
* **Caméra / Enregistrement :** 
  * Option A (Recommandée) : Caméra ou smartphone sur trépied filmant en plan moyen les deux étudiants avec vue plongeante sur l'ordinateur portable et le smartphone posé à côté.
  * Option B : Capture d'écran OBS combinant l'écran du Mac + webcam en incrustation + miroir de l'écran du smartphone (ex: via QuickTime, Scrcpy ou Vysor).
* **Réseau :** Les deux appareils sont connectés au même réseau Wi-Fi local.

### B. Commandes Pré-Tournage (Sekou)
1. Ouvrir le terminal dans `/Users/test/daar-webapp`.
2. Lancer le script unifié :
   ```bash
   ./run.sh
   ```
3. Noter l'URL affichée, par exemple : `http://192.168.1.28:8000`.
4. Ouvrir Chrome sur le Mac à l'adresse `http://localhost:8000`.
5. Ouvrir Safari/Chrome sur le smartphone à l'adresse `http://192.168.1.28:8000`.
6. Vérifier que la liseuse et les curseurs répondent instantanément.

---

## 2. Découpage Minuté & Script Mot-à-Mot

```
[00:00 - 00:55]  Partie 1 : Introduction, Binôme & Problématique (Slides 1 & 2)
[00:55 - 02:15]  Partie 2 : Architecture & Les 4 Piliers Algorithmiques (Slides 3 & 4)
[02:15 - 04:20]  Partie 3 : Démonstration en Direct Multi-Appareils (Live Demo !)
[04:20 - 05:00]  Partie 4 : Synthèse des Benchmarks & Conclusion (Slides 5 & 6)
```

---

### PARTIE 1 : Introduction & Problématique (00:00 — 00:55)

**Visuel :** Slide 1 (Titre du projet, logos Sorbonne Université, noms de Sekou et Marius).  
**Cadre :** Sekou et Marius face caméra, souriants et dynamiques.

* **[00:00 - 00:15] Marius :**  
  > *"Bonjour à tous ! Je m'appelle Marius Filaudeau, et voici mon binôme Sekou Cissé. Dans le cadre de l'UE DAAR à Sorbonne Université, nous vous présentons notre moteur de recherche distribué pour bibliothèque numérique."*

* **[00:15 - 00:35] Sekou (Transition vers Slide 2 - Corpus & Défis) :**  
  > *"Notre objectif était clair : concevoir une application web et mobile capable d'indexer et de rechercher en temps réel dans une véritable bibliothèque patrimoniale. Nous avons constitué un corpus de **1 664 livres intégraux** issus du Projet Gutenberg, représentant plus de **127 millions de mots**, avec une moyenne de 76 000 mots par ouvrage."*

* **[00:35 - 00:55] Marius :**  
  > *"À cette échelle, la recherche séquentielle naïve est totalement exclue. Le défi consistait à implémenter entièrement from-scratch, sans aucune boîte noire ni bibliothèque de recherche externe, quatre piliers algorithmiques fondamentaux vus en cours pour garantir des réponses instantanées sous les 10 millisecondes."*

---

### PARTIE 2 : Architecture & Piliers Algorithmiques (00:55 — 02:15)

**Visuel :** Slide 3 (Schéma d'Architecture 3-Tiers).

* **[00:55 - 01:25] Sekou :**  
  > *"Côté architecture, nous avons opté pour un découplage total :*  
  > *Un backend ultra-rapide en **FastAPI** qui charge notre index inversé de 407 000 termes et nos graphes directement en RAM.*  
  > *Et un frontend **Single Page Application en Vanilla JavaScript et Tailwind CSS**, extrêmement léger, sans aucune dépendance lourde, conçu pour s'exécuter instantanément sur n'importe quel terminal mobile ou desktop."*

**Visuel :** Slide 4 (Les 4 Piliers Algorithmiques DAAR).

* **[01:25 - 01:50] Marius :**  
  > *"Au cœur du moteur se trouvent 4 algorithmes majeurs :*  
  > *1. **KMP (Knuth-Morris-Pratt)** : grâce à sa table de préfixes $\pi$, il garantit une recherche en $\Theta(n+m)$ sans jamais reculer dans le texte, et extrait nos fragments de texte en temps réel.*  
  > *2. **Moteur d'Expressions Régulières** : fidèle au cours d'Aho-Ullman, il compile l'expression via Shunting-Yard et l'automate NFA de Thompson avec transitions epsilon, permettant un filtrage en 1 à 2 ms sur notre dictionnaire.*

* **[01:50 - 02:15] Sekou :**  
  > *3. **Graphe Sémantique de Jaccard** : nous modélisons les 1 664 livres comme des sommets d'un graphe pondéré par leurs empreintes lexicales, construit en moins de 8 secondes grâce à un index inversé de caractéristiques.*  
  > *4. **PageRank & Ranking Hybride** : plutôt qu'une closeness ou betweenness trop coûteuses, nous calculons par puissance itérée l'autorité littéraire globale de chaque ouvrage, que nous fusionnons avec le TF-IDF dans un score paramétrable en direct.*

---

### PARTIE 3 : Démonstration en Direct Multi-Appareils (02:15 — 04:20)
> ⚠️ **Séquence Obligatoire (Cruciale pour la notation)**  
> **Cadrage :** Plan large montrant l'ordinateur portable de Sekou et le smartphone tenu par Marius, tous deux connectés sur l'IP locale `192.168.1.XX:8000`.

* **[02:15 - 02:35] Sekou :**  
  > *"Passons maintenant à la démonstration en direct ! Comme vous le voyez, notre serveur écoute sur le réseau local. Je suis sur mon ordinateur portable en local, et Marius tient son smartphone connecté en Wi-Fi sur l'IP de la machine."*

* **[02:35 - 03:00] Sekou (Tape `adventure` sur le Mac) :**  
  > *"Je lance une recherche classique par mot-clé : `adventure`. Regardez le compteur : résultat retourné en seulement **5 millisecondes** !*  
  > *En haut, nous trouvons 'The Life and Adventures of Robinson Crusoe'. Grâce à notre algorithme KMP, nous extrayons immédiatement des extraits textuels authentiques avec le mot recherché en surbrillance jaune."*

* **[03:00 - 03:30] Marius (Interagit avec le curseur PageRank sur le Mac) :**  
  > *"Regardez maintenant le curseur de pondération en direct :*  
  > *À 100% TF-IDF, nous favorisons la fréquence textuelle pure.*  
  > *Si je baisse le curseur vers le PageRank, l'autorité de graphe prend le pas : des chefs-d'œuvre majeurs et universels comme Gulliver ou Tom Sawyer remontent immédiatement en tête sans aucun rechargement de page !"*

* **[03:30 - 03:55] Sekou (Clique sur 'Robinson Crusoe' -> Volet Suggestions) :**  
  > *"Et voici notre fonctionnalité implicite de recommandation : en cliquant sur un livre, l'application parcourt les arêtes du graphe de Jaccard. Elle propose automatiquement les voisins thématiques les plus proches : les suites de Robinson Crusoe et The Swiss Family Robinson. L'utilisateur peut aussi ouvrir la modale pour lire le texte intégral du livre !"*

* **[03:55 - 04:20] Marius (Prend la main en direct sur son Smartphone) :**  
  > *"Et la synchronisation réseau est totale ! Regardez sur mon smartphone : je passe en mode **Recherche Avancée par Expressions Régulières**.*  
  > *Je saisis le motif : `king|queen`.*  
  > *Je valide... et hop ! Résultat instantané sur mobile en 2 millisecondes ! L'automate NFA de Thompson a filtré les 407 000 mots du dictionnaire sans aucun décalage. L'interface mobile est 100% réactive et tactile."*

---

### PARTIE 4 : Benchmarks, Perspectives & Conclusion (04:20 — 05:00)

**Visuel :** Slide 5 (Les 3 Graphiques de Benchmarks du Rapport) puis Slide 6 (Conclusion).

* **[04:20 - 04:45] Sekou :**  
  > *"Nos benchmarks expérimentaux confirment nos résultats théoriques :*  
  > *KMP conserve une pente linéaire parfaite face à la régression quadratique de l'algorithme naïf.*  
  > *Le NFA sur vocabulaire indexé est 100 fois plus rapide qu'un scan intégral.*  
  > *Et le PageRank converge strictement au taux géométrique de 0.85 sous le seuil $10^{-6}$ en seulement 18 itérations."*

* **[04:45 - 05:00] Marius :**  
  > *"En conclusion, ce projet prouve qu'avec une rigueur algorithmique pure, on peut bâtir un moteur de recherche distribué performant et moderne sur 127 millions de mots.*  
  > *Merci pour votre attention, et nous sommes à votre disposition pour vos questions !"*

---

## 3. Checklist Minute-par-Minute pour l'Enregistrement

| Timing | Qui parle ? | Support visuel | Action à réaliser |
| :--- | :--- | :--- | :--- |
| **00:00 - 00:20** | Marius | Slide 1 (Titre) | Présentation des visages et du sujet. |
| **00:20 - 00:55** | Sekou & Marius | Slide 2 (Corpus) | Annoncer 1 664 livres, 127M mots, zéro boîte noire. |
| **00:55 - 01:25** | Sekou | Slide 3 (Archi) | Expliquer FastAPI (RAM) + Vanilla JS Responsive. |
| **01:25 - 02:15** | Marius & Sekou | Slide 4 (4 Algos) | Mentionner KMP, Thompson, Jaccard, PageRank. |
| **02:15 - 02:40** | Sekou | Caméra (2 écrans) | Montrer PC Mac et Smartphone côte à côte. |
| **02:40 - 03:05** | Sekou | Écran Mac | Recherche `adventure` (5 ms) + Snippet KMP. |
| **03:05 - 03:30** | Marius | Écran Mac | Déplacer le curseur PageRank (réordonnancement live). |
| **03:30 - 03:55** | Sekou | Écran Mac | Clic livre $\to$ volet suggestions Jaccard + liseuse. |
| **03:55 - 04:20** | Marius | Écran Smartphone | Recherche RegEx `king\|queen` sur mobile. |
| **04:20 - 04:45** | Sekou | Slide 5 (Courbes) | Commenter les courbes de performance (KMP, RegEx, PR). |
| **04:45 - 05:00** | Marius | Slide 6 (Conclusion) | Bilan final et remerciements. |

---

## 4. Foire Aux Questions (FAQ) Anticipée pour la Soutenance

* **Pourquoi KMP pour les snippets plutôt qu'une recherche par index direct ?**  
  *Réponse :* L'index inversé stocke la présence globale des mots et leur fréquence par livre, mais pas les coordonnées de chaque caractère pour des raisons d'empreinte RAM. KMP permet de scanner les 50 000 premiers caractères en temps réel en quelques microsecondes pour extraire le contexte exact.
* **Pourquoi PageRank plutôt que la Closeness ?**  
  *Réponse :* Sur un graphe de 1 664 sommets, calculer la closeness exige l'algorithme de Dijkstra sur toutes les paires en $\mathcal{O}(V(V \log V + E))$, soit plus de 15 minutes de calcul. PageRank par puissance itérée converge en moins de 0.5 seconde et traduit idéalement l'autorité littéraire globale.
* **Le NFA n'est-il pas plus lent qu'un DFA ?**  
  *Réponse :* En théorie pure sur un texte géant, un DFA lit 1 caractère par étape. Mais la construction du DFA complet peut exploser en $2^m$ états. Comme nos motifs usagers sont courts et testés sur le dictionnaire de l'index, le NFA s'exécute en 1.5 ms avec zéro surcharge mémoire.
