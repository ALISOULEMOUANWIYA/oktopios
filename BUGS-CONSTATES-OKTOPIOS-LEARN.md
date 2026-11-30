# Bugs et manques constatés — rapport d'Oktopios Learn

**Date :** 2026-11-30
**Source :** rédaction du site d'apprentissage `oktopios-site` (https://oktopios.ssafir.com). Chaque cas ci-dessous a été **exécuté** avec l'interpréteur local (tokenize → Parser → Interpreter).
**Versions testées :** `oktopios` 0.18.0 (ce dépôt), `oktopios-orm` 0.7.0, `oktopios-framework` 0.18.0.
**Destinataire :** l'agent en charge de « Projet version 0.0.1 update ».

> Quand un point est corrigé, cochez-le ici et prévenez le site : la page `content/reference/limites-connues.md` d'`oktopios-site` liste ces mêmes limites aux apprenants. La tâche planifiée du site (tous les 3 jours) relit les CHANGELOG et retire les limites corrigées.

---

## État des corrections (mis à jour par « Projet version 0.0.1 update »)

**Corrigé dans `oktopios` 0.19.0** (voir CHANGELOG) :
- [x] **1.1** `and` / `or` / `not` dans les expressions et conditions (précédence + court-circuit + `not` unaire).
- [x] **1.2** `in` / `not in` : corrigé en **0.20.1** — `not in` est désormais géré au même niveau que `in` dans `parse_equality` (opérateur `NOT_IN`), dans les conditions et les affectations. (`in` fonctionnait déjà.)
- [x] **1.3** `return { ... }` (map) renvoie bien le map ; types de retour `dict`/`map`, `list`/`array`/`T[]` acceptés (couvre aussi **2.6**).
- [x] **1.4** `continue` dans `for (init; cond; inc)` : l'incrément s'exécute (nœud `ForCStmt`), plus de boucle infinie.
- [x] **1.5** `f"{this.champ}"` en méthode : fonctionne (coquille `thi`→`this` corrigée).

**Corrigé dans `oktopios` 0.20.0** : 2.2 `/* */`, 2.5 `char` `'a'`, 2.6 types retour `int[]`, 2.7 `s[0]`, 2.8 `len`/`range`/`type`, 2.10 échappements `\"`/`\n`.

**Corrigé dans `oktopios` 0.21.0** : 2.1 `do { } until (cond)`, 2.9 `Math.pi`/`e`/`tau`/`inf`, 2.11 `__matches__` sans `else` (message clair, plus de blocage), 2.12 `Enum.values()`/`names()`, 2.14 message « classe abstraite non instanciable ».

**Corrigé dans `oktopios-orm` 0.8.0** : 4.1 (booléens relus comme `true`/`false`).

**Corrigé dans `oktopios` 0.22.0 + `oktopios-framework` 0.19.0** : 5.1 (JWT
conforme RFC 7515/7519 — signature `base64url(octets bruts HMAC)` via
`Hash.hmacB64url`, base64url sans remplissage, claim `exp` vérifié ; jetons
acceptés par jwt.io / PyJWT).

**Corrigé dans `oktopios` 0.23.0** (section 3 — stdlib) : 3.1 (`Csv.stringify`/
`Csv.write` acceptent les maps), 3.2 (`String.join(liste, sep)`), 3.4
(`Fmt.plural` invariable pour `bras`/`-x`/`-z`), 3.5 (`Text.capitalize`), 3.6
(`AdaptiveEngine.run` : repli rapide ≈2 s sans Ollama). Reste 3.3 (doc de la
signature `Regex.replace`/`Regex.match` à préciser — pas de bug de code).

**Corrigé dans `oktopios` 0.24.0** (section 2 fin) : 2.3 (`switch` multi-valeurs
`case "a", "b" { }`), 2.4 (syntaxe `case x:` deux-points), 2.13 (module natif
`matrix` minuscule aligné sur le README : clairsemé `new`/`set`/`get`/`link`/
`traverse` + dense `add`/`tensor`/`contract`).

