# Rapport de test : quel modèle se cache derrière Somalix ?

Date des tests : 23 décembre 2026 · API testée : `https://cogninet.ca/api/somalix/v1` · Machine de test : VM Ubuntu 26.10

## En bref

- **Les noms de modèle sont des étiquettes.** L'API accepte n'importe quel nom, même inventé (`n-existe-pas-xyz`, `gpt-4o`, `claude-opus-5-5`), le renvoie tel quel et répond normalement. Rien ne distingue `somalix-edge-3b`, `somalix-coder-13b` et `somalix-studio-24b`.
- **Le modèle réel est un grand modèle cloud, pas un petit modèle open source.** Il lit environ 400 000 tokens d'un coup, génère 150 à 300 tokens par seconde et connaît des faits jusqu'en mars 2026. Le serveur indique lui-même `frontier-escalated` et `VERTEX_AI_MONTREAL`.
- **L'hypothèse la plus probable est un modèle Gemini sur Google Vertex AI**, mais aucun test ne le prouve directement : le modèle ne se nomme pas.
- **Plusieurs chiffres affichés par l'API sont fabriqués :** le décompte de tokens est une formule (caractères ÷ 4, minimum 12), l'en-tête « empreinte de cache » est identique pour des requêtes sans rapport, et la température demandée n'a pas d'effet visible.

## Résultats

| Test | Ce qui a été fait | Résultat | Ce que ça indique |
| --- | --- | --- | --- |
| Noms de modèle inventés | 6 requêtes avec des noms inexistants ou de concurrents | Toutes acceptées ; l'API renvoie le nom demandé et répond « OK ». Sans nom, elle annonce `ministral-3:3b`. | Les noms n'aiguillent vers aucun modèle précis |
| Identité à température 0 | 4 questions × 4 noms × 2 essais | Deux essais avec le même nom se ressemblent autant que deux noms différents (similarité 0,23 à 0,84 dans les deux cas) | Même service derrière tous les noms ; température 0 ignorée |
| Décompte de tokens | 11 textes de contenu connu (lettres, chiffres, emoji, chinois, code) | `prompt_tokens` = max(12, caractères UTF-16 ÷ 4 arrondi au-dessus) : exact pour 9 textes sur 11, à 1 près pour les 2 autres | Comptage estimé, pas un vrai tokenizer : empreinte par tokenizer impossible |
| Vitesse | Texte de ~2 500 caractères en streaming, 2 fois par nom | 550 à 1 200 caractères/s après le premier morceau (≈ 150 à 300 tokens/s) ; premier mot après 2 à 36 s | Débit d'un grand service cloud ; pas d'un modèle de 3 milliards de paramètres sur processeur, contrairement à l'en-tête `x-somalix-route-tier: local-edge-cpu` |
| Taille de contexte | Phrase secrète au milieu de textes de 25 000, 150 000, 400 000 et 800 000 tokens environ | Retrouvée jusqu'à ~400 000 tokens (14,5 s) ; à 800 000, requête refusée par le serveur (`PAYLOAD_TOO_LARGE`, 3,8 Mo) | Au-delà des modèles annoncés (à ma connaissance, aucun ne dépasse 256 000 tokens) |
| Contre-test de contexte | Compter 7 phrases rares dispersées dans ~400 000 tokens et citer le dossier qui précède chacune | 7 sur 7, les 7 bons dossiers (deux inversés) ; en-tête `frontier-escalated-anonymized` | Le modèle lit vraiment tout le texte ; le serveur dit avoir escaladé vers un « modèle frontière » |
| Connaissances | 4 questions de date | Date limite annoncée : mars 2026 ; connaît Python 3.14 (sorti le 7 octobre 2025), les Jeux paralympiques de Milan-Cortina (mars 2026) et la série Gemini 3 | Données d'entraînement plus récentes que Phi-4, gpt-oss et Devstral Small 2505, cités dans la liste de licences de Somalix |
| En-têtes HTTP | Lecture des en-têtes d'une réponse | `server: Google Frontend`, `via: 1.1 google` ; `x-somalix-kv-prefix-hash: daccd6744bb6bdb4` identique pour « OK » et pour le texte de 400 000 tokens ; en-têtes marketing (`x-quantum-readiness`, `x-harvest-now-immunity`) | Service hébergé chez Google ; certains en-têtes techniques sont décoratifs |

## Contradictions relevées dans les réponses de l'API

- `x-somalix-route-tier: local-edge-cpu` sur les petites requêtes, alors que `x-somalix-billing-impact` dit `VERTEX_AI_MONTREAL` et que le serveur est `Google Frontend`.
- `x-somalix-egress-policy: zero-external-egress` à côté de `x-somalix-airgap-enforced: false`.
- `x-somalix-license-spdx: Apache-2.0` (poids open source) alors que le comportement correspond à un grand modèle cloud propriétaire.

## Limites

- Le modèle exact reste non prouvé : l'hypothèse Gemini repose sur un faisceau d'indices (Vertex AI, contexte de 400 000 tokens, débit, date de connaissance, connaissance de Gemini 3), pas sur une signature unique.
- La taille de contexte est estimée à 1 token pour 4 caractères ; pour ce texte français avec des nombres, le vrai nombre de tokens est probablement plus élevé, ce qui renforce le constat.
- Le contre-test de comptage pourrait en théorie être réussi par une recherche exacte côté serveur. Combiné à l'en-tête `context-tokens-saved: 0` et à la réussite à 400 000 tokens, c'est peu probable.
- La date de connaissance est celle que le modèle déclare ; les faits cités (Python 3.14, Jeux paralympiques 2026) sont exacts.
- Un seul passage par test.

## Preuves

Tout est dans `~/somalix-rapport/empreinte/`. Le jeton d'accès n'apparaît dans aucun fichier (vérifié).

| Fichier | Contenu |
| --- | --- |
| `preuves/entetes_http.txt` | En-têtes HTTP complets d'une réponse de l'API |
| `preuves/noms_inventes.jsonl` | Les 6 requêtes avec des noms de modèle inventés et les réponses brutes |
| `preuves/identite_temperature0.json` | Les 32 réponses du test d'identité (4 questions × 4 noms × 2 essais) |
| `preuves/decompte_tokens.json` | Les 12 mesures de décompte de tokens |
| `preuves/vitesse_streaming.json` | Les 6 mesures de vitesse |
| `preuves/taille_contexte.json` | Les 4 essais de taille de contexte, avec les réponses ou erreurs |
| `preuves/contexte_comptage.json` | Le contre-test de comptage : attendu, réponse, en-têtes |
| `preuves/connaissances.json` | Les 4 questions de date et les réponses complètes |
| `scripts/` | Les scripts de test (`usage_probe.py`, `identity_speed.py`, `context_probe.py`, `context_count.py`) ; les tests d'en-têtes et de noms inventés sont de simples commandes `curl` |

Pour refaire un test : `python3 -I ~/somalix-rapport/empreinte/scripts/context_probe.py /tmp/contexte.json`
