# Tests de Somalix

Tests de Somalix, un assistant de programmation proposé par Cogninet : qualité du code, modèle réellement utilisé, sécurité et vérification automatique du code.

Tests réalisés du 20 au 24 décembre 2026, sur une machine virtuelle Ubuntu 26.10, avec l'API `https://cogninet.ca/api/somalix/v1`.

## En bref

- **Le code produit est bon.** 30 exercices réussis sur 30, puis 164 problèmes de concours sur 175 (93,7 %).
- **Les noms de modèle ne correspondent pas à ce qui répond.** `edge-3b`, `coder-13b` et `studio-24b` se comportent comme un seul grand modèle cloud. Aucun modèle de 13 milliards de paramètres n'a pu être testé seul.
- **L'API et l'application de bureau ne sont pas « 100 % sur votre ordinateur ».** Elles se connectent à des serveurs de Google. Seul le bridge local en mode gratuit n'a fait aucune connexion extérieure.
- **Le masquage des données personnelles est insuffisant.** Sur 29 données fictives, 22 passent en clair dans le bridge local et 16 restent visibles du modèle avec l'API.
- **La vérification automatique ne contrôle que la syntaxe.** Un code faux mais bien écrit est déclaré valide.

## Résumé des tests

| Test | Résultat | Rapport |
| --- | --- | --- |
| 10 exercices Python, sur 3 noms de modèle | 30 réussis sur 30, environ 4 s par réponse | [RAPPORT.md](RAPPORT.md) |
| LiveCodeBench, 175 problèmes de concours | 164 réussis (93,7 %) | [livecodebench](livecodebench/RAPPORT_LIVECODEBENCH.md) |
| Identification du modèle | Grand modèle cloud, probablement Gemini (non prouvé) | [empreinte](empreinte/RAPPORT_EMPREINTE.md) |
| Réseau et données personnelles | Données envoyées chez Google, masquage incomplet | [securite](securite/RAPPORT_SECURITE.md) |
| Correction automatique du code | Syntaxe réparée, erreurs de logique non détectées | [boucle-fermee](boucle-fermee/RAPPORT_BOUCLE_FERMEE.md) |

### LiveCodeBench

| Difficulté | Réussis | Taux |
| --- | --- | --- |
| Facile | 43 / 43 | 100 % |
| Moyen | 52 / 52 | 100 % |
| Difficile | 69 / 80 | 86,2 % |
| **Total** | **164 / 175** | **93,7 %** |

Ce score demande deux précautions :

- **Ce n'est pas le score d'un modèle 13B.** Sur les 174 réponses reçues, 170 portent l'en-tête `frontier-escalated-anonymized`, qui annonce un renvoi vers un modèle plus puissant.
- **Il n'est pas comparable au classement officiel.** Les problèmes datent de janvier à avril 2025 et le modèle en connaissait déjà : il a reconnu 5 problèmes AtCoder sur 6 à partir de leur seul numéro.

### Modèle réellement utilisé

- L'API accepte des noms de modèle inventés et répond normalement.
- Elle traite environ 400 000 tokens d'un coup et connaît des faits jusqu'en mars 2026.
- Ses réponses indiquent `VERTEX_AI_MONTREAL`, la plateforme d'IA de Google Cloud.

### Sécurité et vie privée

| Données fictives envoyées (29) | Visibles en clair | En partie | Masquées |
| --- | --- | --- | --- |
| Bridge local, texte simple | 22 | 1 | 6 |
| Bridge local, format « tableau » d'OpenAI | 29 | 0 | 0 |
| API hébergée (ce que voit le modèle) | 16 | 1 | 12 |

- Avec l'API, le masquage se fait sur le serveur de Cogninet, qui reçoit donc toujours le texte complet.
- Le bridge ajoute aux demandes la structure du projet ouvert : noms de fichiers, de fonctions et de paramètres.
- **Faille en mode Pro :** un site web ouvert dans le navigateur peut lancer les tests du projet et lire la réponse du bridge.

### Correction automatique du code

- **Ce qui marche :** la réparation de syntaxe (1 essai en mode gratuit, 3 en mode Pro), et l'annulation des modifications en mode agent quand les tests échouent.
- **Ce qui ne marche pas :** dans le chat, les tests du projet sont lancés sans le code proposé. Si toutes les réparations échouent, le code cassé est quand même livré.

## Recommandations

1. N'envoyez pas de données sensibles (santé, finances, NAS, mots de passe) en comptant sur le masquage.
2. Pour que tout reste sur votre machine, utilisez le bridge en mode gratuit avec un modèle local.
3. Relisez et testez vous-même le code, même s'il est marqué comme vérifié.
4. Demandez à Cogninet quel modèle répond réellement, et où les données sont traitées.

## Limites

- Qualité du code : un seul essai par exercice ou problème, en Python uniquement.
- Le modèle exact n'est pas prouvé : l'hypothèse Gemini repose sur des indices.
- L'analyse réseau montre où partent les données, pas leur contenu, qui est chiffré.
- Le service est hébergé : les résultats peuvent changer si le modèle change.

Chaque rapport détaille sa méthode et ses propres limites.

## Contenu du dépôt

| Chemin | Contenu |
| --- | --- |
| `RAPPORT.md`, `preuves/`, `banc_de_test.py` | Premier test : rapport, code généré et script |
| `livecodebench/` | Test sur les 175 problèmes |
| `empreinte/` | Recherche du modèle réellement utilisé |
| `securite/` | Connexions réseau et masquage des données |
| `boucle-fermee/` | Vérification et réparation automatiques du code |

Dans chaque dossier, `preuves/` contient les résultats bruts et `scripts/` de quoi refaire les tests. Les chemins `~/somalix-rapport` cités dans les rapports correspondent à la racine de ce dépôt. Les tests qui appellent l'API demandent un jeton d'accès Somalix, qui n'est pas inclus.

**Toutes les données sensibles de `securite/` sont fictives** : personnes, cartes, NAS, mots de passe et clés d'API.
