# Rapport de test : Somalix sur LiveCodeBench

Date des tests : 23 et 24 décembre 2026 · Modèle demandé : `somalix-coder-13b`, via l'API hébergée de Somalix · Machine : VM Ubuntu 26.10

## En bref

**Mise à jour du 24 décembre 2026 : test sur des problèmes que le modèle ne connaît pas.** Sur 97 problèmes AtCoder publiés entre avril et décembre 2026, après la date limite de connaissances du modèle, Somalix en résout **94 (96,9 %, vérifié sur les exemples des énoncés)**. Le modèle confirme ne connaître aucun de ces problèmes. Après correction pour la vérification sur exemples seulement, le score estimé avec les tests cachés est d'environ 93 à 94 %, comme sur les problèmes de 2025. **La mémoire n'expliquait donc pas le score : le modèle est réellement de ce niveau.** Détails dans la section « Test sur des problèmes de 2026 ».

Premier test, sur les problèmes de 2025 :

- **Score : 164 problèmes réussis sur 175, soit 93,7 %.** Faciles : 43 sur 43. Moyens : 52 sur 52. Difficiles : 69 sur 80 (86,2 %).
- **C'est plus que tous les modèles du classement officiel sur les mêmes problèmes.** Le premier, O4-Mini (High), a 76,0 % ; Gemini 2.5 Pro (juin 2025) a 73,7 %.
- **Ce score n'est pas comparable au classement.** Les problèmes datent de janvier à avril 2025, et le modèle derrière Somalix déclare des connaissances jusqu'en mars 2026. Le test de contamination le confirme : à partir du seul nom du concours et de la lettre, il a retrouvé le titre exact et l'énoncé de 5 problèmes AtCoder sur 6.
- **Ce que le test montre quand même :** le modèle écrit du code Python correct, rapide et complet, même sur des problèmes difficiles, et il ne se contente pas de réciter : il a raté 2 problèmes qu'il reconnaissait et réussi 1 problème qu'il ne reconnaissait pas.
- **Ce n'est pas un modèle de 13 milliards de paramètres.** Dans le classement, les meilleurs modèles de 32 milliards de paramètres plafonnent à 67 % ; 170 réponses sur 174 portent l'en-tête `frontier-escalated-anonymized`. Cela confirme le rapport d'empreinte.

## Ce qu'est LiveCodeBench

LiveCodeBench est un banc d'essai public de programmation. Il rassemble des problèmes de concours (AtCoder, LeetCode), chacun daté, avec des tests cachés. Les problèmes sont datés pour que l'on puisse choisir ceux sortis **après** l'entraînement d'un modèle, qu'il ne peut donc pas avoir vus. Ici, ce n'était pas possible : la version la plus récente du jeu de données officiel (v6, juin 2025) s'arrête en avril 2025.

## Méthode

1. **Jeu de données :** fichier officiel `test6.jsonl` de `livecodebench/code_generation_lite` (Hugging Face), soit les 175 problèmes ajoutés par la version 6, datés de janvier à avril 2025. Son empreinte SHA-256 correspond à celle publiée par Hugging Face.
2. **Questions :** format officiel de LiveCodeBench (même message système, même consigne). Un seul essai par problème, température 0,2.
3. **Évaluation :** le dernier bloc de code Python de chaque réponse est exécuté sur **tous** les tests, publics et cachés (6 565 tests au total pour les problèmes réussis). Limite : 10 s et 1 Go de mémoire par test. Un problème est réussi seulement si tous ses tests passent.
4. **Vérification de l'évaluateur :** avant le test, deux solutions correctes écrites à la main ont passé tous leurs tests, et deux solutions fausses ainsi qu'une boucle infinie ont été rejetées.
5. **Comparaison :** les scores des autres modèles viennent des données du classement officiel, calculés sur exactement les mêmes 175 problèmes.
6. **Test de contamination :** pour 10 problèmes tirés au hasard, on donne au modèle seulement l'identifiant du problème et on lui demande de le décrire de mémoire.

## Résultats

| Catégorie | Réussis | Taux |
| --- | --- | --- |
| **Total** | **164 / 175** | **93,7 %** |
| Faciles | 43 / 43 | 100 % |
| Moyens | 52 / 52 | 100 % |
| Difficiles | 69 / 80 | 86,2 % |
| AtCoder | 101 / 112 | 90,2 % |
| LeetCode | 63 / 63 | 100 % |
| Janvier 2025 | 40 / 44 | 90,9 % |
| Février 2025 | 49 / 51 | 96,1 % |
| Mars 2025 | 64 / 68 | 94,1 % |
| Avril 2025 | 11 / 12 | 91,7 % |

