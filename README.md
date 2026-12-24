# Tests de Somalix

Tests de Somalix, un assistant de programmation proposé par Cogninet : qualité du code, modèle réellement utilisé, sécurité et vérification automatique du code.

Tests réalisés du 20 au 24 décembre 2026, sur une machine virtuelle Ubuntu 26.10, avec l'API `https://cogninet.ca/api/somalix/v1`.

## En bref

- **Le code produit est bon.** 30 exercices réussis sur 30, 164 problèmes de concours de 2025 sur 175 (93,7 %), puis 94 problèmes de 2026 sur 97 (96,9 %, vérifiés sur les exemples des énoncés seulement).
- **La mémoire n'explique pas ce score.** Les problèmes de 2026 sont sortis après la date limite de connaissances annoncée par le modèle, et il garde le même niveau.
- **Les noms de modèle ne correspondent pas à ce qui répond.** `edge-3b`, `coder-13b` et `studio-24b` se comportent comme un seul grand modèle cloud. Aucun modèle de 13 milliards de paramètres n'a pu être testé seul.
- **L'API et l'application de bureau ne sont pas « 100 % sur votre ordinateur ».** Elles se connectent à des serveurs de Google. Seul le bridge local en mode gratuit n'a fait aucune connexion extérieure.
- **Le masquage des données personnelles est insuffisant.** Sur 29 données fictives, 22 passent en clair dans le bridge local et 16 restent visibles du modèle avec l'API.
- **La vérification automatique ne contrôle que la syntaxe.** Un code faux mais bien écrit est déclaré valide.

## Bilan : Somalix tient-il ses promesses ?

**Oui pour la qualité du code. Non pour la confidentialité, ni pour ce qui tourne réellement.** Le produit est excellent en programmation, mais il ne fonctionne pas comme il est vendu.

