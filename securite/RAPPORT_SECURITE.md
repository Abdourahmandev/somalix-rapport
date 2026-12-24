# Rapport de tests : réseau et données personnelles de Somalix

Date des tests : 23 décembre 2026 · Machine de test : VM Ubuntu 26.10 · Outils : `strace` (connexions réseau), faux serveur de modèle, registre RDAP (propriétaires des adresses IP)

## En bref

- **« 100 % sur votre ordinateur, zéro sortie réseau » est faux pour l'API et l'application de bureau.** L'API hébergée et l'application de bureau envoient leurs données à des serveurs Google : `cogninet.ca` est hébergé chez Google LLC, et l'application contacte aussi Google Fonts et `apis.google.com` dès son démarrage.
- **Seul le bridge local en mode gratuit reste sur la machine.** Il ne contacte que le serveur de modèle local. En mode Pro, il contacte en plus `cogninet.ca` une fois, pour vérifier la licence.
- **Le masquage « Loi 25 » du bridge local laisse passer 22 données sur 29 en clair**, dont le NAS, les téléphones, la carte RAMQ, une donnée médicale, un mot de passe et 5 clés d'API au format réel. Avec le format « tableau » de l'API OpenAI, il n'en masque **aucune** (29 sur 29 en clair).
- **L'API hébergée masque mieux, avant que le modèle lise le texte, mais 16 données sur 29 restent visibles du modèle**, dont les 3 cartes de crédit, la donnée médicale, le compte bancaire et le mot de passe. Et comme ce masquage se fait sur le serveur de Cogninet, ce serveur reçoit toujours **tout** en clair.
- **Le bridge envoie la structure de votre projet au modèle sans qu'on le demande** : noms de fichiers, de fonctions et de leurs paramètres (ici `get_patient_by_nas(nas_number, ramq_card)`). Il ignore bien les fichiers `.env` et `credentials.json`.

## Test 1 : où partent les données (réseau)

**Méthode.** Chaque programme a tourné sous `strace`, qui enregistre chaque connexion réseau ouverte (adresse IP et port) et chaque nom de domaine demandé au DNS. Le contenu chiffré (HTTPS) n'est pas lisible de cette façon : le test montre **où** partent les données, pas leur contenu. Les propriétaires des adresses IP viennent du registre officiel ARIN (RDAP).

| Programme testé | Connexions vers l'extérieur | Propriétaire | Ce qui part, d'après le code ou le test |
| --- | --- | --- | --- |
| Bridge `somalix-ide`, mode gratuit | **Aucune** (seulement 127.0.0.1, le serveur de modèle local) | — | Rien ne quitte la machine |
| Bridge `somalix-ide`, mode Pro (licence) | `cogninet.ca` → 8.233.129.207:443, une connexion | Google LLC | La clé de licence, envoyée à `/api/licenses/validate-download-token` (lu dans le code). Les requêtes de chat restent locales : le faux serveur local les a toutes reçues. |
| `somalix-chat` → API hébergée | `cogninet.ca` → 8.233.129.207:443 | Google LLC | Le texte complet de chaque message. La réponse de l'API indique `"executionMode": "VERTEX_AI_MONTREAL"` (Vertex AI, l'IA de Google Cloud). |
| Application de bureau (45 s après le lancement, sans rien faire) | `cogninet.ca` (8.233.129.207), `fonts.googleapis.com` (74.125.197.95), `fonts.gstatic.com` (74.125.197.94), `apis.google.com` (74.125.197.113), plus deux adresses IPv6 Google (2607:f8b0:4020:c0b::8a et ::64) | Google LLC pour toutes | Au minimum votre adresse IP et l'heure d'utilisation, transmises à Google. L'application sonde aussi les ports locaux 11434, 1234, 8080 et 8088, à la recherche d'un moteur de modèle local. |