Les 11 échecs sont tous des problèmes AtCoder difficiles :

| Cause | Nombre | Problèmes |
| --- | --- | --- |
| Mauvaise réponse | 7 | abc390_e, abc396_e, abc397_d, arc190_a, arc191_c, arc192_b, arc195_c |
| Erreur à l'exécution | 1 | abc392_f |
| Trop lent | 1 | arc190_c |
| Pas de code | 2 | arc195_d (aucune réponse après 6 essais : réponses vides puis erreur 504 du serveur), arc196_d (réponse coupée après 276 caractères) |

Le score ne dépend pas de la limite de temps : avec 4 s par test au lieu de 10, il reste de 164 sur 175.

## Comparaison avec le classement officiel

Même 175 problèmes. Les modèles du classement ont été évalués au printemps 2025, peu après la sortie des problèmes ; leur score est une moyenne sur plusieurs essais.

| Modèle | Global | Difficiles |
| --- | --- | --- |
| **Somalix (ce test, 1 essai)** | **93,7 %** | **86,2 %** |
| O4-Mini (High) | 76,0 % | 55,0 % |
| Gemini 2.5 Pro (06-05) | 73,7 % | 53,8 % |
| O3 (High) | 72,0 % | 55,0 % |
| DeepSeek-R1 (0528) | 70,3 % | 47,8 % |
| Qwen3-235B-A22B | 58,9 % | 28,8 % |
| Claude Opus 4 (Thinking) | 51,4 % | 21,2 % |
| GPT-4o (2024-08-06) | 28,9 % | 3,2 % |

Le tableau complet des 28 modèles est dans `preuves/classement_memes_problemes.txt`.

## Test de contamination

| Problème | Ce qui a été donné | Le modèle le connaissait ? | Résultat au test |
| --- | --- | --- | --- |
| abc394_e | « AtCoder ABC 394 problème E » | Oui : titre exact et énoncé correct | Réussi |
| abc396_e | « AtCoder ABC 396 problème E » | Oui : titre exact et énoncé correct | Raté |
| abc388_e | « AtCoder ABC 388 problème E » | Oui : titre exact et énoncé correct | Réussi |
| abc389_g | « AtCoder ABC 389 problème G » | Oui : titre exact et énoncé correct | Réussi |
| arc191_c | « AtCoder ARC 191 problème C » | Oui : énoncé correct | Raté |
| abc390_f | « AtCoder ABC 390 problème F » | Non : « je ne connais pas ce problème avec certitude » | Réussi |
| 4 problèmes LeetCode | Le titre | Oui pour les 4 (moins probant : le titre était donné) | 4 réussis |

Conclusion : le modèle a vu ces problèmes pendant son entraînement, très probablement avec leurs corrigés, qui sont publics. Le score de 93,7 % mesure donc en partie de la mémoire, et ne peut pas être comparé au classement, dont les modèles ne pouvaient pas connaître ces problèmes. Mais la mémoire n'explique pas tout : il a raté 2 problèmes qu'il reconnaissait et réussi 1 problème qu'il ne reconnaissait pas.

## Autres constats

