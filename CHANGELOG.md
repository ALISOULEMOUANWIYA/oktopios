# Changelog

## [0.33.1] — `Otp.uri` : espaces en `%20`

### Corrigé
- **`Otp.uri`** encode désormais les espaces de la chaîne de requête en `%20`
  (et non en `+`). Certaines applications d'authentification, dont Google
  Authenticator, affichaient le `+` littéralement dans le nom de l'émetteur
  (ex. `issuer=Ma+Boutique`). Désormais `issuer=Ma%20Boutique`.

## [0.33.0] — Mots de passe à usage unique (2FA / TOTP)

### Ajouté
- **Namespace `Otp`** — authentification à deux facteurs (2FA / MFA) selon les
  standards, compatible Google Authenticator, Authy, 1Password, etc. :
  - `Otp.totp(secret, digits?, period?, t?, algo?)` — code basé sur l'heure
    (TOTP, RFC 6238 ; défaut 6 chiffres / 30 s / SHA-1).
  - `Otp.hotp(secret, counter, digits?, algo?)` — code basé sur un compteur
    (HOTP, RFC 4226).
  - `Otp.verify(secret, code, window?, …)` — vérifie un code en tolérant
    ±`window` pas de temps (dérive d'horloge), comparaison en temps constant.
  - `Otp.secret(length?)` — génère un secret Base32 aléatoire (défaut 160 bits).
  - `Otp.uri(secret, label, issuer?, …)` — URI `otpauth://` à encoder en QR code
    pour l'enrôlement.
  - `Otp.pasDeTemps(t?, period?)` — numéro du pas de temps courant.

  Conforme aux vecteurs de test officiels des RFC 4226 et 6238. Bibliothèque
  standard Python uniquement (aucune dépendance).

## [0.32.1] — Alias `File.delete`

### Ajouté
- **`File.delete(chemin)`** : alias de `File.remove`, pour le confort des
  débutants (le nom `delete` est plus intuitif que `remove`). Même comportement :
  supprime le fichier et lève une erreur s'il n'existe pas.

## [0.32.0] — Les méthodes peuvent appeler les fonctions globales

### Corrigé
- **Une méthode de classe peut désormais appeler une fonction libre de premier
  niveau** (`fun maFonction(...)`). Avant, une méthode ne voyait que les
  fonctions de namespace (`X.f()`) et ses propres méthodes (`this.f()`) ; appeler
  une fonction globale levait « Fonction inconnue ». La résolution retombe
  maintenant sur `global_env`. Cela permet notamment à un module chargé par `use`
  d'exposer des fonctions utilisables depuis les classes d'un autre module
  (utilisé par le WAF d'`oktopios-security`).

## [0.31.1] — Affichage cohérent des maps/listes + Net (services, bannières)

### Corrigé
- **`print` d'une map ou d'une liste affiche `true`/`false`/`null`** (et non
  `True`/`False`/`None`), de façon récursive — cohérent avec `print(true)` et la
  concaténation. Ex. `print({ "ok": true, "x": null })` → `{'ok': true, 'x': null}`.
- **`Net.serviceName(port)`** : table de repli pour les ports courants (mysql,
  https, ssh, postgresql, mongodb…) quand le système ne les référence pas (cas
  fréquent sous Windows) — `serviceName(3306)` renvoie `"mysql"`.
- **`Net.grabBanner`** filtre les octets non imprimables (ex. les `\x00` d'un
  handshake binaire) et renvoie une bannière lisible.

## [0.31.0] — Templates échappés par défaut (anti-XSS)

### Sécurité / changement de comportement
- **`Template` échappe le HTML des `{{variable}}` par défaut** (protection contre
  les injections XSS). Auparavant les valeurs étaient insérées brutes.
- **Opt-out pour le HTML de confiance** :
  - `{{{variable}}}` (triple accolade) insère la valeur **brute** ;
  - `Template.raw(html)` marque une chaîne comme « HTML sûr » (insérée brute même
    via `{{var}}`) — utilisé par le `content` des layouts du framework.
- **`Template.htmlEscape(s)`** : échappe `< > & " '` (le vrai échappeur HTML ;
  `Template.escape` n'échappe, lui, que les délimiteurs `{{`/`}}`).
- Les booléens dans les templates s'affichent `true`/`false` (et non `True`/`False`).

⚠️ **Migration** : si un template injectait du HTML via une variable (ex. un
fragment déjà rendu), remplacez `{{x}}` par `{{{x}}}` ou passez la valeur via
`Template.raw(...)`.

## [0.30.1] — Concaténation de `bool`/`null` cohérente

### Corrigé
- `"x " + true` donne `"x true"` (et `false`/`null`), au lieu de l'affichage
  Python `True`/`False`/`None`. La concaténation chaîne + valeur suit désormais
  le même rendu que `print` (remonté par Oktopios Learn, visible p.ex. sur
  `"faite=" + t.faite` dans l'ORM).

## [0.30.0] — Bases de données externes MySQL/MariaDB (XAMPP, O2switch)

### Ajouté
- **`DataImport.execSQL` parle à MySQL/MariaDB**, pas seulement à SQLite. Son 1ᵉʳ
  argument accepte désormais **soit** un chemin SQLite (chaîne, comportement
  inchangé), **soit** un descripteur de connexion MySQL (map). Même API :
  `SELECT` → liste de maps, `INSERT` → id généré, autres → lignes affectées ;
  placeholders `?` traduits automatiquement. Connexions réutilisées (cache).
- **`DataImport.mysql(host, user, password, database, port?)`** : construit le
  descripteur de connexion à passer à `execSQL` (et à l'ORM/au framework) :
  ```okp
  var db = DataImport.mysql("127.0.0.1", "root", "", "ma_base")
  DataImport.execSQL(db, "SELECT * FROM users WHERE age > ?", [18])
  ```
  Nécessite `pymysql` (extra `pip install oktopios[data]`).

## [0.29.0] — Opérations binaires (bit à bit) dans `Math`

### Ajouté
- **`Math.xor`, `Math.band`, `Math.bor`, `Math.bnot`, `Math.shl`, `Math.shr`** :
  opérations bit à bit sur les entiers (ou, et, ou-exclusif, non, décalages).
  Nécessaires au chiffrement XOR et aux manipulations de bits (base du paquet
  `oktopios-security`).

## [0.28.0] — Namespace `Net` (sockets/DNS) + Hash hexadécimal

### Ajouté
- **`Net`** : primitives réseau bas niveau (socket, stdlib) — `tcpConnect`,
  `isPortOpen`/`scanPort`, `resolveDns`, `reverseDns`, `hostname`, `localIp`,
  `grabBanner`, `serviceName`, `servicePort`. Base du futur paquet
  `oktopios-security`. ⚠️ Scan réservé à `localhost` / cibles autorisées.
- **`Hash.hexEncode`** / **`Hash.hexDecode`** : encodage/décodage hexadécimal
  (utile pour XOR, empreintes, crypto pédagogique).

## [0.27.0] — Corrections remontées par Oktopios Learn

### Corrigé
- **Maps : clés ajoutées après création enfin visibles partout.** Une clé posée
  via `m["k"] = v` (ou `set`) est désormais vue par `in`, `for (k in m)`, `len`,
  `Map.has`/`size`/`keys`/`values`. `OktopiosMap` utilisait un dict interne
  séparé (`entries`) désynchronisé du dict de base ; les deux ne font plus qu'un.
- **`print` utilisable dans une expression / lambda** : `lambda(x) => print(x)`
  fonctionne (avant : « Expressions invalide »).

### Ajouté
- **Conversions globales** `int(x)`, `float(x)`, `str(x)`, `bool(x)` (comme en
  Python). `int` tronque, `str(true)`→`"true"`, `str(null)`→`"null"`,
  `bool` suit la véracité Oktopios.
- **`Event.off(bus, nom, gestionnaire)`** : retire un seul gestionnaire (façon
  Node.js). Sans le 3ᵉ argument, retire tous les gestionnaires de l'événement.

### Changé
- Les primitives `Sync` (`mutex`, `semaphore`, `barrier`, `signal`) ont un
  affichage lisible (`<Sync.mutex>`) au lieu du repr Python brut.
- `pyproject.toml` : licence déclarée en chaîne SPDX (`license = "MIT"`) —
  conforme à PEP 639 (l'ancienne table sera refusée par setuptools après 2027).

## [0.26.0] — Deep learning, graphiques, tortue, fenêtres, MongoDB

### Ajouté — nouveaux namespaces natifs
- **`NN`** (deep learning) : perceptron multicouche **en pur Python** (aucune
  dépendance requise). `new([entrées, cachées…, sorties])`, `train`
  (rétropropagation), `predict`, `loss`, `layers`. Apprend par ex. le XOR.
- **`Chart`** : graphiques rendus en **SVG** sans dépendance — `bar`, `line`,
  `pie`, `scatter`, `save`.
- **`Turtle`** : graphisme tortue → SVG — `new`, `forward`/`backward`,
  `left`/`right`, `penUp`/`penDown`, `goto`, `setColor`/`setWidth`, `toSVG`,
  `save`.
- **`Window`** : fenêtres graphiques via **Tkinter** (bibliothèque standard) —
  `new`, `label`, `button` (clic → fonction Oktopios), `entry`/`entryValue`,
  `alert`, `run`, `close`.
- **`Mongo`** : MongoDB via `pymongo` (extra `pip install oktopios[mongo]`) —
  `connect`, `database`, `collection`, `insert`/`insertMany`, `find`/`findOne`,
  `update`/`updateMany`, `delete`/`deleteMany`, `count`, `drop`, `close`.
  Message clair si `pymongo` absent.

### Extras
- Nouveaux extras optionnels : `mongo` (pymongo) et `nn` (numpy, accélération
  facultative — `NN` fonctionne sans). `all` les inclut.

## [0.25.0] — Structures de données, algorithmes, événements, synchronisation

### Ajouté — nouveaux namespaces natifs (bibliothèque standard)
- **`Graph`** : graphes orientés/non orientés. `new`, `addNode`, `addEdge`,
  `nodes`, `neighbors`, `edges`, `weight`, `bfs`, `dfs`, **`shortestPath`**
  (Dijkstra), `distance`, **`topoSort`** (tri topologique), `hasCycle`,
  `components` (composantes connexes).
- **`Tree`** : arbre binaire de recherche. `new`, `insert`, `contains`,
  `remove`, `size`, `height`, `min`, `max`, et les parcours du livre —
  **`prefix`/`infix`/`postfix`** (préfixe/infixe/postfixe) et **`levelOrder`**
  (parcours en largeur), avec alias EN (`preorder`/`inorder`/`postorder`/`bfs`).
- **`Algo`** : tris et recherches non destructifs — `bubbleSort`,
  `selectionSort`, `insertionSort`, `quickSort`, `mergeSort`, `countingSort`,
  `radixSort`, `linearSearch`, `binarySearch`, `isSorted`.
- **`Event`** : émetteur d'événements façon Node.js — `create`, `on`, `once`,
  `emit` (appelle les gestionnaires Oktopios), `off`, `names`,
  `listenerCount`, `clear`.
- **`Sync`** : primitives de synchronisation pour les sections `parallel` —
  `mutex`/`lock`/`unlock`/`tryLock`, `rlock`, `semaphore`/`acquire`/`release`,
  `barrier`/`wait`, et `signal`/`set`/`clear`/`isSet`/`waitSignal`
  (« attente et signal »).

### Changé
- **`okp --native`** (et `--native-json`/`--native-markdown`) liste désormais
  l'ensemble **complet** des namespaces, y compris ceux liés à l'exécution
  (`matrix`, `Event`, agents…) : 646 entrées dans 63 modules.

## [0.24.1] — Aide CLI `okp` à jour + lien du site

### Changé
- **`okp --help` / `-h`** : aide remise à jour — ajout des commandes manquantes
  (`--types-json`/`-tj`, alias `-tu` de `--types-used`, REPL lancé sans
  argument) et affichage de la version en tête.
- **Lien du site** d'apprentissage ajouté dans l'aide et dans `okp --doc` :
  **https://oktopios.ssafir.com** (remplace l'ancien `oktopios.dev (à venir)`).
- `okp --doc` : exemple de boucle corrigé (`for (...)` au lieu de l'ancienne
  syntaxe `loop (...)`).

## [0.24.0] — `switch` multi-valeurs & `case x:`, module `matrix` (section 2 fin)

### Ajouté
- **`switch` à valeurs multiples** : `case "a", "b", "c" { ... }` — plusieurs
  valeurs partagent le même bloc (point 2.3).
- **Syntaxe `case x:` (deux-points)** : `case 1: return "lundi"` sans accolades,
  le corps va jusqu'au prochain `case`/`default`/`}` (pas de « fall-through ») ;
  fonctionne aussi pour `default:` (point 2.4). Les formes `case x { }` et
  `case (x) { }` restent valides.
- **Module natif `matrix`** (minuscule, conforme au README) : aligne le code et
  la documentation (point 2.13).
  - clairsemé : `matrix.new(shape)`, `set`, `get`, `link`, `traverse(coord,
    "bfs"/"dfs")`, `detectCycle` ;
  - dense : `matrix.new(shape, true)`, `set`, `get`, `add`, `tensor`,
    `contract`, `shape`.

## [0.23.0] — Bibliothèque standard : Csv, String.join, Fmt.plural, Text (section 3)

### Corrigé
- **`Csv.stringify` / `Csv.write`** acceptent une liste de maps (les clés
  deviennent les colonnes) — plus d'erreur `'function' object has no attribute
  'keys'` (point 3.1). `Csv.write` réutilise désormais `Csv.stringify`.
- **`String.join(liste, sep)`** suit l'ordre documenté (liste d'abord) et
  renvoie `"a, b, c"`. L'ancien ordre `String.join(sep, liste)` reste accepté
  (détection automatique de l'argument qui est la liste) — point 3.2.
- **`Fmt.plural`** : un mot terminé par `s`/`x`/`z` est invariable au pluriel
  (`Fmt.plural(3, "bras")` → `"3 bras"`, plus `"3 brass"`) — point 3.4.
- **`AdaptiveEngine.run`** sans serveur Ollama : délai de connexion court
  (≈2 s) et aucune reprise avant l'heuristique de repli, au lieu de bloquer
  plus de 8 s (point 3.6).

### Ajouté
- **`Text.capitalize`** (alias de `String.capitalize`) pour harmoniser les deux
  namespaces (point 3.5).

## [0.22.0] — `Hash.hmacB64url` + base64url sans remplissage (JWT conforme RFC)

### Ajouté / Changé
- **`Hash.hmacB64url(cle, message, algo?)`** : HMAC des **octets bruts** encodés
  en base64url **sans remplissage** — exactement la signature attendue d'un JWT
  HS256 (RFC 7515). Permet au framework de produire des jetons acceptés par
  jwt.io, PyJWT, jsonwebtoken, etc. (point 5.1 du rapport Oktopios Learn).
- **`Hash.b64urlEncode`** ne conserve plus le remplissage `=` (base64url
  canonique, RFC 4648 §5). `Hash.b64urlDecode` recolle le padding au besoin, donc
  l'aller-retour reste correct.

## [0.21.0] — do/until, Math.pi, Enum.values, classe abstraite (section 2 suite)

### Ajouté / Corrigé
- **`do { ... } until (cond)`** : boucle exécutée au moins une fois, répétée tant
  que la condition est fausse (`break`/`continue` gérés).
- **Constantes de namespace** : `Math.pi`, `Math.e`, `Math.tau`, `Math.inf`
  (accès sans parenthèses à une valeur d'un namespace natif).
- **`Enum.values()`** (et `names()`) : liste les membres d'un `enum`.
- **`new` sur une classe `abstract`** : message clair « classe abstraite, non
  instanciable » au lieu de « classe introuvable ».
- **`__matches__` sans `else`** : message clair, et **plus aucun blocage**
  (point 2.11 — vérifié sur motifs `in`/`matches`).

---

## [0.20.1] — `not in` dans les expressions générales

### Corrigé
- **`x not in liste`** fonctionne désormais partout (conditions et affectations),
  pas seulement dans le pattern matching : `NOT_IN` est géré au même niveau que
  `in` dans `parse_equality`. Complète le point 1.2 du rapport Oktopios Learn.

---

## [0.20.0] — Constructions manquantes (rapport Oktopios Learn, section 2)

### Ajouté / Corrigé
- **Séquences d'échappement** dans les chaînes : `"a \" b"`, `\n`, `\t`… (le
  lexer s'arrêtait au premier `"`).
- **Commentaires multi-lignes** `/* ... */` (y compris en milieu de ligne).
- **Littéral caractère** `'a'` (type `char`, traité comme une chaîne d'un
  caractère).
- **Indexation des chaînes** : `s[0]` renvoie le caractère.
- **Fonctions globales** `len(x)`, `range(n[, fin[, pas]])`, `type(x)` (alias des
  namespaces `Size_STR`/`Size_T`/`Type`).
- Types de retour conteneurs `int[]`/`string[]` (déjà en 0.19.0).

---

## [0.19.0] — Corrections de syntaxe de base (rapport Oktopios Learn)

### Corrigé
- **Opérateurs logiques `and` / `or` / `not`** utilisables dans toute expression
  et condition : ajout des niveaux de précédence `or < and < not < comparaison`
  (parseur) et évaluation à court-circuit de `and` + `not` unaire (interpréteur).
  `a > 2 and a < 10`, `x or y`, `not a > 7` fonctionnent enfin.
- **`return { ... }`** (littéral de map) renvoyait `null` : `DictLiteral` hérite
  de `dict` et était « falsy » ; on teste désormais `is not None`.
- **Types de retour conteneurs** : `map` ≡ `dict`, et `list` ≡ `array` ≡ `T[]`
  (`int[]`, `string[]`…) acceptés.
- **`continue` dans un `for (init; cond; incrément)`** : l'incrément s'exécute
  désormais à chaque tour (nouveau nœud `ForCStmt`) — plus de boucle infinie.
- **`f"{this.champ}"`** dans une méthode : le parseur d'interpolation autorise
  `this` (validation « hors instance » reportée à l'exécution) ; coquille `thi`
  → `this` corrigée.

---

## [0.18.0] — `Hash.pbkdf2` (hachage de mot de passe)

### Ajouté
- `Hash.pbkdf2(password, salt, iterations?)` — dérivation PBKDF2-HMAC-SHA256
  (hex), adaptée au hachage de mots de passe : lente et paramétrable
  (100000 itérations par défaut), bien plus résistante au bruteforce qu'un
  simple SHA-256. Utilisée par l'authentification du framework (≥ 0.15.0).

---

## [0.17.1] — Serveur HTTP multi-thread

### Changé
- `Server.run` utilise désormais un serveur **multi-thread**
  (`ThreadingHTTPServer`) : les requêtes concurrentes sont traitées en parallèle
  au lieu d'être sérialisées (prod-ready, derrière un reverse-proxy).

---

## [0.17.0] — Boucles de gabarits `{{#each}}`

### Ajouté
- Le namespace `Template` gère désormais les **boucles** :
  `{{#each liste}} … {{/each}}`. À l'intérieur, les `{{champ}}` référencent
  l'élément courant (clés d'une map ou champs d'un objet), `{{this}}` l'élément
  lui-même (listes de scalaires), et les variables externes restent accessibles.
  Les boucles sont **imbriquables**. Sans `#each`, le comportement est inchangé.

---

## [0.16.1] — `okp --version` affiche la vraie version

### Corrigé
- `okp --version` affichait « 0.1.0 » (codé en dur) car `metadata/version.txt`
  n'est pas embarqué dans le wheel. La version est désormais lue depuis les
  **métadonnées du paquet installé** (`importlib.metadata`), avec repli sur
  `metadata/version.txt` (arbre source).

---

## [0.16.0] — Concaténation de listes indexable

### Corrigé

- Le résultat d'une **concaténation de listes** (`liste + [x]`, motif
  d'accumulation très courant) était une liste Python brute **non indexable** :
  `resultat[0]` levait « Type non indexable : list ». Désormais `+` sur deux
  listes renvoie une liste native indexable, et l'accès par index accepte aussi
  toute liste/tuple Python. Débloque notamment `Repo.hydrate` de l'ORM
  (`findBy(...)[0]`).

---

## [0.15.0] — `execSQL` renvoie le nouvel id sur INSERT

### Changé

- `DataImport.execSQL(db, sql, params)` renvoie désormais, pour un **INSERT**,
  l'identifiant de la ligne créée (`lastrowid`) au lieu du simple nombre de
  lignes affectées. Permet à un ORM de renvoyer le nouvel id depuis `save`
  (ex. rediriger vers `/articles/:id` après création). UPDATE / DELETE / CREATE
  renvoient toujours le `rowcount` ; SELECT / PRAGMA la liste des lignes.

---

## [0.14.0] — En-têtes de requête HTTP & correctif `String.split`

### Ajouté

- Le map de requête passé aux contrôleurs du namespace `Server` expose désormais
  **`headers`** (map des en-têtes HTTP, noms en minuscules). Permet de lire un
  cookie, un `Authorization: Bearer ...`, etc. — base de l'authentification du
  framework (`oktopios-framework` ≥ 0.7.0).

### Corrigé

- `String.split(s, sep)` renvoyait une liste Python brute **non indexable**
  (`parts[0]` levait « Type non indexable : list »). Elle renvoie maintenant une
  liste native indexable, cohérente avec `Regex.split`. L'itération reste
  inchangée.

---

## [0.13.0] — Correctif : assignation depuis un appel de fonction

### Corrigé

- `x = unAppel(...)` (réassigner une variable depuis le résultat d'un **appel de
  fonction**, y compris dans une boucle) produisait une erreur
  « Expression non supporté : None ». Le parseur gère désormais tout type
  d'expression en partie droite d'une assignation (fallback générique).
  Débloque notamment les pipelines du type `resp = middleware(req, resp)`.

---

## [0.12.0] — Serveur HTTP natif & routing (namespace `Server`)

### Ajouté

**Namespace `Server` — serveur HTTP natif (stdlib `http.server`, aucune dépendance)**

- `Server.get/post/put/delete(path, handler)` et `Server.route(method, path, handler)` —
  enregistre une route ; `path` accepte des `:params` (ex. `/users/:id`)
- `Server.run(port, host?)` — démarre le serveur (bloquant) ; chaque requête appelle
  le contrôleur Oktopios avec un map `{method, path, query, params, body}` et renvoie
  sa réponse : une chaîne (→ `text/html`), ou un map `{status, headers, body}` /
  `{json: ...}` (→ `application/json`). Route inconnue → 404.
- `Server.routes()` — liste des routes enregistrées

C'est le **« C » de MVC** : la base du pilier routing du framework
(`oktopios-framework`), aux côtés du Modèle (ORM) et de la Vue (Template).

### Corrigé

- Le type de retour `any` (et `object`) accepte désormais **toute valeur** sur une
  fonction libre (avant : rejeté s'il ne correspondait pas exactement au type
  renvoyé) — indispensable aux contrôleurs qui renvoient des maps.

---

## [0.11.0] — Messages d'erreur intelligents : « Vouliez-vous dire ? »

### Ajouté

**Suggestions automatiques dans les erreurs de nom** (nouveau module `vm/suggestions.py`, stdlib uniquement)

Quand un nom est introuvable, l'interpréteur propose désormais le candidat le plus proche
(distance de Levenshtein, insensible à la casse, seuil adapté à la longueur du nom) :

- **Variable inconnue** → cherche parmi les variables visibles, fonctions, classes et constructeurs natifs
- **Fonction inconnue** → inclut aussi les mots-clés du langage (`pritn` → `print`)
- **Fonction de namespace inexistante** → `Text.slugfy` → *Vouliez-vous dire 'slugify' ?*
  (auparavant : un `KeyError` brut et peu lisible)
- **Namespace natif non injecté** → rappel explicite : *ajoutez 'inject Text' en début de fichier*
- **Namespace mal orthographié** → `Txt` → *Vouliez-vous dire 'Text' ?*

```okp
var compteur = 3
print(compter)
// [Erreur] Variable ou fonction inconnue : compter ... — Vouliez-vous dire 'compteur' ?

inject Text
print(Text.slugfy("Bonjour"))
// [Erreur] Fonction 'slugfy' inexistante dans le namespace 'Text' — Vouliez-vous dire 'slugify' ?
```

Aucune suggestion n'est affichée si aucun nom n'est suffisamment proche (pas de bruit).

### Tests
- 5 nouveaux tests (`test_suggestion_*`, `test_closest_name_unitaire`) — 157 tests au total.

### Note de publication
- La 0.10.0 (namespace `Text`) n'avait pas été poussée ni publiée : elle est incluse dans cette release.

---

## [0.10.0] — Namespace `Text` — manipulation avancée de chaînes

### Ajouté

**Namespace `Text` — 17 fonctions de traitement de texte (stdlib uniquement : `unicodedata`, `textwrap`, `re`)**

**Conversion de casse** (comprend camelCase, snake_case, kebab-case, espaces et accents)
- `Text.slugify(s, sep?)` — slug URL (`"Élève à l'école !"` → `"eleve-a-l-ecole"`)
- `Text.camel(s)`, `Text.pascal(s)`, `Text.snake(s)`, `Text.kebab(s)`, `Text.title(s)`

**Nettoyage**
- `Text.removeAccents(s)` — supprime les diacritiques (`"Élève"` → `"Eleve"`)
- `Text.words(s)` — découpe une chaîne en mots (`"maVariableHTTP"` → `[ma, Variable, HTTP]`)

**Comparaison floue**
- `Text.levenshtein(a, b)` — distance d'édition
- `Text.similarity(a, b)` — similarité normalisée entre 0.0 et 1.0
- `Text.closest(word, candidates)` — suggestion « vouliez-vous dire ? »

**Mise en forme & analyse**
- `Text.wrap(s, width?)` — retour à la ligne automatique (liste de lignes)
- `Text.reverse(s)`, `Text.initials(s)`, `Text.mask(s, visible?, char?)`
- `Text.wordCount(s)`, `Text.isPalindrome(s)` (ignore casse, accents et ponctuation)

```okp
inject Text

print(Text.slugify("Bonjour le Monde !"))            // bonjour-le-monde
print(Text.snake("maVariableHTTP"))                  // ma_variable_http
print(Text.closest("pritn", ["print", "input"]))     // print
print(Text.mask("4970123412341234", 4))              // ************1234
print(Text.isPalindrome("Ésope reste ici et se repose"))  // true
```

### Corrigé
- `setup.py` resynchronisé sur la version du paquet (était resté à 0.7.0).

### Tests
- 3 nouveaux tests d'intégration (`test_text_*`) — 152 tests au total.

---

## [0.9.0] — Namespace `Zip` — archives ZIP natives

### Ajouté

**Namespace `Zip` — 9 fonctions pour créer et manipuler des archives ZIP (stdlib uniquement, aucune dépendance)**

Toutes les fonctions utilisent uniquement la bibliothèque standard Python (`zipfile`, `io`) —
aucun `pip install` supplémentaire n'est requis.

**Création**
- `Zip.create(path, files)` — crée une archive ZIP à `path` ; chaque entrée de `files` est un chemin ou un map `{src, dest}` pour renommer à la volée ; retourne le nombre de fichiers ajoutés

**Inspection**
- `Zip.list(path)` — retourne la liste des noms de fichiers présents dans l'archive
- `Zip.info(path, name)` — retourne un map avec les métadonnées d'une entrée (`name`, `size`, `compressed`, `date`, `time`, `crc`)
- `Zip.isValid(path)` — vérifie si un fichier est une archive ZIP valide

**Lecture**
- `Zip.read(path, name)` — lit le contenu textuel (UTF-8) d'un fichier dans l'archive sans l'extraire

**Extraction**
- `Zip.extract(path, dest)` — extrait tous les fichiers dans le dossier de destination
- `Zip.extractFile(path, name, dest)` — extrait un seul fichier nommé

**Modification**
- `Zip.add(path, src, dest?)` — ajoute un fichier à une archive existante (la crée si absente)
- `Zip.remove(path, names)` — supprime une ou plusieurs entrées de l'archive par nom

```okp
inject Zip

// --- Créer une archive ---
Zip.create("rapport.zip", ["rapport.txt", "data.csv"])
// Avec renommage
Zip.create("bundle.zip", [
    { src: "dist/app.js", dest: "app.js" },
    { src: "dist/style.css", dest: "style.css" }
])

// --- Inspecter ---
var fichiers = Zip.list("rapport.zip")
print(fichiers)           // [rapport.txt, data.csv]

var meta = Zip.info("rapport.zip", "rapport.txt")
print(meta.size)          // taille originale en octets
print(meta.date)          // ex. "2026-09-18"

print(Zip.isValid("rapport.zip"))   // true

// --- Lire sans extraire ---
var contenu = Zip.read("rapport.zip", "rapport.txt")
print(contenu)

// --- Extraire ---
Zip.extract("rapport.zip", "sortie/")
Zip.extractFile("rapport.zip", "data.csv", "sortie/")

// --- Modifier ---
Zip.add("rapport.zip", "extra.txt")
Zip.remove("rapport.zip", "rapport.txt")
Zip.remove("rapport.zip", ["data.csv", "extra.txt"])
```

---

## [0.8.0] — Namespace `Template` — gabarits de chaînes natifs

### Ajouté

**Namespace `Template` — 7 fonctions de rendu de gabarits (stdlib uniquement, aucune dépendance)**

Toutes les fonctions utilisent uniquement la bibliothèque standard Python (`re`) —
aucun `pip install` supplémentaire n'est requis.

La syntaxe des gabarits est inspirée des moteurs courants (Mustache, Twig, Django) :
`{{variable}}` pour substituer une valeur, `{{variable|valeur_par_défaut}}` pour définir
un repli quand la variable est absente.

**Rendu en mémoire**
- `Template.render(template, vars)` — rend un gabarit (string) en remplaçant `{{var}}` / `{{var|défaut}}` par les valeurs du map `vars` ; variables manquantes → chaîne vide
- `Template.partial(template, vars)` — rendu partiel : les variables manquantes restent sous la forme `{{var}}` (utile pour les gabarits à plusieurs passes)

**Lecture/écriture de fichiers**
- `Template.fromFile(path, vars)` — charge un fichier gabarit et le rend avec `vars`
- `Template.toFile(template, path, vars)` — rend un gabarit (string) et écrit le résultat dans `path`
- `Template.fileToFile(tplPath, outPath, vars)` — charge un fichier gabarit, rend, et écrit dans un fichier de sortie

**Inspection et utilitaires**
- `Template.vars(template)` — retourne la liste ordonnée (sans doublons) des variables présentes dans le gabarit
- `Template.strip(template)` — supprime tous les marqueurs `{{…}}` du gabarit (retourne le texte nu)
- `Template.escape(s)` — échappe `{{` et `}}` pour qu'ils ne soient pas interprétés comme marqueurs

```okp
inject Template

// --- Rendu simple ---
var tpl = "Bonjour {{prenom}} {{nom}} !"
var vars = { prenom: "Ali", nom: "Mouanwiya" }
print(Template.render(tpl, vars))
// Bonjour Ali Mouanwiya !

// --- Valeur par défaut ---
var tpl2 = "Langue : {{lang|fr}}"
print(Template.render(tpl2, {}))     // Langue : fr
print(Template.render(tpl2, { lang: "en" }))  // Langue : en

// --- Gabarit HTML (génération de mail) ---
var html = "<h1>Bienvenue {{prenom}}</h1><p>Votre code : <b>{{code}}</b></p>"
var contenu = Template.render(html, { prenom: "Alice", code: "OKTO-2026" })
File.write("email.html", contenu)

// --- Depuis un fichier gabarit ---
// fichier rapport.tpl.txt :
//   Rapport du {{date}}
//   Auteur : {{auteur}}
//   Score  : {{score|N/A}}
var rapport = Template.fromFile("rapport.tpl.txt", { date: "2026-09-13", auteur: "Bob" })
print(rapport)
// Rapport du 2026-09-13
// Auteur : Bob
// Score  : N/A   ← valeur par défaut

// --- Rendu partiel (multi-passes) ---
var tpl3 = "{{salut}}, {{prenom}} ! Bienvenue dans {{app}}."
var passe1 = Template.partial(tpl3, { salut: "Bonjour" })
// passe1 = "Bonjour, {{prenom}} ! Bienvenue dans {{app}}."
var passe2 = Template.render(passe1, { prenom: "Eve", app: "Oktopios" })
print(passe2)   // Bonjour, Eve ! Bienvenue dans Oktopios.

// --- Inspection ---
var vars_list = Template.vars("{{nom}} a {{age}} ans ({{ville|Paris}})")
print(vars_list)   // [nom, age, ville]

// --- Nettoyage ---
print(Template.strip("{{titre}} — {{sous_titre}}"))   // " — "

// --- Écriture directe dans un fichier ---
Template.toFile("Bonjour {{prenom}} !", "sortie.txt", { prenom: "Claude" })

// --- Gabarit fichier → fichier ---
Template.fileToFile("facture.tpl.html", "facture_client.html", {
    client:  "Acme Corp",
    montant: "1 234,56 €",
    date:    "2026-09-13"
})
```

---

## [0.7.0] — Modules installables (paquets pip découvrables)

### Ajouté

- Les chemins de recherche de modules incluent désormais **`sys.path`
  (site-packages)** et la variable d'environnement **`OKTOPIOS_PATH`** (façon
  `PYTHONPATH`, dossiers séparés par `os.pathsep`).
- `use "paquet/module.okp"` (et les imports) résolvent aussi via ces chemins.

Concrètement, un paquet Oktopios **installé par pip** devient utilisable
directement — c'est la brique qui permet un écosystème à 3 couches façon
Django/Symfony : **langage `oktopios` → `oktopios-orm` → `oktopios-framework`**,
chaque couche installable séparément (`pip install oktopios-orm`).

---

## [0.6.0] — Réflexion des types de champs (support des migrations ORM)

### Ajouté

- `Type.fieldType(x, "champ")` — type déclaré d'un champ (`"int"`, `"string"`,
  `"float"`, `"bool"`…), ou `null`.
- `Type.fieldTypes(x)` — map `{ champ: type déclaré }`.

Ces primitives permettent de **générer un schéma SQL** depuis un modèle décoré
(migrations : `int → INTEGER`, `string → TEXT`, `float → REAL`…). Elles sont la
dernière brique du langage requise par le projet **oktopios-framework** (couche
ORM avec migrations, relations et query-builder, écrite en Oktopios).

---

## [0.5.0] — Décorateurs / annotations (ORM déclaratif complet)

Dernier maillon pour un ORM complet : les **décorateurs**. Modèle « annotation »
(façon Java) — ils attachent des métadonnées lues par réflexion, sans invoquer
de fonction.

### Ajouté

- **Syntaxe décorateur** `@Nom` et `@Nom(arg, ...)` :
  - sur une **classe** : `@Entity("users")`
  - sur un **champ** : `@Id`, `@Column("nom_colonne")`
- **Lecture par réflexion** (namespace `Type`) :
  - `Type.annotations(x)` — map `{ décorateur: [args] }` de la classe
  - `Type.annotation(x, "Entity")` — args d'un décorateur de classe (ou `null`)
  - `Type.hasAnnotation(x, "Entity")` — présence
  - `Type.fieldAnnotation(x, "champ", "Column")` — args d'un décorateur de champ (ou `null`)
- Token `@` ajouté au lexer.

### Exemple

`docs/examples/orm_decorators.okp` — ORM **déclaratif** : la table vient de
`@Entity`, les colonnes de `@Column`, la clé primaire de `@Id`, le tout lu à
l'exécution par réflexion.

### Note

Les décorateurs sont des **annotations** (métadonnées), pas des décorateurs-
fonctions : ils ne remplacent pas la classe/méthode décorée, ils l'étiquettent.

---

## [0.4.1] — Mots réservés utilisables comme noms (ergonomie ORM/SQL)

### Changé

- Les **mots réservés** (`from`, `count`, `cols`, `rows`, `new`, `by`…) peuvent
  désormais servir de **noms de champ, de méthode, de paramètre** et de
  **membre** (après `.`). On peut donc écrire une API ORM/SQL naturelle :
  `fun from(...)`, un champ `count`, `query.from("users").count`, etc.
  (mots-clés contextuels : autorisés uniquement dans ces positions non ambiguës).

### Limite

- La **lecture nue** d'un mot réservé dans une expression reste interdite
  (`return from + count`) : ces mots gardent leur rôle de mots-clés dans les
  boucles spéciales (`spiral … from`, `sectors … count`, `… by …`). Les champs
  concernés s'utilisent via `this.count` / accès membre / réflexion — ce que
  fait l'ORM.

---

## [0.4.0] — Réflexion & fondations ORM

Cette version dote Oktopios des briques nécessaires pour écrire un **ORM
générique** (mapper objet ⇆ table) directement en Oktopios — voir
`docs/examples/orm.okp` (un `Repo` unique qui fonctionne pour tout modèle).

### Ajouté

**Réflexion sur les objets (namespace `Type`)** — inspecter/manipuler les champs
d'une instance à l'exécution, sans les coder en dur :
- `Type.isObject(x)` — vrai si `x` est une instance de classe
- `Type.className(x)` — nom de la classe (ex. `"User"`)
- `Type.fields(x)` — liste des noms de champs
- `Type.get(x, nom)` / `Type.set(x, nom, valeur)` — lecture/écriture par nom dynamique
- `Type.has(x, nom)` — présence d'un champ
- `Type.toMap(x)` — instance → `map { champ: valeur }` (entité → ligne)
- `Type.create(nom, ...)` — **instancie une classe par son nom**. Sans argument :
  instance « nue » (constructeur non exécuté) destinée à l'hydratation (ligne → objet) ;
  avec arguments : construction normale.

**SQL robuste (`DataImport.execSQL`)** — exécution paramétrée avec `commit` :
- `execSQL(db, "UPDATE … WHERE … = ?", [valeurs])` — UPDATE/DELETE/CREATE (renvoie le nombre de lignes affectées)
- `execSQL(db, "SELECT … = ?", [valeurs])` — SELECT sûr (anti-injection, renvoie une liste de `map`)

**Exemple** : `docs/examples/orm.okp` — mini-ORM de référence (`save` générique par
réflexion, `all`/`findBy` avec hydratation en objets typés, `remove`).

### Corrigé

- **Passage d'une liste ou d'une map en argument d'une fonction/méthode
  utilisateur** provoquait un crash à la résolution de signature
  (`get_type_name` renvoyait l'objet brut au lieu de `"list"`/`"map"`). Corrigé :
  un nom de type est désormais toujours renvoyé. Débloque notamment les appels
  du type `repo.hydrater(lignes)`.

### Limites connues (pistes pour la suite)

- Pas encore de **décorateurs** déclaratifs (`@Entity`, `@Column`) — le mapping se
  fait par convention/réflexion.
- Certains noms SQL courants sont des **mots réservés** (`from`, `count`, `rows`,
  `cols`, `new`…) et ne peuvent pas servir d'identifiants ; l'API de l'ORM est
  conçue pour les éviter.

---

## [0.3.1] — Namespace `Log` — journalisation structurée

### Ajouté

**Namespace `Log` — 12 fonctions de journalisation horodatée (stdlib uniquement, aucune dépendance)**

Toutes les fonctions utilisent uniquement la bibliothèque standard Python (`time`, `os`, `re`) —
aucun `pip install` supplémentaire n'est requis. `colorama` (déjà inclus) est utilisé
pour la colorisation de la sortie console.

**Niveaux de log** (du plus verbeux au plus critique)
- `Log.debug(msg)` — diagnostics de développement (cyan)
- `Log.info(msg)` — informations générales (vert)
- `Log.warn(msg)` — avertissements non bloquants (jaune)
- `Log.error(msg)` — erreurs récupérables (rouge)
- `Log.fatal(msg)` — erreurs critiques (rouge vif)

**Persistance dans un fichier**
- `Log.toFile(path, level, msg)` — écrit un message dans un fichier de log (sans codes ANSI)

**Configuration globale**
- `Log.setLevel(level)` — définit le niveau minimum : seuls les messages `>= level` sont affichés
- `Log.configure(file?, level?, fmt?)` — configure en une fois le fichier, le niveau et le format
- `Log.clear(path?)` — vide le fichier de log configuré (ou un chemin explicite)

**Utilitaires**
- `Log.timestamp()` — retourne le timestamp courant au format `YYYY-MM-DD HH:MM:SS`
- `Log.levels()` — retourne la liste ordonnée des niveaux disponibles

**Format par défaut** : `[LEVEL] YYYY-MM-DD HH:MM:SS — message`

Le format est personnalisable via `Log.configure(fmt="{level} | {ts} | {msg}")`.

```okp
inject Log

// Messages simples par niveau
Log.debug("Connexion à la base de données...")
Log.info("Serveur démarré sur le port 8080")
Log.warn("Mémoire disponible faible (< 20 %)")
Log.error("Timeout lors de la requête HTTP")
Log.fatal("Corruption détectée dans le fichier de données")

// Filtrer par niveau (ne montre que WARN et au-dessus)
Log.setLevel("WARN")
Log.debug("Ce message est silencieux")  // ignoré
Log.warn("Celui-ci s'affiche")          // affiché

// Activer la persistance dans un fichier
Log.configure(file = "app.log", level = "INFO")
Log.info("Ce message s'affiche ET est écrit dans app.log")
Log.error("Erreur critique aussi persistée")

// Format personnalisé
Log.configure(fmt = "{level} | {ts} | {msg}")
Log.info("Format personnalisé !")   // INFO | 2026-09-10 12:00:00 | Format personnalisé !

// Écriture directe dans un fichier (sans passer par configure)
Log.toFile("audit.log", "INFO", "Connexion utilisateur Alice")
Log.toFile("audit.log", "WARN", "Tentative de connexion échouée")

// Timestamp courant
print(Log.timestamp())   // ex. "2026-09-10 12:00:00"

// Niveaux disponibles
print(Log.levels())      // [DEBUG, INFO, WARN, ERROR, FATAL]

// Vider le fichier de log
Log.clear("app.log")

// Combiné avec Color pour des alertes personnalisées
inject Color
Log.configure(level = "DEBUG")
Log.info("Rapport : " + Color.bold("42 erreurs trouvées"))
```

---

## [0.3.0] — Namespace `Url` — manipulation d'URLs

### Ajouté

**Namespace `Url` — 13 fonctions de manipulation d'URLs (stdlib uniquement, aucune dépendance)**

Complément naturel du namespace `Http` : analysez, construisez et encodez vos URLs
directement en Oktopios. Toutes les fonctions utilisent `urllib.parse` de la
bibliothèque standard Python — aucun `pip install` supplémentaire n'est requis.

**Analyse**
- `Url.parse(url)` — parse une URL en map de composantes `{ scheme, host, port, path, query, fragment, netloc, username, password }`
- `Url.scheme(url)` — extrait le schéma (`"https"`, `"ftp"`, …)
- `Url.host(url)` — extrait le nom d'hôte (sans port)
- `Url.port(url)` — extrait le port (`null` si absent)
- `Url.path(url)` — extrait le chemin (`"/api/v1/users"`)
- `Url.query(url)` — extrait la query string brute (`"a=1&b=2"`)
- `Url.fragment(url)` — extrait le fragment (`"section-3"`)

**Construction**
- `Url.build(parts)` — reconstruit une URL depuis un map de composantes
- `Url.join(base, url)` — résout une URL relative par rapport à une base (RFC 3986)

**Encodage**
- `Url.encode(s)` — percent-encode une chaîne (`"hello world"` → `"hello%20world"`)
- `Url.decode(s)` — décode une chaîne percent-encodée
- `Url.encodeQuery(params)` — encode un map en query string (`{a:1, b:2}` → `"a=1&b=2"`)
- `Url.decodeQuery(qs)` — décode un query string en map Oktopios

```okp
inject Url
inject Http

// Analyser une URL
var parts = Url.parse("https://api.example.com:8080/v1/search?q=oktopios&lang=fr#results")
print(parts.scheme)    // https
print(parts.host)      // api.example.com
print(parts.port)      // 8080
print(parts.path)      // /v1/search
print(parts.query)     // q=oktopios&lang=fr
print(parts.fragment)  // results

// Décoder les paramètres de requête
var params = Url.decodeQuery(parts.query)
print(params.q)        // oktopios
print(params.lang)     // fr

// Construire une URL depuis des composantes
var url = Url.build({ scheme: "https", host: "api.example.com", path: "/v1/users", query: "active=true" })
print(url)   // https://api.example.com/v1/users?active=true

// Construire une query string depuis un map
var qs = Url.encodeQuery({ name: "Ali Mouanwiya", page: 1, limit: 20 })
print(qs)   // name=Ali+Mouanwiya&page=1&limit=20

// Percent-encoding
print(Url.encode("hello world & co"))   // hello%20world%20%26%20co
print(Url.decode("hello%20world"))      // hello world

// URL relative → absolue
print(Url.join("https://example.com/a/b/", "../c"))   // https://example.com/a/c
print(Url.join("https://example.com/page", "/api"))   // https://example.com/api

// Combiné avec Http
var base = "https://api.github.com/repos/ALISOULEMOUANWIYA/oktopios"
var resp = Http.get(base)
var data = Http.json(resp)
var homepage = data.homepage
print(Url.host(homepage))   // ex: "oktopios.dev"
```

---

## [0.2.9] — Namespace `Color` — colorisation du terminal

### Ajouté

**Namespace `Color` — 25 fonctions de colorisation ANSI (colorama, déjà inclus)**

Coloriez vos sorties terminal directement depuis Oktopios, sans aucune dépendance
supplémentaire. `colorama` est déjà une dépendance cœur d'Oktopios. Sur Windows,
la traduction des codes ANSI est automatique grâce à colorama.

**Couleurs de premier plan** (8 couleurs normales + 7 variantes vives)
- `Color.red(s)`, `Color.green(s)`, `Color.blue(s)`, `Color.yellow(s)`, `Color.cyan(s)`, `Color.magenta(s)`, `Color.white(s)`, `Color.black(s)`
- `Color.bred(s)`, `Color.bgreen(s)`, `Color.bblue(s)`, `Color.byellow(s)`, `Color.bcyan(s)`, `Color.bmagenta(s)`, `Color.bwhite(s)` — variantes lumineuses (bright)

**Arrière-plans** (7 couleurs)
- `Color.bgRed(s)`, `Color.bgGreen(s)`, `Color.bgBlue(s)`, `Color.bgYellow(s)`, `Color.bgCyan(s)`, `Color.bgMagenta(s)`, `Color.bgWhite(s)`

**Styles typographiques**
- `Color.bold(s)` — texte en gras / lumineux
- `Color.dim(s)` — texte atténué (dim)

**Utilitaires**
- `Color.reset()` — retourne la séquence de réinitialisation ANSI (`\x1b[0m`)
- `Color.strip(s)` — supprime tous les codes ANSI d'une chaîne (utile pour log fichier)
- `Color.length(s)` — longueur visible du texte (hors codes ANSI), pour alignement

```okp
inject Color

// Messages de log colorés
print(Color.green("[OK] ") + "Serveur démarré")
print(Color.yellow("[WARN] ") + "Mémoire faible")
print(Color.red("[ERR] ") + "Connexion refusée")

// Titres et mises en valeur
print(Color.bold(Color.cyan("=== Rapport Oktopios ===")))
print(Color.dim("Version 0.2.9 — 2026"))

// Arrière-plan pour alertes critiques
print(Color.bgRed(Color.bwhite(" ALERTE CRITIQUE ")))

// Tableau coloré
var statuts = ["OK", "WARN", "FAIL"]
for s in statuts {
    if s == "OK"   { print(Color.green(s)) }
    if s == "WARN" { print(Color.yellow(s)) }
    if s == "FAIL" { print(Color.red(s)) }
}

// Nettoyage pour l'écriture dans un fichier
var msg = Color.bold("Résultat") + " : 42"
File.write("rapport.txt", Color.strip(msg))   // stocke sans ANSI
print(Color.length(msg))   // longueur visible (sans les codes)
```

---

## [0.2.8] — Images visibles sur la page PyPI

### Corrigé

- **Les images du README ne s'affichaient pas sur PyPI.** PyPI ne résout pas
  les chemins d'images relatifs (`docs/media/...`) ; seules les URL absolues
  fonctionnent. Tous les `<img src>` du README pointent désormais vers les
  fichiers bruts sur GitHub
  (`https://raw.githubusercontent.com/ALISOULEMOUANWIYA/oktopios/main/...`),
  ce qui les rend visibles sur PyPI comme sur GitHub.

---

## [0.2.7] — Correction de `okp --native`

### Corrigé

- **`okp --native` (et `--native-markdown`) affichaient un tableau / document
  vide.** `NativeFuncs` stocke les fonctions natives directement
  (`{module: {nom: lambda|constante}}`) et non des dictionnaires de métadonnées ;
  la boucle n'ajoutait une ligne que `if isinstance(meta, dict)`, condition
  jamais vraie. Les deux commandes listent désormais chaque `module.nom` avec
  son type (`fonction` / `constante`) — **390 entrées dans 31 modules**.
- `cmd_native_markdown` : correction du repli `else {}` (dict vide) →
  `NativeFuncs`, qui vidait la génération du Markdown.

### Mise à jour

Déjà installé ? Mettez à jour avec :

```bash
pip install --upgrade oktopios
```

---

## [0.2.6] — Compatibilité élargie (Python 3.8+, Termux/Android)

### Changé

- **`requires-python` abaissé de `>=3.10` à `>=3.8`** — le cœur d'Oktopios
  n'utilise aucune fonctionnalité réservée à 3.9/3.10+. Oktopios s'installe
  désormais sur des Python plus anciens (utile sur Termux/Android et les
  environnements figés).
- **`psutil` déplacé des dépendances de base vers l'extra `[system]`.** C'était
  la seule dépendance de base à contenir une extension C (compilation requise,
  qui échouait souvent sur Termux). Le cœur est maintenant **100 % pur Python**
  (`colorama`, `tabulate`) et s'installe sans compilateur, partout.
  `System.uptime` / `System.memory_info` nécessitent `pip install oktopios[system]`
  (sinon ils renvoient `null`, comportement déjà géré). `[all]` inclut `[system]`.

### Ajouté

- Matrice CI étendue aux Python **3.8** et **3.9** (en plus de 3.10/3.11/3.12).
- Documentation Termux mise à jour (installation pure-Python + repli
  `--ignore-requires-python` pour les très anciens Python).

---

## [0.2.5] — Namespace `Fmt` — formatage humain de valeurs

### Ajouté

**Namespace `Fmt` — 9 fonctions de formatage (stdlib uniquement, aucune dépendance)**

Toutes les fonctions utilisent la bibliothèque standard Python —
aucun `pip install` supplémentaire n'est requis.

- `Fmt.number(n, decimals?, sep?)` — formate un nombre avec séparateur de milliers et décimales (`1234567.8` → `"1,234,567.80"`)
- `Fmt.percent(n, decimals?)` — formate en pourcentage (`0.753` → `"75.3 %"`)
- `Fmt.currency(n, symbol?, decimals?)` — formate en monnaie (`9.5` → `"$ 9.50"`, symbole configurable)
- `Fmt.bytes(n)` — taille en octets lisible (`1536000` → `"1.46 MB"`, supporte B/KB/MB/GB/TB/PB/EB)
- `Fmt.duration(seconds)` — durée en secondes lisible (`3665` → `"1h 1m 5s"`, inclut les jours)
- `Fmt.plural(n, singular, plural?)` — pluralisation naturelle (`Fmt.plural(3, "chat")` → `"3 chats"`)
- `Fmt.pad(s, width, char?, align?)` — alignement dans une largeur (l=gauche, r=droite, c=centré)
- `Fmt.truncate(s, width, suffix?)` — troncature avec suffixe (`"Bonjour le monde"` → `"Bonj…"`)
- `Fmt.ordinal(n)` — ordinal anglais (`3` → `"3rd"`, `11` → `"11th"`)

```okp
inject Fmt

// Nombres
print(Fmt.number(1234567.89))         // 1,234,567.89
print(Fmt.number(1234567, 0))         // 1,234,567
print(Fmt.number(9999.5, 2, " "))     // 9 999.50  (espace comme séparateur)

// Pourcentages et monnaies
print(Fmt.percent(0.753))             // 75.3 %
print(Fmt.percent(0.0045, 2))         // 0.45 %
print(Fmt.currency(1234.5))           // $ 1,234.50
print(Fmt.currency(50, "€", 2))       // € 50.00

// Tailles et durées
print(Fmt.bytes(1024))                // 1.00 KB
print(Fmt.bytes(1536000))             // 1.46 MB
print(Fmt.bytes(2147483648))          // 2.00 GB
print(Fmt.duration(45))               // 45s
print(Fmt.duration(3665))             // 1h 1m 5s
print(Fmt.duration(90061))            // 1j 1h 1m 1s

// Pluralisation
print(Fmt.plural(1, "fichier"))       // 1 fichier
print(Fmt.plural(3, "fichier"))       // 3 fichiers
print(Fmt.plural(0, "erreur"))        // 0 erreurs
print(Fmt.plural(2, "cheval", "chevaux"))  // 2 chevaux

// Alignement et troncature
print(Fmt.pad("ok", 10))              // "ok        " (gauche par défaut)
print(Fmt.pad("ok", 10, " ", "r"))    // "        ok"
print(Fmt.pad("ok", 10, "-", "c"))    // "----ok----"
print(Fmt.truncate("Bonjour tout le monde", 10))  // "Bonjour t…"
print(Fmt.truncate("court", 10))      // "court"

// Ordinal (anglais)
print(Fmt.ordinal(1))   // 1st
print(Fmt.ordinal(2))   // 2nd
print(Fmt.ordinal(3))   // 3rd
print(Fmt.ordinal(11))  // 11th
print(Fmt.ordinal(21))  // 21st

// Exemple combiné : rapport de performance
var score = 0.876
var total = 1048576
var elapsed = 7384

print("Score : " + Fmt.percent(score))
print("Données traitées : " + Fmt.bytes(total))
print("Durée : " + Fmt.duration(elapsed))
print(Fmt.plural(42, "erreur") + " trouvée(s)")
```

### Corrigé

- Chaînes contenant un backslash non-échappement (typiquement un chemin
  Windows `"C:\Users\..."`) : le lexer plantait avec `UnicodeDecodeError`
  car `\U` était lu comme un début d'échappement unicode invalide. La chaîne
  est désormais conservée telle quelle en cas d'échappement invalide.

---

## [0.2.4] — Namespace `Table` — rendu de tableaux formatés en texte

### Ajouté

**Namespace `Table` — 8 fonctions de rendu tabulaire (utilise `tabulate`, déjà inclus)**

Le namespace `Table` permet d'afficher n'importe quelle donnée (liste de maps, liste
de listes) sous forme de tableau texte formaté, avec plus de 16 styles disponibles.
Il complète naturellement le namespace `Csv` : lisez avec `Csv.read`, affichez avec `Table`.

- `Table.render(data, style?, headers?)` — formate les données en chaîne de tableau (retourne `string`)
- `Table.print(data, style?, headers?)` — affiche directement le tableau dans le terminal
- `Table.styles()` — liste des styles disponibles : `plain`, `simple`, `grid`, `github`, `pipe`, `rst`, `html`, `tsv` …
- `Table.fromCsv(path, style?, delimiter?)` — lit un CSV et retourne la chaîne de tableau formatée
- `Table.column(data, key)` — extrait une colonne par son nom (string) ou son index (int)
- `Table.rowCount(data)` — nombre de lignes de données
- `Table.colCount(data)` — nombre de colonnes (détecté depuis la première ligne)
- `Table.transpose(data)` — transpose lignes ↔ colonnes (liste de listes)

**Styles disponibles** : `plain`, `simple` (défaut), `github`, `grid`, `simple_grid`,
`rounded_grid`, `heavy_grid`, `pipe`, `orgtbl`, `presto`, `pretty`, `psql`,
`rst`, `mediawiki`, `html`, `tsv`.

```okp
inject Table
inject Csv

// Depuis une liste de maps (les clés deviennent les en-têtes)
var lignes = Csv.read("ventes.csv")
Table.print(lignes)
// ┌────────────┬───────────┬────────┐  (style "simple" par défaut)
// produit       quantite    prix
// -----------  ----------  ------
// Pomme         120         1.5
// Banane        85          0.9

// Choisir un style
var texte = Table.render(lignes, "grid")
print(texte)

// Depuis une liste de listes
var matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
Table.print(matrix, "rounded_grid", ["A", "B", "C"])

// Lire un CSV et afficher directement
var vue = Table.fromCsv("rapport.csv", "github")
print(vue)

// Extraire une colonne
var prix = Table.column(lignes, "prix")
print(prix)   // [1.5, 0.9, ...]

// Statistiques rapides sur une colonne
inject Stats
print(Stats.mean(Table.column(lignes, "quantite")))

// Transposer une matrice
var t = Table.transpose([[1, 2], [3, 4], [5, 6]])
Table.print(t)

// Lister les styles disponibles
print(Table.styles())
```

---

## [0.2.3] — Namespace `Csv` — lecture et écriture CSV native

### Ajouté

**Namespace `Csv` — 7 fonctions de manipulation CSV (stdlib uniquement, aucune dépendance)**

Toutes les fonctions utilisent la bibliothèque standard Python (`csv`) —
aucun `pip install` supplémentaire n'est requis.

**Lecture**
- `Csv.read(path, delimiter?, has_header?)` — lit un fichier CSV ; retourne une liste de maps si `has_header=true` (défaut), sinon une liste de listes
- `Csv.head(path, n?, delimiter?)` — retourne les `n` premières lignes brutes (défaut : 5)
- `Csv.columns(path, delimiter?)` — retourne la liste des noms de colonnes (première ligne)
- `Csv.count(path, delimiter?, skip_header?)` — nombre de lignes de données (hors en-tête)

**Écriture**
- `Csv.write(path, data, delimiter?, header?)` — écrit une liste de maps ou de listes dans un fichier CSV

**Conversion en mémoire**
- `Csv.parse(text, delimiter?, has_header?)` — analyse une chaîne CSV, sans fichier
- `Csv.stringify(data, delimiter?, header?)` — convertit des données en chaîne CSV

```okp
inject Csv

// Lire un CSV avec en-têtes → liste de maps
var lignes = Csv.read("ventes.csv")
print(Csv.count("ventes.csv"))   // ex: 150

// Écrire un CSV
var data = [{nom: "Alice", score: 42}, {nom: "Bob", score: 37}]
Csv.write("resultats.csv", data)

// Convertir en texte sans fichier
var texte = Csv.stringify(data)
print(texte)
// nom,score
// Alice,42
// Bob,37
```

---

## [0.2.2] — Namespace `Path` — manipulation de chemins de fichiers

### Ajouté

**Namespace `Path` — 16 fonctions de manipulation de chemins (stdlib uniquement, aucune dépendance)**

Toutes les fonctions utilisent la bibliothèque standard Python (`os.path`) —
aucun `pip install` supplémentaire n'est requis.

**Composition et décomposition**
- `Path.join(a, b, ...)` — joint plusieurs parties en un chemin cross-platform
- `Path.dirname(p)` — répertoire parent (`"a/b/c.txt"` → `"a/b"`)
- `Path.basename(p)` — nom de fichier avec extension (`"a/b/c.txt"` → `"c.txt"`)
- `Path.stem(p)` — nom de fichier SANS extension (`"a/b/c.txt"` → `"c"`)
- `Path.ext(p)` — extension avec le point (`"a/b/c.txt"` → `".txt"`)
- `Path.split(p)` — liste `[répertoire, fichier]`
- `Path.splitExt(p)` — liste `[racine, extension]`

**Résolution et normalisation**
- `Path.abs(p)` — chemin absolu résolu depuis le répertoire courant
- `Path.normalize(p)` — normalise `..`, `.` et les séparateurs doubles
- `Path.expand(p)` — développe `~` et les variables d'environnement
- `Path.relpath(p, start?)` — chemin relatif de `p` depuis `start`

**Informations et tests**
- `Path.exists(p)` — vrai si le chemin existe (fichier ou dossier)
- `Path.isFile(p)` — vrai si c'est un fichier régulier
- `Path.isDir(p)` — vrai si c'est un répertoire
- `Path.isAbs(p)` — vrai si le chemin est absolu
- `Path.size(p)` — taille du fichier en octets (`-1` si introuvable)

**Navigation**
- `Path.cwd()` — répertoire de travail courant
- `Path.home()` — répertoire personnel de l'utilisateur (`~`)
- `Path.listdir(p?)` — liste les entrées d'un répertoire (défaut : `.`)

```okp
inject Path

var p = Path.join("projets", "oktopios", "main.okp")
print(p)              // projets/oktopios/main.okp  (ou \\ sur Windows)

print(Path.dirname(p))    // projets/oktopios
print(Path.basename(p))   // main.okp
print(Path.stem(p))       // main
print(Path.ext(p))        // .okp

var abs = Path.abs("config.json")
print(abs)            // chemin absolu complet

print(Path.exists("README.md"))   // true / false
print(Path.isFile("README.md"))   // true
print(Path.isDir("vm"))           // true

var entries = Path.listdir("vm")
print(entries)        // ["interpreter.py", "lexer.py", ...]

print(Path.home())    // /home/alice  (ou C:\Users\alice sur Windows)
print(Path.cwd())     // répertoire de travail courant

// Développement de ~ et variables d'environnement
print(Path.expand("~/projets"))          // /home/alice/projets
print(Path.expand("$HOME/projets"))      // /home/alice/projets
```

---

## [0.2.1] — Namespace `Stats` — statistiques descriptives natives

### Ajouté

**Namespace `Stats` — 20 fonctions de statistiques descriptives (stdlib uniquement, aucune dépendance)**

Toutes les fonctions utilisent la bibliothèque standard Python (`statistics`, `math`) —
aucun `pip install` supplémentaire n'est requis.

**Mesures de tendance centrale**
- `Stats.mean(lst)` — moyenne arithmétique
- `Stats.median(lst)` — médiane (valeur centrale)
- `Stats.modeOf(lst)` — valeur la plus fréquente (mode) — nommé `modeOf` car `mode` est un mot réservé du langage
- `Stats.geomean(lst)` — moyenne géométrique (valeurs > 0 requises)
- `Stats.harmean(lst)` — moyenne harmonique (valeurs > 0 requises)

**Mesures de dispersion**
- `Stats.variance(lst, pop?)` — variance échantillon (défaut) ou population (`pop=true`)
- `Stats.stddev(lst, pop?)` — écart-type échantillon (défaut) ou population
- `Stats.range(lst)` — étendue (max − min)
- `Stats.iqr(lst)` — écart interquartile (Q3 − Q1)
- `Stats.mad(lst)` — écart absolu médian (robuste aux valeurs aberrantes)

**Quantiles et centiles**
- `Stats.quartiles(lst)` — liste `[Q1, Q2, Q3]`
- `Stats.percentile(lst, p)` — p-ème centile (0–100), interpolation linéaire

**Normalisation et scores**
- `Stats.normalize(lst)` — normalisation min-max vers `[0, 1]`
- `Stats.zscore(lst)` — liste des z-scores (écarts centrés réduits)

**Relations entre deux séries**
- `Stats.covariance(a, b)` — covariance échantillon entre deux listes de même taille
- `Stats.correlation(a, b)` — coefficient de corrélation de Pearson (∈ `[−1, 1]`)

**Utilitaires**
- `Stats.sum(lst)`, `Stats.min(lst)`, `Stats.max(lst)`, `Stats.size(lst)` — agrégats de base (`size` au lieu de `count` qui est réservé)
- `Stats.describe(lst)` — résumé complet : `{ count, sum, min, max, range, mean, median, variance, stddev, q1, q3, iqr }`

```okp
inject Stats

var data = [4, 7, 13, 2, 1, 9, 3, 6, 8, 5]

print(Stats.mean(data))       // 5.8
print(Stats.median(data))     // 5.5
print(Stats.stddev(data))     // 3.458...
print(Stats.iqr(data))        // 5.5
print(Stats.percentile(data, 90))  // 9.1

var norm = Stats.normalize(data)
print(norm)   // [0.25, 0.5, 1.0, 0.083..., 0.0, 0.666..., 0.166..., 0.416..., 0.583..., 0.333...]

var zs = Stats.zscore(data)
print(zs)     // liste des z-scores centrés réduits

// Corrélation entre deux séries
var x = [1, 2, 3, 4, 5]
var y = [2, 4, 5, 4, 5]
print(Stats.correlation(x, y))  // ~0.9

// Résumé complet
var desc = Stats.describe(data)
print(desc.mean)    // 5.8
print(desc.stddev)  // 3.458...
print(desc.iqr)     // 5.5
```

---

## [0.2.0] — Namespace `Hash` — hachage cryptographique & encodage Base64

### Ajouté

**Namespace `Hash` — 10 fonctions de hachage et d'encodage (stdlib uniquement, aucune dépendance)**

Toutes les fonctions utilisent la bibliothèque standard Python (`hashlib`, `hmac`, `base64`) —
aucun `pip install` supplémentaire n'est requis.

- `Hash.md5(s)` — digest MD5 hexadécimal de la chaîne `s`
- `Hash.sha1(s)` — digest SHA-1 hexadécimal
- `Hash.sha256(s)` — digest SHA-256 hexadécimal (recommandé pour usage général)
- `Hash.sha512(s)` — digest SHA-512 hexadécimal
- `Hash.hmac(key, msg, algo?)` — HMAC signé avec `key`, algorithme configurable (défaut `"sha256"`)
- `Hash.b64encode(s)` — encodage Base64 standard (RFC 4648 §4)
- `Hash.b64decode(s)` — décodage Base64 standard
- `Hash.b64urlEncode(s)` — encodage Base64 URL-safe (RFC 4648 §5, idéal pour JWT et URLs)
- `Hash.b64urlDecode(s)` — décodage Base64 URL-safe (gère le padding automatiquement)
- `Hash.compare(h1, h2)` — comparaison en temps constant (résistante aux attaques temporelles)

```okp
// Hachage de mot de passe (salt à gérer côté application)
var pwd = "s3cr3t"
print(Hash.sha256(pwd))
// → "secret" hashed : e.g. 2bb80d537b1da3e38bd30361aa855686bde0eacd7162fef6a25fe97bf527a25b

// HMAC pour signature d'API
var sig = Hash.hmac("my-key", "payload-data")
print(sig)  // → signature hexadécimale HMAC-SHA256

// Encodage Base64 — transmission de données binaires
var encoded = Hash.b64encode("Bonjour Oktopios !")
print(encoded)            // Qm9uam91ciBPa3RvcGlvcyAh
print(Hash.b64decode(encoded))  // Bonjour Oktopios !

// URL-safe Base64 pour tokens JWT
var token = Hash.b64urlEncode("user:42:admin")
print(token)              // dXNlcjo0MjphZG1pbg==
print(Hash.b64urlDecode(token))  // user:42:admin

// Comparaison sécurisée de hachages (anti timing-attack)
var h1 = Hash.sha256("secret")
var h2 = Hash.sha256("secret")
print(Hash.compare(h1, h2))  // true
```

---

## [0.1.9] — Namespaces `Queue` & `Stack` — structures de données natives

### Ajouté

**Namespace `Queue` — file d'attente FIFO (10 fonctions)**

Représentation interne : `OktopiosMap { "_t": "Q", "_d": [items] }`.
La Queue est **mutable** : `enqueue` et `dequeue` modifient l'objet en place.

- `Queue.create(liste?)` — crée une file vide ou depuis une liste existante
- `Queue.fromList(liste)` — alias explicite pour la conversion depuis une liste
- `Queue.enqueue(q, val)` — ajoute `val` en fin de file (O(1) amorti)
- `Queue.dequeue(q)` — retire et retourne l'élément de tête (FIFO) ; erreur si vide
- `Queue.peek(q)` — retourne l'élément de tête **sans le retirer** ; erreur si vide
- `Queue.size(q)` — nombre d'éléments dans la file
- `Queue.isEmpty(q)` — retourne `true` si la file est vide
- `Queue.contains(q, val)` — retourne `true` si `val` est dans la file
- `Queue.toList(q)` — convertit la file en liste Oktopios (tête en premier)
- `Queue.clear(q)` — vide la file

**Namespace `Stack` — pile LIFO (10 fonctions)**

Représentation interne : `OktopiosMap { "_t": "S", "_d": [items] }`.
La Stack est **mutable** : `push` et `pop` modifient l'objet en place. Le sommet correspond au dernier élément de la liste interne.

- `Stack.create(liste?)` — crée une pile vide ou depuis une liste existante
- `Stack.fromList(liste)` — alias explicite pour la conversion depuis une liste
- `Stack.push(s, val)` — empile `val` au sommet (O(1))
- `Stack.pop(s)` — dépile et retourne l'élément du sommet (LIFO) ; erreur si vide
- `Stack.peek(s)` — retourne l'élément du sommet **sans le retirer** ; erreur si vide
- `Stack.size(s)` — nombre d'éléments dans la pile
- `Stack.isEmpty(s)` — retourne `true` si la pile est vide
- `Stack.contains(s, val)` — retourne `true` si `val` est dans la pile
- `Stack.toList(s)` — convertit la pile en liste Oktopios (sommet en premier)
- `Stack.clear(s)` — vide la pile

```okp
// Queue — traitement en file
var q = Queue.create()
Queue.enqueue(q, "Alice")
Queue.enqueue(q, "Bob")
Queue.enqueue(q, "Charlie")
print(Queue.peek(q))        // Alice
print(Queue.dequeue(q))     // Alice
print(Queue.size(q))        // 2
print(Queue.toList(q))      // [Bob, Charlie]

// Stack — pile d'appels / undo-redo
var s = Stack.create([1, 2, 3])
Stack.push(s, 99)
print(Stack.peek(s))        // 99
print(Stack.pop(s))         // 99
print(Stack.toList(s))      // [3, 2, 1]  (sommet en premier)
print(Stack.contains(s, 2)) // true
```

---

## [0.1.8] — Namespace `Set` — ensembles mathématiques natifs

### Ajouté

**Namespace `Set` — 15 fonctions pour les ensembles (valeurs uniques, non ordonnées)**

Représentation interne : `OktopiosMap { élément -> true }` — toutes les opérations
sont **pures** (immutables) et retournent un nouveau Set sans modifier l'original.

- `Set.create(liste?)` — crée un ensemble vide ou depuis une liste (les doublons sont ignorés)
- `Set.fromList(liste)` — alias explicite de `create` pour la conversion depuis une liste
- `Set.has(s, x)` — retourne `true` si `x` est dans l'ensemble (`O(1)`)
- `Set.size(s)` — nombre d'éléments dans l'ensemble
- `Set.isEmpty(s)` — retourne `true` si l'ensemble est vide
- `Set.toList(s)` — convertit le Set en liste Oktopios
- `Set.add(s, x)` — retourne un nouveau Set avec `x` ajouté
- `Set.remove(s, x)` — retourne un nouveau Set sans `x`
- `Set.clear(s)` — retourne un Set vide
- `Set.union(a, b)` — union : tous les éléments de `a` ou `b`
- `Set.intersect(a, b)` — intersection : éléments présents dans `a` **et** `b`
- `Set.diff(a, b)` — différence : éléments de `a` qui ne sont pas dans `b`
- `Set.symDiff(a, b)` — différence symétrique : éléments exclusifs à `a` ou `b`
- `Set.isSubset(a, b)` — retourne `true` si `a ⊆ b`
- `Set.isSuperset(a, b)` — retourne `true` si `a ⊇ b`
- `Set.isDisjoint(a, b)` — retourne `true` si `a` et `b` n'ont aucun élément en commun
- `Set.equals(a, b)` — retourne `true` si les deux ensembles contiennent les mêmes éléments

```okp
var a = Set.create([1, 2, 3, 2, 1])   // {1, 2, 3} — doublons éliminés
var b = Set.create([2, 3, 4])
print(Set.size(a))                     // 3
print(Set.has(a, 2))                   // true
print(Set.union(a, b))                 // {1, 2, 3, 4}
print(Set.intersect(a, b))             // {2, 3}
print(Set.diff(a, b))                  // {1}
print(Set.symDiff(a, b))               // {1, 4}
print(Set.isSubset(Set.create([2, 3]), a))  // true
var c = Set.add(a, 99)
print(Set.toList(c))                   // [1, 2, 3, 99]
```

---

## [0.1.7] — Namespace `Http` — requêtes HTTP natives

### Ajouté

**Namespace `Http` — 10 fonctions pour interagir avec des APIs web**
- `Http.get(url, headers?, timeout?)` — requête GET ; retourne un map `{ status, ok, body, headers }`
- `Http.post(url, body?, headers?, json?, timeout?)` — requête POST (corps texte ou JSON)
- `Http.put(url, body?, headers?, json?, timeout?)` — requête PUT (corps texte ou JSON)
- `Http.patch(url, body?, headers?, json?, timeout?)` — requête PATCH (corps texte ou JSON)
- `Http.delete(url, headers?, timeout?)` — requête DELETE
- `Http.status(response)` — code HTTP entier extrait de la réponse (ex. `200`, `404`)
- `Http.ok(response)` — booléen, `true` si le statut est entre 200 et 299
- `Http.body(response)` — corps de la réponse sous forme de chaîne brute
- `Http.json(response)` — désérialise le corps comme JSON (retourne une valeur Oktopios)
- `Http.headers(response)` — en-têtes de la réponse sous forme d'un map Oktopios

Le namespace `Http` est complémentaire à `Json` : envoyez et recevez du JSON via HTTP
en combinant les deux namespaces. Nécessite `pip install requests` (ou `pip install oktopios[ia]`).

```okp
var resp = Http.get("https://api.github.com/repos/ALISOULEMOUANWIYA/oktopios")
print(Http.status(resp))                         // 200
var data = Http.json(resp)
print(Json.get(data, "stargazers_count", 0))     // nombre d'étoiles
```

---

## [0.1.6] — Namespace `Json` — manipulation JSON en mémoire

### Ajouté

**Namespace `Json` — 12 fonctions de manipulation JSON**
- `Json.parse(s)` — désérialise une chaîne JSON en valeur Oktopios (map, liste, primitif)
- `Json.stringify(v)` — sérialise une valeur Oktopios en chaîne JSON compacte
- `Json.pretty(v)` — sérialise avec indentation 2 espaces (pretty-print)
- `Json.get(obj, path, default?)` — lit une valeur à un chemin pointé `"a.b.c"` dans un objet imbriqué
- `Json.set(obj, path, val)` — retourne un nouvel objet avec la valeur modifiée au chemin donné
- `Json.has(obj, path)` — vérifie si le chemin `"a.b.c"` existe dans l'objet
- `Json.merge(a, b)` — merge profond de deux objets JSON (b écrase a en cas de conflit)
- `Json.fromFile(path)` — charge un fichier JSON et le retourne comme valeur Oktopios
- `Json.toFile(path, v, indent?)` — écrit une valeur Oktopios dans un fichier JSON (indentation 2 par défaut)
- `Json.isValid(s)` — retourne `true` si la chaîne est du JSON valide, `false` sinon
- `Json.keys(obj)` — retourne les clés de premier niveau d'un objet JSON

Le namespace `Json` est complémentaire à `DataImport` : là où `DataImport` lit/écrit des
fichiers entiers, `Json` manipule des valeurs JSON en mémoire (parse, chemin pointé, merge profond).

---

## [0.1.5] — Namespace `Date` — arithmétique et manipulation de dates

### Ajouté

**Namespace `Date` — 16 fonctions de manipulation de dates**
- `Date.parse(s, fmt?)` — parse une chaîne de date avec le format donné (défaut `%Y-%m-%d`), retourne ISO `YYYY-MM-DD`
- `Date.format(d, fmt?)` — formate une date vers un format arbitraire (défaut `DD/MM/YYYY`)
- `Date.add(d, n, unit?)` — ajoute `n` unités à une date ; unités : `"days"`, `"weeks"`, `"months"`, `"years"`
- `Date.diff(d1, d2, unit?)` — différence entre deux dates dans l'unité voulue (`"days"` par défaut, aussi `"weeks"`, `"hours"`, `"minutes"`, `"seconds"`)
- `Date.compare(d1, d2)` — retourne `-1`, `0` ou `1` selon que `d1` est avant, égal ou après `d2`
- `Date.isBefore(d1, d2)` — retourne `true` si `d1` est strictement avant `d2`
- `Date.isAfter(d1, d2)` — retourne `true` si `d1` est strictement après `d2`
- `Date.isEqual(d1, d2)` — retourne `true` si les deux dates sont identiques
- `Date.weekday(d)` — retourne l'indice du jour de la semaine (`0` = Lundi, `6` = Dimanche)
- `Date.weekdayName(d, lang?)` — retourne le nom du jour en anglais (par défaut) ou en français (`"fr"`)
- `Date.isLeapYear(year)` — retourne `true` si l'année est bissextile
- `Date.daysInMonth(year, month)` — retourne le nombre de jours dans un mois donné
- `Date.toTimestamp(d)` — convertit une date en timestamp Unix (entier)
- `Date.fromTimestamp(ts)` — convertit un timestamp Unix en date ISO `YYYY-MM-DD`

Tous les formats courants sont acceptés en entrée : `YYYY-MM-DD`, `DD/MM/YYYY`, `MM/DD/YYYY`, `DD-MM-YYYY`, `YYYYMMDD`, etc.

---

## [0.1.4] — Namespace `Regex` — expressions régulières natives

### Ajouté

**Namespace `Regex` — 10 fonctions d'expressions régulières**
- `Regex.test(pattern, s)` — test booléen : le pattern correspond-il quelque part dans `s` ?
- `Regex.match(pattern, s)` — test booléen de correspondance complète (fullmatch)
- `Regex.search(pattern, s)` — retourne la première correspondance (chaîne) ou `null`
- `Regex.findAll(pattern, s)` — retourne toutes les correspondances sous forme de liste
- `Regex.replace(pattern, repl, s)` — remplace toutes les correspondances par `repl`
- `Regex.replaceN(pattern, repl, s, n)` — remplace exactement `n` occurrences (0 = toutes)
- `Regex.split(pattern, s)` — découpe `s` selon le pattern, retourne une liste
- `Regex.groups(pattern, s)` — liste ordonnée des groupes de capture de la première correspondance
- `Regex.namedGroups(pattern, s)` — map des groupes nommés `(?P<nom>...)` de la première correspondance
- `Regex.count(pattern, s)` — nombre total de correspondances dans `s`
- `Regex.escape(s)` — échappe les caractères spéciaux pour usage sécurisé dans un pattern

---


## [0.1.3] — Namespace `Map` & correction doublon IAModule

### Ajouté

**Namespace `Map` — utilitaires fonctionnels sur les maps**
- `Map.keys(m)`, `Map.values(m)`, `Map.entries(m)` — accès aux clés, valeurs et paires
- `Map.size(m)`, `Map.isEmpty(m)`, `Map.has(m, key)` — introspection
- `Map.get(m, key, default?)` — lecture sécurisée avec valeur par défaut optionnelle
- `Map.set(m, key, val)`, `Map.remove(m, key)` — modifications sans mutation (retournent une nouvelle map)
- `Map.merge(a, b)` — fusion de deux maps (b écrase a en cas de conflit)
- `Map.pick(m, keys)`, `Map.omit(m, keys)` — extraction / exclusion de sous-ensembles de clés
- `Map.fromList(lst)` — conversion d'une liste de paires `[clé, valeur]` en map
- `Map.toList(m)` — conversion inverse en liste de paires
- `Map.findKey(m, val)` — recherche de la première clé ayant une valeur donnée
- `Map.invert(m)` — inversion clés↔valeurs

### Corrigé

- **Doublon IAModule** dans `native_funcs.py` : des lignes de code orphelines étaient
  présentes après la fermeture du dictionnaire `NativeFuncs`, causant une `SyntaxError`
  au chargement du module. Supprimées.

---

## [0.1.2] — Namespace `List` fonctionnel & types enrichis

### Ajouté

**Namespace `List` — utilitaires fonctionnels**
- `List.head(lst)`, `List.tail(lst)`, `List.last(lst)`, `List.init(lst)` — accès aux extrémités
- `List.take(lst, n)`, `List.drop(lst, n)`, `List.get(lst, i)` — extraction de sous-listes
- `List.flatten(lst)` — aplatissement récursif de listes imbriquées
- `List.unique(lst)` — suppression des doublons (ordre préservé)
- `List.zip(a, b)` — association de deux listes en liste de paires
- `List.unzip(lst)` — décompression d'une liste de paires en deux listes
- `List.chunk(lst, n)` — découpe en sous-listes de taille n
- `List.sorted(lst, rev?)` — copie triée (optionnellement inversée)
- `List.reversed(lst)` — copie inversée
- `List.concat(a, b)` — concaténation de deux listes
- `List.enumerate(lst)` — liste de paires `[index, valeur]`
- `List.rotate(lst, n)` — rotation circulaire de n positions
- `List.sum(lst)`, `List.product(lst)`, `List.max(lst)`, `List.min(lst)`, `List.avg(lst)` — agrégations
- `List.contains(lst, x)`, `List.indexOf(lst, x)`, `List.count(lst, x)` — recherche
- `List.intersect(a, b)`, `List.subtract(a, b)`, `List.union(a, b)` — opérations ensemblistes

**Namespace `Type` enrichi**
- `Type.type(x)` — retourne désormais le nom de type Oktopios (`int`, `float`, `bool`, `string`, `list`, `map`, `null`) au lieu du nom Python interne
- `Type.isInt(x)`, `Type.isFloat(x)`, `Type.isBool(x)`, `Type.isString(x)` — prédicats de type
- `Type.isList(x)`, `Type.isMap(x)`, `Type.isNull(x)`, `Type.isNum(x)` — prédicats de type

---

## [0.1.1] — Bibliothèque standard enrichie & corrections de ressources

### Ajouté

**Constantes et fonctions Math**
- `Math.pi`, `Math.e`, `Math.tau`, `Math.inf` — constantes mathématiques natives
- `Math.sum(liste)`, `Math.avg(liste)` — somme et moyenne d'une liste
- `Math.sign(x)` — signe d'un nombre (-1, 0, 1)
- `Math.clamp(x, lo, hi)` — clamp d'une valeur entre deux bornes
- `Math.gcd(a, b)`, `Math.lcm(a, b)` — PGCD et PPCM
- `Math.hypot(x, y)`, `Math.atan2(y, x)` — géométrie vectorielle
- `Math.log2(x)` — logarithme base 2
- `Math.isnan(x)`, `Math.isinf(x)` — tests de valeurs spéciales

**Fonctions String**
- `String.lstrip(s)`, `String.rstrip(s)` — suppression d'espaces ciblée
- `String.title(s)` — mise en titre (première lettre de chaque mot)
- `String.count(s, sub)` — nombre d'occurrences d'une sous-chaîne
- `String.repeat(s, n)` — répétition de chaîne
- `String.padStart(s, width, char)` / `String.padEnd(s, width, char)` — alignement/rembourrage
- `String.indexOf(s, sub)`, `String.lastIndexOf(s, sub)` — recherche de position
- `String.replaceAll(s, a, b)` — alias de replace pour clarté
- `String.isAlpha(s)`, `String.isDigit(s)`, `String.isAlNum(s)` — tests de type
- `String.join(sep, liste)` — jonction d'une liste en chaîne
- `String.format(template, ...)` — formatage de chaîne à la Python

**Fonctions Random**
- `Random.choice(liste)` — élément aléatoire dans une liste
- `Random.shuffle(liste)` — liste mélangée (non destructif)
- `Random.sample(liste, k)` — échantillon sans remise
- `Random.seed(n)` — graine pour reproductibilité
- `Random.uuid()` — identifiant unique aléatoire

**Fonctions Time**
- `Time.now()` — alias de `time()` pour plus de clarté
- `Time.today()` — date du jour au format `YYYY-MM-DD`
- `Time.strftime(fmt)` — format de date personnalisé
- `Time.year()`, `Time.month()`, `Time.day()` — composantes de date
- `Time.hour()`, `Time.minute()`, `Time.second()` — composantes d'heure

**Fonctions File**
- `File.basename(path)`, `File.dirname(path)` — navigation dans les chemins
- `File.extension(path)` — extension du fichier
- `File.abspath(path)` — chemin absolu
- `File.join(*parts)` — construction de chemin cross-platform

### Corrigé

- **Fuite de descripteurs de fichiers** (`File.read`, `File.write`, `File.append`,
  `File.readlines`, `File.hashfile`) : les fichiers n'étaient pas fermés après
  usage. Remplacés par des fonctions helpers utilisant `with ... as f:`.
  `File.hashfile` lit désormais les gros fichiers par blocs de 64 Ko.

---

## [0.1.0] — Architecture bio-inspirée, multi-agents et moteur adaptatif

Première version qui sort du rythme `0.0.x` : trop de fonctionnalités neuves
et de corrections de fond pour rester un simple patch.

### ⚠️ Changements cassants

- **6 nouveaux mots réservés** : `null`, `count`, `rows`, `cols`, `amplitude`,
  `parallel`. Si un script existant utilisait un de ces noms comme variable
  ou fonction, il ne compile plus. Vérifiez vos anciens `.okp` avant de
  mettre à jour :
  ```bash
  grep -lE '\b(null|count|rows|cols|amplitude|parallel)\b' votre_script.okp
  ```
- Les déclarations typées sans valeur ont désormais une valeur par défaut
  au lieu de `null` partout : `0` (int), `false` (bool), `0.0` (float),
  `[]` (tableaux), `{}` (dict). Si du code s'appuyait sur l'ancien
  comportement (`null` systématique), son comportement change.

### Ajouté

**Mémoire associative (`neuron_loop` / `__matches_db__`)**
- Déclaration `neuron_loop NomDB { ... }` (catégories alpha/beta/gamma/ohm/dzêta)
- `__matches_db__` avec 5 verbes : `select` (défaut), `insert`/`autocreate`,
  `update ... set {...}`, `delete`, `reflexion`
- Seuil de déclenchement (`threshold`), propagation synaptique entre neurones
  liés (`target:`), limites de capacité (7 divisions × 8 sous-divisions ×
  7000 éléments), verrou par base (bases différentes = vraiment parallèles)
- Persistance disque : `MatchesDB.save`/`load`

**Architecture multi-agents**
- `heart{}` (isolé par cœur) / `core{}` (noyau partagé, parent des hearts)
- `director{}` / `supervisor{}` / `agent{}` / `secretary{}` +
  `MultiAgent.run(tache)` (descente director→supervisor→agent→secretary,
  montée jusqu'au rapport final)
- `Tentacle.create()` (création dynamique), `intention`/`tentRandom`
  (dispatch), `Scheduler.run`/`runConcurrent` (vrais threads, verrous fins)
- `Monitor.snapshot`/`log`/`history` (observabilité)

**Moteur adaptatif**
- `AdaptiveEngine.run(situation, options)` : IAModule → analyse → décision
  → action (`agir()` dans `core{}`/`director{}`) → feedback → apprentissage
  (mémorisé dans un `neuron_loop` dédié, rappelable via `.recall()`)
- `IAModule.ollama/deepseek/starcoder` — DeepSeek et StarCoder routent vers
  Ollama local par défaut (gratuit, sans clé) ; `IAModule.callWithFallback`
  (cascade de secours) ; `IAModule.ollamaStream` (streaming avec callback)

**Connecteurs de données**
- `DataImport` : lecture/écriture json/excel/sql(sqlite)/mysql
- `Recognize` : empreintes faciale (histogramme) et vocale (MFCC), hors-ligne

**Boucles spéciales**
- `spiral` (parcours hélicoïdal, `from center/top_left`, sens horaire/anti-horaire)
- `wave` (zig-zag par ligne/colonne `by row`/`by column`, ou `amplitude N` sur liste plate)
- `sectors` (découpage `count N`, ou matriciel `rows N cols N`, option `parallel`)
- `circularLoop`/`sortLoop`/`filterLoop`/`permuteLoop`/`filterWhile` testés et 2 bugs corrigés

**Langage**
- Littéral `null`
- Déclarations multiples : `var x, y, a : int = 1, 2, 3` et `var x = 1, y = 2`
- 