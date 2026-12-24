# Rapport de test : Somalix est-il bon en code ?

Date : 20 décembre 2026 · API testée : `https://cogninet.ca/api/somalix/v1` · Langage : Python

## En bref

- **Résultat : 30 tests réussis sur 30.** Les trois modèles (`somalix-coder-13b`, `somalix-studio-24b`, `somalix-edge-3b`) ont chacun réussi les 10 exercices, y compris les 5 difficiles.
- **Rapide :** environ 4 secondes par réponse en moyenne.
- **Code de bonne qualité :** typé, documenté, et qui gère les cas limites (entrée vide, erreurs, performance).
- **Ce que disent les métadonnées :** les « modèles » ne semblent pas être ce que leurs noms laissent penser. Voir la section « Constats ».

## Méthode

1. 10 exercices de programmation, de facile à difficile, envoyés à l'API avec la consigne de ne répondre que par du code.
2. Le code reçu est enregistré tel quel, puis exécuté avec des **tests cachés** que le modèle n'a jamais vus : cas normaux, cas limites, et pour certains exercices une contrainte de vitesse sur de grosses entrées.
3. Un exercice est réussi seulement si **tous** ses tests passent en moins de 20 secondes.
4. Réglages : une seule tentative par exercice, température 0.2, pas de correction manuelle.

| Exercice | Niveau | Ce qui est vérifié |
|---|---|---|
| palindrome | facile | Ignorer la casse et la ponctuation, chaîne vide |
| roman | facile | Chiffres romains jusqu'à 3999 (soustraction : IV, XC, CM) |
| intervals | moyen | Fusion d'intervalles non triés, intervalles qui se touchent, entrée non modifiée |
| lru | moyen | Cache LRU en O(1) : règles d'éviction, et 200 000 opérations en moins de 3 s |
| lis | moyen | Plus longue sous-suite croissante en O(n log n) sur 200 000 éléments |
| bugfix | moyen | Trouver et corriger 3 bugs dans une fonction donnée |
| calculator | difficile | Évaluateur d'expressions **sans eval** : priorités, parenthèses, moins unaire, détection des erreurs |
| toposort | difficile | Tri topologique avec ordre alphabétique imposé et détection des cycles |
| edit_distance | difficile | Distance de Levenshtein sur 2 000 × 2 000 caractères en moins de 3 s |
| wordwrap | difficile | Retour à la ligne avec règles précises (mots trop longs, espaces multiples) |

## Résultats

| Exercice | coder-13b | studio-24b | edge-3b |
|---|---|---|---|
| palindrome | ✅ 2,2 s | ✅ 2,1 s | ✅ 1,8 s |
| roman | ✅ 3,0 s | ✅ 2,7 s | ✅ 2,6 s |
| intervals | ✅ 3,1 s | ✅ 3,2 s | ✅ 2,9 s |
| lru | ✅ 5,4 s | ✅ 5,4 s | ✅ 5,3 s |
| lis | ✅ 2,3 s | ✅ 2,6 s | ✅ 2,3 s |
| calculator | ✅ 10,2 s | ✅ 8,4 s | ✅ 9,2 s * |
| toposort | ✅ 4,9 s | ✅ 4,9 s | ✅ 4,8 s |
| edit_distance | ✅ 3,4 s | ✅ 3,5 s | ✅ 3,5 s |
| bugfix | ✅ 2,6 s | ✅ 2,4 s | ✅ 2,2 s |
| wordwrap | ✅ 3,8 s | ✅ 4,1 s | ✅ 3,8 s |
| **Total** | **10/10** | **10/10** | **10/10** |

\* Le premier passage indiquait un échec pour edge-3b sur `calculator`, à cause d'une **erreur de mon testeur** : il prenait `re.compile(` (fonction autorisée) pour la fonction interdite `compile(`. J'ai vérifié à la main : aucun des trois modèles n'utilise `eval`, `exec`, `compile` ou `ast`, et les trois passent tous les tests. J'ai corrigé le testeur dans `banc_de_test.py`.

## Constats

1. **Les trois modèles se comportent comme un seul.** Un modèle de 3 milliards de paramètres résout normalement beaucoup moins de ces exercices qu'un 24B, et répond nettement plus vite. Ici, les scores sont identiques (10/10), les temps de réponse aussi (±0,5 s) et le style de code est le même. Les noms `3b`, `13b` et `24b` ont donc probablement peu de rapport avec la taille réelle du modèle utilisé.
2. **Le calcul se fait sur le cloud de Google, pas « 100 % sur votre ordinateur ».** Chaque réponse de l'API contient `"executionMode": "VERTEX_AI_MONTREAL"` (Vertex AI est la plateforme d'IA de Google Cloud). Le code est donc traité sur Google Cloud à Montréal, ce qui contredit en partie le discours « Calcul & Poids : 100 % sur votre ordinateur » de l'installateur. Le modèle réel n'est pas identifiable : quand on lui demande, il répond seulement « Somalix™ Sovereign Champion ».
3. **La qualité est réelle.** Le code est propre : annotations de type, docstrings, gestion des erreurs, bonnes complexités. Pour les trois modèles, j'ai vérifié dans le code : le cache LRU utilise un dictionnaire et une liste doublement chaînée (O(1)), la LIS utilise `bisect_left` (O(n log n)), et la distance d'édition ne garde que deux lignes en mémoire.
4. **Petits défauts, vus en dehors de ce banc :** lors d'essais précédents, le modèle a ajouté un en-tête marketing (« Somalix Sovereign Champion Engineering ») dans une docstring et a répondu en français à une question posée en anglais. Aucun des 30 fichiers de ce banc ne contient ce type d'en-tête.

## Limites de ce test

- 10 exercices seulement, une tentative chacun, en Python uniquement.
- Ce sont des exercices classiques, probablement présents dans les données d'entraînement. Le test ne mesure pas le travail sur un vrai projet de plusieurs fichiers, la compréhension d'un code existant de grande taille, ni les autres langages.
- Le service est hébergé : les résultats peuvent changer si Cogninet change de modèle en coulisse.

## Preuves (dans ce dossier)

| Fichier | Contenu |
|---|---|
| `preuves/<modèle>/<exercice>.py` | Le code exact renvoyé par le modèle, suivi des tests cachés (après la ligne `# ---- hidden tests ----`) |
| `preuves/journal_tests.txt` | Résultat d'un nouveau passage des 30 fichiers : 30 PASS |
| `preuves/resultats.json` | Résultats bruts du banc (temps de réponse, statut, raison des échecs) |
| `preuves/metadonnees_api.jsonl` | Réponses brutes de l'API, avec le champ `executionMode: VERTEX_AI_MONTREAL` |
| `banc_de_test.py` | Le script de test complet (consignes, tests cachés, notation) |

### Vérifier vous-même

```bash
cd ~/somalix-rapport/preuves/somalix-edge-3b
python3 calculator.py && echo "PASS"        # n'affiche rien d'autre si tous les tests passent
less calculator.py                          # lire le code généré et les tests

# Relancer tout le banc (environ 1 minute, appelle l'API) :
mkdir -p /tmp/bench && python3 ~/somalix-rapport/banc_de_test.py /tmp/bench "somalix-coder-13b,somalix-edge-3b"
```
