# Rapport de test : la « vérification en boucle fermée » de Somalix

Date des tests : 23 décembre 2026 · Testé : bridge `somalix-ide` (mode gratuit et mode Pro avec licence) · Machine : VM Ubuntu 26.10

## En bref

- **La boucle de réparation de syntaxe fonctionne comme annoncé :** 1 réparation en mode gratuit, 3 en mode Pro.
- **Elle ne vérifie que la syntaxe.** Un code faux mais bien écrit (`a - b` au lieu de `a + b`) est déclaré valide dans tous les cas. Les erreurs de type TypeScript passent, et les langages autres que Python, JavaScript, TypeScript et Bash ne sont pas vérifiés.
- **Le « lanceur de tests » Pro est trompeur dans le chat.** Il lance les tests du projet, mais le code proposé n'est jamais écrit sur le disque : les tests ne le testent pas. Un code faux passe quand les tests du projet passent, et un code correct déclenche 3 réparations inutiles quand ils échouent.
- **Quand les réparations échouent, le code cassé est quand même livré.** Seul un en-tête HTTP le signale, et les éditeurs ne l'affichent pas.
- **Le mode agent annule bien les modifications quand les tests échouent**, en mode gratuit comme en mode Pro.
- **Risque de sécurité :** en mode Pro, n'importe quel site web ouvert dans le navigateur peut déclencher l'exécution des tests du projet et lire la réponse.
- **Avec le vrai modèle Somalix, la boucle ne s'est jamais déclenchée** sur les 10 exercices : le modèle écrit du code valide du premier coup, et la boucle n'apporte rien ici.

## Méthode

1. **Un faux modèle scénarisé** remplace le modèle : il renvoie des réponses choisies à l'avance (code cassé, code faux, code corrigé à la 2e tentative…) et enregistre chaque appel du bridge, y compris les demandes de réparation.
2. **Trois faux projets :** un sans tests, un dont les tests passent, un dont les tests échouent. Un fichier `conftest.py` note chaque exécution des tests, ce qui permet de les compter.
3. **Chaque scénario est joué dans les 2 modes × 3 projets**, soit 48 requêtes, plus 4 essais du mode agent (`--agent-task --apply`).
4. **Essai réel :** les 10 exercices du premier banc d'essai, envoyés au bridge Pro relié au vrai modèle Somalix par un petit relais qui ajoute le jeton d'accès.

## Promesses et résultats

| Promesse | Ce qui a été observé | Verdict |
| --- | --- | --- |
| Mode gratuit : 1 vérification de syntaxe et 1 réparation | Code Python cassé → 1 demande de réparation avec l'erreur exacte → code corrigé livré (2 appels au modèle) | Tenu |
| Mode Pro : jusqu'à 3 réparations | Code toujours cassé → 3 demandes de réparation (4 appels au modèle) | Tenu |
| Détection des erreurs | Python et JavaScript : oui. TypeScript : seul l'équilibre des parenthèses est vérifié (`const total: number = "douze"` passe). Go : pas vérifié (`SKIPPED`). | Partiel |
| Vérification de tout le code de la réponse | Mode gratuit : seul le premier bloc de code est vérifié ; un 2e bloc cassé est déclaré valide (`PASS`). Mode Pro : tous les blocs sont vérifiés. | Partiel (gratuit) |
| Vérification multi-fichiers | Mode gratuit : un code multi-fichiers **valide**, avec des blocs nommés (`` ```python:calc/types.py ``), est déclaré cassé, car le bridge vérifie le texte avec les balises de code. Mode Pro : déclaré valide, même avec un bug de logique. | Défaut |
| Code livré seulement s'il est vérifié | Après 3 échecs, le code cassé est livré tel quel ; seul l'en-tête `x-somalix-ast-verified: FAIL` le signale | Défaut |
| Mode Pro : tests du projet (pytest, vitest, tsc) | Les tests du projet sont lancés, mais le code proposé n'est pas écrit sur le disque. Projet aux tests verts : le code faux `a - b` est déclaré `PASS`. Projet aux tests rouges : un code correct (scénario `syntax_fix`, après sa correction de syntaxe) déclenche quand même 3 réparations et 3 exécutions des tests, et le modèle reçoit l'erreur d'un test sans rapport avec la demande. | Trompeur |
| Mode agent : annulation automatique si les tests échouent | Modification fausse → les tests échouent → fichier remis à l'identique. Modification correcte → appliquée. Pareil en mode gratuit et en mode Pro. | Tenu |
| Lanceur de tests réservé au mode Pro | En mode agent, le mode gratuit lance aussi les tests | Incohérent |

## Risque de sécurité : un site web peut lancer les tests du projet

En mode Pro, chaque requête de chat lance la suite de tests du projet ouvert, ce qui exécute le code du projet. Le bridge accepte les requêtes de n'importe quelle origine (`Access-Control-Allow-Origin: *`).

Test : une requête portant l'en-tête `Origin: https://site-quelconque.example`, comme l'enverrait une page web ouverte dans le navigateur, a déclenché **1 exécution des tests du projet**, et la réponse était lisible par ce site. Une page malveillante peut donc faire tourner les tests du projet en boucle et lire les réponses du bridge (code proposé, structure du projet).

## Essai avec le vrai modèle

| Exercice | Appels au modèle | Réparations | Tests cachés |
| --- | --- | --- | --- |
| palindrome, roman, intervals, lru, lis, calculator, toposort, edit_distance, bugfix, wordwrap | 1 chacun | 0 | 10 réussis sur 10 |

Le modèle hébergé produit du code valide du premier coup sur ces exercices. La boucle de réparation ne s'est jamais déclenchée, et le lanceur de tests n'avait rien à tester (projet vide).

## Limites

- Le faux modèle montre comment le bridge réagit à des réponses précises ; il ne dit pas à quelle fréquence un vrai modèle produit du code cassé.
- L'essai réel ne couvre que 10 exercices classiques en Python ; un modèle plus faible ou des tâches plus difficiles déclencheraient la boucle plus souvent.
- vitest et tsc n'ont pas été testés ; seul pytest l'a été.

## Preuves

Tout est dans `~/somalix-rapport/boucle-fermee/`. Le jeton d'accès n'apparaît dans aucun fichier (vérifié).

| Fichier | Contenu |
| --- | --- |
| `preuves/resultats_boucle.json` | Les 48 requêtes de chat (mode, projet, scénario, appels, exécutions de tests, en-têtes, réponse livrée), le test d'origine et les 4 essais du mode agent |
| `preuves/appels_faux_modele.jsonl` | Les 104 appels reçus par le faux modèle, avec le texte exact de chaque demande de réparation |
| `preuves/vrai_modele_via_bridge.json` | L'essai avec le vrai modèle : résultats et appels relayés |
| `preuves/environnement.txt` | Versions testées |
| `scripts/` | `scripted_model.py` (faux modèle), `closed_loop_test.py` (tests), `real_model_through_bridge.py` (essai réel) |
| `faux_projets/` | Les quatre faux projets utilisés |

Pour refaire les tests avec le faux modèle (pytest doit être installé ; ici il l'était dans un dossier séparé passé en dernier argument) :

```bash
python3 -I ~/somalix-rapport/boucle-fermee/scripts/closed_loop_test.py /tmp/boucle /tmp/resultats.json <dossier_pytest>
```