| Promesse de Somalix | Ce que montrent les tests | Verdict |
| --- | --- | --- |
| Excellent en code | 30 exercices sur 30. 93,7 % sur les problèmes de 2025, où le meilleur modèle du classement officiel a 76 %. Environ 93 à 94 % (estimation) sur ceux de 2026. | ✅ Tenu |
| Petits modèles open source (`edge-3b`, `coder-13b`, `studio-24b`) | Les trois noms mènent au même service, et des noms inventés sont acceptés aussi. C'est un grand modèle cloud, probablement Gemini (non prouvé). | ❌ Faux |
| « 100 % sur votre ordinateur, zéro sortie réseau » | Vrai seulement pour le bridge local en mode gratuit. L'API et l'application de bureau se connectent à des serveurs de Google. | ❌ Faux, sauf le bridge gratuit |
| Masquage des données personnelles (Loi 25) | 22 données sur 29 passent en clair avec le bridge, et les 29 avec le format « tableau ». Avec l'API, 16 sur 29 restent visibles du modèle. | ❌ Faux pour l'essentiel |
| Vérification en boucle fermée | La réparation de syntaxe et l'annulation du mode agent marchent. Mais un code faux est déclaré valide, et le code cassé est livré quand les réparations échouent. | ⚠️ Partiel, trompeur |
| Transparence technique (en-têtes de l'API) | Les en-têtes se contredisent : `local-edge-cpu` à côté de `Google Frontend`. Le nombre de tokens est une simple formule (caractères ÷ 4). | ❌ Pas fiable |
| Compatible avec l'API OpenAI | Fonctionne pour l'essentiel. Mais l'API répond en streaming par défaut, et les réponses de plus de 5 minutes environ semblent coupées. | ⚠️ Partiel |

**Faut-il l'utiliser ?**

- **Pour un très bon assistant de programmation : oui**, si vous acceptez que votre code parte dans le cloud de Google en passant par Cogninet.
- **Pour la confidentialité, l'exécution locale ou la Loi 25 : non.** La seule exception est le bridge local en mode gratuit, relié à un modèle que vous installez vous-même.

## Résumé des tests

| Test | Résultat | Rapport |
| --- | --- | --- |
| 10 exercices Python, sur 3 noms de modèle | 30 réussis sur 30, environ 4 s par réponse | [RAPPORT.md](RAPPORT.md) |
| LiveCodeBench, 175 problèmes de 2025 | 164 réussis (93,7 %), tests complets | [livecodebench](livecodebench/RAPPORT_LIVECODEBENCH.md) |
| AtCoder, 97 problèmes d'avril à décembre 2026 | 94 réussis (96,9 %), exemples des énoncés seulement | [section 2026](livecodebench/RAPPORT_LIVECODEBENCH.md#test-sur-des-problèmes-de-2026) |
| Identification du modèle | Grand modèle cloud, probablement Gemini (non prouvé) | [empreinte](empreinte/RAPPORT_EMPREINTE.md) |
| Réseau et données personnelles | Données envoyées chez Google, masquage incomplet | [securite](securite/RAPPORT_SECURITE.md) |
| Correction automatique du code | Syntaxe réparée, erreurs de logique non détectées | [boucle-fermee](boucle-fermee/RAPPORT_BOUCLE_FERMEE.md) |

### LiveCodeBench : problèmes de 2025

| Difficulté | Réussis | Taux |
| --- | --- | --- |
| Facile | 43 / 43 | 100 % |
| Moyen | 52 / 52 | 100 % |
| Difficile | 69 / 80 | 86,2 % |
| **Total** | **164 / 175** | **93,7 %** |

Ce score demande deux précautions :

- **Ce n'est pas le score d'un modèle 13B.** Sur les 174 réponses reçues, 170 portent l'en-tête `frontier-escalated-anonymized`, qui annonce un renvoi vers un modèle plus puissant.
- **Il n'est pas comparable au classement officiel.** Les problèmes datent de janvier à avril 2025 et le modèle en connaissait déjà : il a reconnu 5 problèmes AtCoder sur 6 à partir de leur seul numéro. Le test suivant répond à ce doute.

### AtCoder : problèmes de 2026, inconnus du modèle

| Cote de difficulté | 2026, exemples | 2025, exemples | 2025, tous les tests |
| --- | --- | --- | --- |
| Moins de 400 | 37 / 37 | 38 / 38 | 38 / 38 |
| 400 à 1199 | 14 / 14 | 16 / 16 | 16 / 16 |
| 1200 à 1999 | 26 / 26 | 25 / 27 | 23 / 27 |
| 2000 et plus | 17 / 20 | 23 / 25 | 22 / 25 |
| **Total** | **94 / 97 (96,9 %)** | **102 / 106 (96,2 %)** | **99 / 106 (93,4 %)** |

- **Score estimé avec des tests complets : environ 93 à 94 %.** AtCoder ne publie pas ses tests cachés. Sur les problèmes de 2025, les exemples seuls surestiment le score d'environ 3 points.
- **Le modèle ne semble pas connaître ces problèmes.** Interrogé sur 6 d'entre eux, il a répondu 6 fois qu'il ne les connaissait pas.
- **Les 3 échecs sont des problèmes très difficiles** (cote supérieure à 3 000) : 2 réponses coupées après 4 à 5 minutes et 1 programme trop lent.
- **Ce n'est toujours pas le score d'un modèle 13B :** 95 réponses sur 97 portent l'en-tête `frontier-escalated-anonymized`.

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
- Problèmes de 2026 : réponses vérifiées sur 1 à 5 exemples par problème, AtCoder seulement. Pour 3 problèmes à plusieurs réponses justes, un vérificateur a été écrit après coup (91 réussis sur 97 avant cette correction).
- Le modèle exact n'est pas prouvé : l'hypothèse Gemini repose sur des indices.
- L'analyse réseau montre où partent les données, pas leur contenu, qui est chiffré.
- Le fonctionnement hors ligne n'a pas pu être testé : il demande des droits d'administrateur.
- Le service est hébergé : les résultats peuvent changer si le modèle change.

Chaque rapport détaille sa méthode et ses propres limites.

## Contenu du dépôt

| Chemin | Contenu |
| --- | --- |
| `RAPPORT.md`, `preuves/`, `banc_de_test.py` | Premier test : rapport, code généré et script |
| `livecodebench/` | Test sur les 175 problèmes de 2025 |
| `livecodebench/problemes-2026/` | Test sur les 97 problèmes de 2026 |
| `empreinte/` | Recherche du modèle réellement utilisé |
| `securite/` | Connexions réseau et masquage des données |
| `boucle-fermee/` | Vérification et réparation automatiques du code |

Dans chaque dossier, `preuves/` contient les résultats bruts et `scripts/` de quoi refaire les tests. Les chemins `~/somalix-rapport` cités dans les rapports correspondent à la racine de ce dépôt. Les tests qui appellent l'API demandent un jeton d'accès Somalix, qui n'est pas inclus.

**Toutes les données sensibles de `securite/` sont fictives** : personnes, cartes, NAS, mots de passe et clés d'API.