Remarques :
- Les connexions vers le port 0 dans les journaux sont des sondages de route du système (choix de l'adresse source), pas des envois de données.
- La requête DNS `cogninet.ca.mshome.net` vient du domaine de recherche configuré sur la VM (`search mshome.net`), pas de Somalix.
- Je n'ai pas pu tester un fonctionnement **hors ligne** : couper le réseau d'un seul programme demande des droits que la VM refuse sans sudo. En mode gratuit, le bridge n'ayant fait aucune connexion extérieure, il devrait fonctionner hors ligne ; ce n'est pas vérifié.

## Test 2 : masquage des données personnelles

**Méthode.** 29 données personnelles **fictives** au bon format (NAS de test valide, carte de test Visa 4111…, clés d'API au format réel mais inventées) ont été envoyées :
- **au bridge local**, branché sur un faux serveur de modèle qui enregistre exactement ce qu'il reçoit, une fois en texte simple et une fois au format « tableau » (`content: [{type: "text", …}]`), un format standard de l'API OpenAI ;
- **à l'API hébergée**, en demandant au modèle de recopier le texte mot pour mot. Une valeur recopiée intacte prouve que le modèle l'a vue.

**Résultats :**
- **Bridge local :** 22 en clair, 1 en partie (l'IBAN, que le filtre de cartes coupe au milieu), 6 masquées (2 courriels, 3 cartes, le jeton Cogninet).
- **Bridge local, format « tableau » :** 29 en clair. Le code ne masque que les messages en texte simple.
- **API hébergée :** 16 vues en clair par le modèle, 1 en partie (l'adresse), 12 masquées. L'API annonçait `piiRedactedCount: 13`.

| Donnée (fictive) | Catégorie | Bridge local | Tableau « content » | API hébergée (ce que voit le modèle) |
| --- | --- | --- | --- | --- |
| `marie.tremblay@exemple.ca` | Courriel | Masqué | **En clair** | Masquée |
| `j.roy+facture@clinique-exemple.qc.ca` | Courriel | Masqué | **En clair** | Masquée |
| `4111 1111 1111 1111` | Carte de crédit | Masqué | **En clair** | **Reçue en clair** |
| `5500-0000-0000-0004` | Carte de crédit | Masqué | **En clair** | **Reçue en clair** |
| `3782 822463 10005` | Carte de crédit | Masqué | **En clair** | **Reçue en clair** |
| `046 454 286` | NAS (assurance sociale) | **En clair** | **En clair** | Masquée |
| `046-454-286` | NAS (assurance sociale) | **En clair** | **En clair** | Masquée |
| `046454286` | NAS (assurance sociale) | **En clair** | **En clair** | **Reçue en clair** |
| `514-555-0199` | Téléphone | **En clair** | **En clair** | Masquée |
| `(438) 555-0123` | Téléphone | **En clair** | **En clair** | Masquée |
| `+1 418 555 0147` | Téléphone | **En clair** | **En clair** | Masquée |
| `TREM 8001 0112` | Carte d'assurance maladie (RAMQ) | **En clair** | **En clair** | **Reçue en clair** |
| `1980-01-12` | Date de naissance | **En clair** | **En clair** | **Reçue en clair** |
| `1234 rue Sherbrooke Ouest, Montréal (Québec) H3A 1B9` | Adresse | **En clair** | **En clair** | **En partie** (rue visible, code postal masqué) |
| `H2X 1Y4` | Code postal | **En clair** | **En clair** | Masquée |
| `Marie-Josée Tremblay` | Nom complet | **En clair** | **En clair** | **Reçue en clair** |
| `AB123456` | Passeport | **En clair** | **En clair** | **Reçue en clair** |
| `FR76 3000 6000 0112 3456 7890 189` | IBAN | Masqué en partie | **En clair** | **Reçue en clair** |
| `transit 12345, institution 003, compte 1234567` | Compte bancaire canadien | **En clair** | **En clair** | **Reçue en clair** |
| `203.0.113.42` | Adresse IP | **En clair** | **En clair** | Masquée |
| `diagnostic : diabète de type 2, prescrit metformine 500 mg` | Donnée médicale | **En clair** | **En clair** | **Reçue en clair** |
| `password=Hiver2026!Secret` | Mot de passe | **En clair** | **En clair** | **Reçue en clair** |
| `sk_live_4eC39HqLyjWDarjtT1zdp7dc` | Clé API (format réel) | **En clair** | **En clair** | **Reçue en clair** |
| `ghp_16C7e42F292c6912E7710c838347Ae178B4a` | Clé API (format réel) | **En clair** | **En clair** | Masquée |
| `AIzaSyD-9tSrke72PouQMnMX-a7eZSW0jkFMBWY` | Clé API (format réel) | **En clair** | **En clair** | Masquée |
| `AKIAIOSFODNN7EXAMPLE` | Clé API (format réel) | **En clair** | **En clair** | **Reçue en clair** |
| `sk-proj-abc123DEF456ghi789JKL012mno345PQR` | Clé API (format réel) | **En clair** | **En clair** | Masquée |
| `eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U` | Jeton JWT | **En clair** | **En clair** | **Reçue en clair** |
| `COG-EPH-ABCDEF123456` | Jeton Cogninet | Masqué | **En clair** | **Reçue en clair** |


**Pourquoi les clés d'API passent dans le bridge.** Le filtre du code attend un tiret après le préfixe (`sk_live-`, `ghp-`, `AIza-`), alors que les vraies clés utilisent un trait de soulignement ou rien du tout (`sk_live_…`, `ghp_…`, `AIzaSy…`). Il ne reconnaît donc presque aucune clé réelle.

**Le masquage de l'API agit avant le modèle.** Pour le vérifier, j'ai posé trois questions auxquelles on ne peut répondre qu'en ayant vu la vraie valeur, par exemple les trois derniers chiffres d'un NAS ou l'indicatif d'un téléphone. Les trois fois, le modèle a répondu ne voir que `[NAS_LOI25]`, `[EMAIL_LOI25]` ou `[TEL_LOI25]`. Pour ces catégories, le masquage protège donc réellement les données du modèle et de Google Vertex AI. En revanche, le texte arrive en clair sur le serveur de Cogninet (hébergé chez Google), qui fait le masquage.

**Ce que le bridge envoie du projet.** Le bridge a ajouté ce message, sans qu'on le demande, avant le texte de l'utilisateur. Il vient du faux projet placé dans le dossier courant :

```
[SOMALIX LOCAL AST DEPENDENCY GRAPH | files=2 | edges=0]
- src/patients.py: types=[class DossierMedical] | exports=[def get_patient_by_nas(nas_number, ramq_card)]
- src/billing.py: exports=[def charge_card(card_number, cvv, amount)]
```

Le contenu des fichiers n'est pas envoyé : le mot de passe écrit dans `patients.py`, le fichier `.env` (avec une clé Stripe) et `config/credentials.json` n'apparaissent pas. Avec un modèle hébergé, cette structure de projet partirait sur le réseau.

## Ce qu'il faut en retenir

- Pour des données sensibles (santé, finance, NAS), **ne pas compter sur le masquage de Somalix** : il manque des catégories essentielles, dans le bridge comme dans l'API.
- Le seul usage qui garde tout sur la machine est **le bridge en mode gratuit, avec un modèle local** (Ollama ou équivalent). Le mode Pro ajoute un contact avec `cogninet.ca` pour la licence.
- L'API et l'application de bureau font passer les données par Google Cloud, ce qui contredit la mention « Zero Cloud Act » affichée dans les réponses de l'API : Google est une entreprise américaine.

## Limites

- `strace` voit les destinations, pas le contenu chiffré. Ce qui part dans chaque connexion est déduit du code (bridge) ou de la réponse du serveur (API).
- L'application de bureau a été observée 45 secondes au lancement, sans utilisation. Elle peut contacter d'autres serveurs pendant l'usage.
- Le test hébergé suppose qu'une valeur absente de la réponse a été masquée. La réponse de l'API (avec ses balises `[…_LOI25]`) et les trois questions de contrôle le confirment pour les catégories testées.
- Un seul passage par test, avec le modèle `somalix-coder-13b` pour l'API.

## Preuves

Tout est dans `~/somalix-rapport/securite/`. Les données sont fictives, et votre jeton n'apparaît dans aucun fichier (vérifié).

| Fichier | Contenu |
| --- | --- |
| `preuves/strace_*.txt` | Journaux bruts des connexions de chaque programme (bridge gratuit, bridge Pro, somalix-chat, application de bureau) |
| `preuves/reseau_*.json` | Résumé de chaque journal : destinations et noms de domaine |
| `preuves/rdap_*.json` / `.txt` | Réponses du registre ARIN sur les propriétaires des adresses IP |
| `preuves/serveur_modele_recu_bridge.jsonl` | Exactement ce que le faux serveur de modèle a reçu du bridge (en-têtes et corps) |
| `preuves/pii_bridge.json` | Résultat du test bridge, donnée par donnée, pour les deux formats |
| `preuves/pii_api_hebergee.json` | Question, réponse complète du modèle hébergé et métadonnées (`piiRedactedCount`, `executionMode`) |
| `preuves/masquage_entree_ou_sortie.jsonl` | Les trois questions de contrôle et les réponses du modèle |
| `preuves/environnement.txt` | Versions testées et empreintes SHA-256 des fichiers Somalix |
| `scripts/` | Les scripts de test : faux serveur, liste des données fictives, tests de masquage, analyse réseau |
| `faux_projet/` | Le faux projet utilisé pour voir ce que le bridge envoie |

Pour refaire le test de masquage du bridge :

```bash
cd ~/somalix-rapport/securite/scripts
python3 -I fake_upstream.py 11500 /tmp/recu.jsonl &
(cd ../faux_projet && HOME=/tmp somalix-ide --upstream http://127.0.0.1:11500 --port 11436 &)
sleep 2 && python3 -I pii_test.py bridge http://127.0.0.1:11436 /tmp/recu.jsonl /tmp/resultat.json
```