Reste à traiter : 3.3 (doc Regex, pas de bug), 6 (publication PyPI par
l'utilisateur). **Tous les points de code des sections 1 à 5 sont corrigés.**

---

## 1. Priorité haute — syntaxe de base cassée

### 1.1 `and` / `or` / `not` inutilisables dans les expressions
```okp
var a = 5
if (a > 2 and a < 10) { print("ok") }   // ')' attendu après la condition
print(true or false)                    // ')' attendu après les arguments de print
var b = a > 2 and a < 10                // Expressions invalide
if (not a > 7) { print("x") }           // Expressions invalide
```
- **Attendu :** opérateurs logiques classiques (le lexer a bien `AND`, `OR` (« pas encors implementer »), `NOT`).
- **Constat :** `and` n'est géré que dans `between X and Y` du pattern matching. `&&`, `||` et `!` donnent `Caractère inattendu : '&'`.
- **Impact :** énorme pour les débutants : il faut imbriquer les `if`.

### 1.2 `in` / `not in` inutilisables dans une condition
```okp
var l = [1, 2, 3]
if (2 in l) { print("oui") }    // ')' attendu après la condition
print(2 in l)                   // ')' attendu après les arguments de print
var b = 5 not in l              // Expressions invalide
var ok = 2 in l                 // ✅ fonctionne (seule forme qui marche)
```

### 1.3 `return { ... }` (littéral de map) renvoie `null`
```okp
fun f(): any { return { "a": 1 } }
print(f())                      // null   (attendu : {'a': 1})
fun g(): dict { return { "a": 1 } }
print(g())                      // Erreur : déclarée [dict] mais a retourné [void]
```
- Le `{` après `return` est vraisemblablement lu comme un bloc. Le framework contourne le problème partout (`var r = {...}` puis `return r`, cf. `routing.okp`).

### 1.4 `continue` dans un `for` de style C → boucle infinie
```okp
for (var i: int = 0; i < 5; i += 1) {
    if (i == 2) { continue }
    print(i)
}                               // ne se termine jamais : l'incrément est sauté
```
- `continue` fonctionne correctement dans `while` et `for (x in liste)`.

### 1.5 `f"{this.champ}"` dans une méthode
```okp
class C {
    var nom: string = "x"
    fun f(): string { return f"{this.nom}" }
}
print(new C().f())              // Mot-clé 'thi' utilisé en dehors d'une classe (ligne 1, colonne 4)
```
- Le contenu de l'interpolation est re-tokenisé hors du contexte de classe et le mot est tronqué (`thi`). `f"{p.nom}"` sur une variable fonctionne.

---

## 2. Priorité moyenne — constructions manquantes ou documentées mais absentes

| # | Code | Résultat actuel | Attendu |
|---|---|---|---|
| 2.1 | `do { ... } until (i >= 3)` (`do`/`until` sont dans keywords.txt) | `Expressions invalide` | boucle do…until |
| 2.2 | `/* commentaire */` | `Expressions invalide` | commentaire multi-ligne (ou retirer de la doc) |
| 2.3 | `switch (x) { case "a", "b" { ... } }` | `'{' attendu après case` | plusieurs valeurs par case |
| 2.4 | `switch (x) { case 5: print("x") }` (syntaxe à deux-points) | `'{' attendu après case` | soit la supporter, soit documenter `case 5 { }` |
| 2.5 | `var c: char = 'a'` (`char` est un type documenté) | `Expressions invalide` | littéral caractère |
| 2.6 | `fun f(): int[] { return [1, 2] }` | `déclarée [int[]] mais a retourné [list]` | les types liste en retour |
| 2.7 | `var s = "Oktopios"` puis `s[0]` | `Type non indexable : str` | indexation des chaînes |
| 2.8 | `len(x)`, `range(n)`, `type(x)` | `Fonction inconnue` (suggère `ten`/`true`) | fonctions globales usuelles (aujourd'hui : `Size_STR.len`, `Size_T.range`, `Type.type`) |
| 2.9 | `inject Math` puis `Math.pi` | `Variable ou fonction inconnue : Math` | constantes `pi`, `e`, `tau`, `inf` (déclarées dans le namespace mais inaccessibles en attribut) |
| 2.10 | `"a \" b"` (guillemet échappé) | non reconnu par le lexer | séquences d'échappement |
| 2.11 | `__matches__ x => { 1 => "un" }` **sans `else`** | erreur « must have an else branch » ou **blocage** (timeout) selon les motifs (`matches "regex"`, `in liste`) | message d'erreur clair, jamais de blocage |
| 2.12 | `enum Jour { LUNDI, MARDI }` puis `Jour.values()` | `Méthode inconnue : RuntimeEnum.values` | lister les valeurs d'un enum |
| 2.13 | `inject matrix` / `matrix.new([3,3])` (exemple du README) | `Module 'matrix' non injecté — Vouliez-vous dire 'Matrix' ?` ; `Matrix.new` → `Fonction 'new' inexistante` | aligner le module et le README |
| 2.14 | `new Forme()` sur une `abstract class Forme` | `Classe 'Forme' introuvable` | message « classe abstraite non instanciable » |

---

## 3. Bibliothèque standard

| # | Appel | Problème |
|---|---|---|
| 3.1 | `Csv.stringify([{"nom": "Awa", "age": 20}])` et `Csv.write("e.csv", [...])` | `'function' object has no attribute 'keys'` : les maps Oktopios (`OktopiosMap`) ne sont pas converties en `dict` |
| 3.2 | `String.join(["a","b","c"], ", ")` | renvoie `,['a', 'b', 'c']` : ordre des arguments ou conversion de la liste incorrect |
| 3.3 | `Regex.replace(...)` | signature `(motif, remplacement, texte)` peu intuitive (README/doc à préciser) ; `Regex.match` = `fullmatch` (à documenter) |
| 3.4 | `Fmt.plural(3, "bras")` | renvoie `3 brass` (pluriel naïf + « s » ; prévoir les mots déjà au pluriel ou un 3e argument) |
| 3.5 | `Text.capitalize` | absent (existe dans `String`) : harmoniser ou suggérer `String.capitalize` |
| 3.6 | `AdaptiveEngine.run(...)` sans serveur Ollama | bloque plus de 8 s avant la « heuristique de repli » : ajouter un délai court de connexion (≈1–2 s) |

---

## 4. ORM (`oktopios-orm` 0.7.0) — à transmettre au dépôt de l'ORM

- **4.1 Booléens relus comme entiers :** un champ `var faite: bool` enregistré à `true` revient à `1` après `find`/`all` (`faite=1`). L'hydratation devrait reconvertir selon `Type.fieldType` (`bool` → `true`/`false`).

## 5. Framework (`oktopios-framework` 0.18.0) — à transmettre au dépôt du framework

- **5.1 JWT non conforme à la RFC 7519 :**
  - `Hash.b64urlEncode` conserve le remplissage `==` (le base64url des JWT n'en a pas) ;
  - la signature est `b64url(hex(HMAC))` au lieu de `b64url(octets bruts du HMAC)` ;
  - conséquence : les jetons fonctionnent entre applications Oktopios mais sont **rejetés par toute autre bibliothèque JWT** (jwt.io, PyJWT, jsonwebtoken…). Aucun claim `exp` n'est vérifié non plus.
  - Exemple produit : `eyJhbGciOiAiSFMyNTYiLCAidHlwIjogIkpXVCJ9.eyJzdWIiOiAiYXdhIiwgInJvbGUiOiAiYWRtaW4ifQ==.ZjZkZDJk…`

## 6. Publication

- **6.1 PyPI en retard :** `oktopios` 0.16.1 sur PyPI (0.18.0 ici), `oktopios-orm` 0.6.0 (0.7.0), `oktopios-framework` 0.13.0 (0.18.0). Les utilisateurs de `pip install` n'ont pas `{{#each}}`, `Hash.pbkdf2`, le serveur multi-thread, `Repo.update`, le JWT… Publier les trois versions.

---

## Comment reproduire rapidement

```python
import sys; sys.path.insert(0, r"C:\Users\mouan\PycharmProjects\Oktopios\version.0.0.1")
from vm.lexer import tokenize
from vm.parser import Parser
from vm.interpreter import Interpreter
code = 'var a = 5\nif (a > 2 and a < 10) { print("ok") }'
Interpreter().interpret(Parser(list(tokenize(code))).parse())
```

Le site contient aussi `tools/check_examples.py` (dans `oktopios-site`) : il exécute les 163 exemples des leçons. Il permet de vérifier qu'une correction ne casse rien côté apprentissage.