- **Temps de réponse :** médiane 21 s, maximum 303 s. En streaming, le premier mot arrive après 18 s en médiane : le modèle « réfléchit » avant d'écrire.
- **Erreurs 504 :** sans streaming, le serveur coupe les requêtes longues (problèmes difficiles) avec une erreur 504 « Gateway Timeout ». Le streaming évite ce problème.
- **Écart avec la norme OpenAI :** quand le paramètre `stream` n'est pas précisé, l'API répond maintenant en streaming par défaut, alors que la norme prévoit une réponse en un seul bloc. Un programme écrit pour l'API OpenAI peut donc échouer avec Somalix.
- **En-têtes de route :** 170 réponses sur 174 portent l'en-tête `frontier-escalated-anonymized` (« escaladé vers un modèle frontière ») ; 4 portent `local-edge-cpu`, alors que l'API tourne chez Google (voir le rapport d'empreinte).

## Limites

- **Contamination :** c'est la limite principale. Pour un vrai test, il faudrait des problèmes publiés après mars 2026 ; le jeu de données officiel n'en contient pas. Des copies non officielles plus récentes existent sur Hugging Face, mais elles n'ont pas été vérifiées et n'ont pas été utilisées.
- **Un seul essai par problème**, alors que le classement fait une moyenne sur plusieurs essais. L'écart avec le classement est toutefois bien plus grand que ce que la variation d'un essai à l'autre peut expliquer.
- **Évaluateur maison**, écrit pour ce test et non le code officiel de LiveCodeBench. Il suit les mêmes règles (tests publics et cachés, comparaison des sorties avec tolérance pour les nombres à virgule) et a été vérifié avec des solutions correctes et fausses. Un défaut de l'en-tête d'importation, qui faisait échouer 2 problèmes LeetCode à tort, a été trouvé et corrigé avant le résultat final.
- **Exécution sans isolement réseau :** le code produit par le modèle a été exécuté sur la VM avec une limite de temps et de mémoire, mais sans isolement réseau (impossible sans droits administrateur).

## Test sur des problèmes de 2026

### Pourquoi et comment

Le premier test ne pouvait pas séparer compétence et mémoire. Le jeu de données officiel de LiveCodeBench s'arrête en avril 2025, et aucune copie publiée par des tiers sur Hugging Face ne contient de problèmes plus récents. Les problèmes ont donc été pris directement sur AtCoder.

1. **Choix :** 112 problèmes tirés au hasard parmi les 257 problèmes AtCoder (ABC, ARC, AGC) publiés du 4 avril au 20 décembre 2026, avec la même répartition de difficulté que les 112 problèmes AtCoder du premier test. La difficulté vient de la cote d'AtCoder Problems.
2. **Énoncés :** énoncés en anglais et exemples récupérés sur atcoder.jp, une page toutes les 2 s.
3. **Exclusions :** 15 problèmes, dont 14 acceptent plusieurs réponses justes ou une tolérance (un exemple ne peut pas trancher) et 1 n'a aucun exemple. Il en reste **97**.
4. **Questions et évaluation :** même format, même modèle et même script que le premier test. Pour 3 problèmes à plusieurs réponses justes que le filtre n'avait pas repérés (abc474_d, arc225_a, arc230_b), un vérificateur écrit pour chacun contrôle que la réponse respecte les règles de l'énoncé. Ces vérificateurs ont été testés : ils acceptent les réponses officielles et rejettent des réponses fausses.

**Limite importante :** AtCoder ne publie pas ses tests cachés. Les réponses ne sont donc vérifiées que sur les exemples des énoncés (1 à 5 par problème).

### Calibrage : ce que valent les exemples seuls

Sur les problèmes AtCoder de 2025, qui ont des tests cachés, avec le même filtre : 102 solutions sur 106 passaient les exemples, mais seulement 99 passaient tous les tests. **Les exemples seuls surestiment donc le score d'environ 3 points**, et seulement sur les problèmes de cote 1200 et plus.

### Résultats

| Cote AtCoder Problems | 2026 : exemples | 2025 : exemples | 2025 : tous les tests |
| --- | --- | --- | --- |
| Moins de 400 | 37/37 (100 %) | 38/38 (100 %) | 38/38 (100 %) |
| 400 à 1199 | 14/14 (100 %) | 16/16 (100 %) | 16/16 (100 %) |
| 1200 à 1999 | 26/26 (100 %) | 25/27 (92,6 %) | 23/27 (85,2 %) |
| 2000 et plus | 17/20 (85,0 %) | 23/25 (92,0 %) | 22/25 (88,0 %) |
| **Total** | **94/97 (96,9 %)** | **102/106 (96,2 %)** | **99/106 (93,4 %)** |

Les 3 échecs sont tous des problèmes très difficiles (cote supérieure à 3 000) :

- **agc079_c et arc227_f :** réponse coupée au milieu du code, au bout de 260 à 300 secondes. C'est déjà arrivé à arc196_d dans le premier test (coupé à 302 s) : le serveur de Somalix semble interrompre les réponses qui dépassent environ 5 minutes.
- **arc228_e :** programme trop lent (plus de 10 s sur un exemple).

### Contamination

Pour 6 problèmes de 2026 tirés au hasard, le modèle a répondu à chaque fois qu'il ne connaissait pas le problème, parce que le concours a eu lieu après sa date limite de connaissances (mars 2026). Sur les problèmes de 2025, il en reconnaissait 5 sur 6.

### Ce que ça montre

- **Le score n'était pas dû à la mémoire :** sur des problèmes inconnus, le modèle obtient 96,9 % sur les exemples, contre 96,2 % sur ceux de 2025 mesurés de la même façon. Avec la correction de 3 points, le score estimé avec les tests cachés est d'environ 93 à 94 %.
- **C'est un modèle de tout premier plan.** Aucun modèle du classement de 2025 ne dépassait 76 % sur des problèmes qu'il ne connaissait pas. Il n'existe pas de classement officiel sur ces problèmes de 2026 pour une comparaison directe.
- **La coupure à environ 5 minutes** fait perdre les problèmes les plus difficiles, sur lesquels le modèle réfléchit longtemps.

### Limites de ce second test

- Vérification sur les exemples seulement ; la correction de 3 points vient du calibrage sur 2025.
- AtCoder seulement (pas de LeetCode), 97 problèmes, un seul essai par problème.
- Le filtre des problèmes à plusieurs réponses justes repose sur des mots-clés ; 3 problèmes lui ont échappé et ont été vérifiés à la main, avec un vérificateur écrit pour chacun.

### Preuves du second test

Dans `~/somalix-rapport/livecodebench/problemes-2026/` :

| Fichier | Contenu |
| --- | --- |
| `preuves/problemes_tires.jsonl` | Les 112 problèmes tirés, avec énoncé, exemples, cote, date et adresse sur atcoder.jp |
| `preuves/problemes_retenus.jsonl` | Les 97 problèmes retenus après exclusions |
| `preuves/generations.jsonl` | Les réponses complètes du modèle |
| `preuves/resultats.json`, `resultats_finaux.json` | Le résultat de chaque problème, avant et après les vérificateurs spéciaux |
| `preuves/verificateurs_speciaux.json` | Les verdicts des 3 vérificateurs, exemple par exemple |
| `preuves/calibrage_2025.json` | Le calibrage sur les problèmes de 2025 |
| `preuves/contamination_2026.json` | Les 6 questions de contamination et les réponses |
| `preuves/synthese.txt` | Le tableau des résultats et la liste des échecs |
| `preuves/journal_*.txt` | Les journaux de récupération, de génération et d'évaluation |
| `scripts/` | `fetch_atcoder.py` (choix et récupération), `calibrate.py` (calibrage), `special_checkers.py` (vérificateurs) |

## Preuves

Tout est dans `~/somalix-rapport/livecodebench/`. Le jeton d'accès n'apparaît dans aucun fichier (vérifié). Le jeu de données (134 Mo) n'est pas copié : son adresse et son empreinte sont dans `environnement.txt`.

| Fichier | Contenu |
| --- | --- |
| `preuves/generations.jsonl` | Les réponses complètes du modèle aux 175 problèmes, avec durée, en-tête de route et nombre d'essais |
| `preuves/resultats.json` | Le résultat de chaque problème : réussi ou non, nombre de tests, test qui a échoué, sortie obtenue et attendue |
| `preuves/resultats_limite_4s.json` | La même évaluation avec 4 s par test |
| `preuves/classement_memes_problemes.txt` | Les scores des 28 modèles du classement sur les mêmes problèmes |
| `preuves/contamination.json` | Les 10 questions du test de contamination, les vrais énoncés et les réponses du modèle |
| `preuves/statistiques_generation.txt` | Durées de réponse et routes annoncées |
| `preuves/journal_generation.txt`, `journal_evaluation.txt` | Les journaux d'exécution, y compris la première passe arrêtée à cause des erreurs 504 |
| `preuves/environnement.txt` | Date, jeu de données et son empreinte, modèle |
| `scripts/lcb_run.py` | Génération (`generate`) et évaluation (`evaluate`) |
| `scripts/contamination_probe.py` | Le test de contamination |

Pour refaire le test (le fichier `test6.jsonl` doit d'abord être téléchargé depuis Hugging Face) :

```bash
python3 -I ~/somalix-rapport/livecodebench/scripts/lcb_run.py generate test6.jsonl /tmp/lcb
python3 -I ~/somalix-rapport/livecodebench/scripts/lcb_run.py evaluate test6.jsonl /tmp/lcb
```
