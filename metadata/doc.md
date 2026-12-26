# 📘 Documentation Oktopios

> 🐙 **Apprendre Oktopios gratuitement, dans le navigateur :** https://oktopios.ssafir.com
> (leçons interactives, exemples exécutables). Historique complet des versions : `CHANGELOG.md`.

## Nouveautés v0.1.0 (résumé — exemples complets dans le README)

- **`neuron_loop` / `__matches_db__`** : mémoire associative à 5 catégories,
  verbes `select`/`insert`/`update`/`delete`/`reflexion`, seuil de
  déclenchement, propagation synaptique, persistance disque
- **Architecture multi-agents** : `heart{}` (isolé)/`core{}` (partagé),
  `director`/`supervisor`/`agent`/`secretary` + `MultiAgent.run()`,
  `Tentacle.create()`, `Scheduler`, `Monitor`
- **`AdaptiveEngine`** : IAModule → analyse → décision → action → feedback
  → apprentissage (mémoire `neuron_loop` dédiée)
- **`IAModule`** : Ollama/DeepSeek/StarCoder (les deux derniers routent vers
  Ollama local par défaut, sans clé), retry, fallback en cascade, streaming
- **`DataImport`/`Recognize`** : connecteurs json/excel/sql/mysql, empreintes
  faciale/vocale hors-ligne (extras `pip install oktopios[data|recognition|ia]`)
- **Boucles** : `spiral`/`wave`/`sectors` (parcours géométriques distincts,
  pas des variantes de `for`), `parallel` sur de vrais threads
- **Langage** : littéral `null`, déclarations multiples (`var x, y : int = 1, 2`
  et `var x = 1, y = 2`), valeurs par défaut selon le type
- ⚠️ **6 nouveaux mots réservés** : `null`, `count`, `rows`, `cols`,
  `amplitude`, `parallel` — voir `CHANGELOG.md` si du code existant les utilisait

## Variables

```okp
var x: int = 10          // variable mutable, typée
var y = 3.14             // type inféré (float)
val PI: float = 3.14159  // constante, ne peut pas être réassignée
var msg: string = "Salut"
var flag: bool = true
```

## Fonctions

```okp
// Déclaration simple
fun saluer(nom: string) {
    print("Bonjour " + nom)
}
saluer("Ali")

// Avec type de retour
fun addition(a: int, b: int): int {
    return a + b
}
print(addition(3, 4))   // 7

// Valeur par défaut
fun accueillir(prenom: string = "ami") {
    print("Salut " + prenom)
}
accueillir()          // Salut ami
accueillir("Nina")    // Salut Nina

// Expression courte
fun carre(n: int): int = n * n

// Surcharge (même nom, paramètres différents)
fun calcule(a: int, b: int): int { return a + b }
fun calcule(a: int, b: int, c: int): int { return (a + b) * c }
print(calcule(2, 3))      // 5
print(calcule(2, 3, 4))   // 20

// Fonctions imbriquées
fun externe() {
    var msg = "Salut"
    fun interne() { print(msg) }
    interne()
}
```

## Lambdas

```okp
val doubler = lambda(x: int) => x * 2
print(doubler(5))   // 10

var adder = lambda(a: int, b: int) => a + b
print(adder(3, 4))  // 7

// Composition de fonctions
val composer = lambda(f, g) => lambda(x) => f(g(x))
val incr = lambda(x: int) => x + 1
val doubleApresIncr = composer(doubler, incr)
print(doubleApresIncr(4))   // 10
```

## Conditions

```okp
var n: int = 42

if n > 0 {
    print("Positif")
} elif n == 0 {
    print("Zéro")
} else {
    print("Négatif")
}

// Switch
switch (n) {
    case 1 { print("Un") }
    case 42 { print("La réponse !") }
    default { print("Autre") }
}
```

## Boucles

```okp
// Boucle classique
loop (i = 0; i < 5; i += 1) {
    print(i)
}

// While
var i = 0
while i < 3 {
    print(i)
    i += 1
}

// For-each
var noms: string[] = ["Ali", "Nina", "Sam"]
for (nom in noms) {
    print(nom)
}

// Boucle filtrante
var nums: int[] = [1, 2, 3, 4, 5, 6]
filterLoop (x in nums) where (x % 2 == 0) {
    print(x)   // 2, 4, 6
}

// Boucle triante
sortLoop (x in nums) order asc {
    print(x)
}

// Boucle avec when (switch intégré)
loop (i = 0; i < 5; i += 1) when (i) {
    is 1 => { print("Un") }
    is 3 => { print("Trois") }
    default => { print(i) }
}
```

## Classes

```okp
class Animal {
    var nom: string
    var age: int

    fun __construct(n: string, a: int) {
        this.nom = n
        this.age = a
    }

    fun parler(): string {
        return this.nom + " parle !"
    }

    fun __destruct() {
        print("Animal " + this.nom + " libéré")
    }
}

var chien = new Animal("Rex", 3)
print(chien.parler())
print(chien.nom)
```

## Héritage

```okp
class Chien extends Animal {
    var race: string

    fun __construct(n: string, a: int, r: string) {
        super(n, a)
        this.race = r
    }

    override fun parler(): string {
        return this.nom + " aboie !"
    }
}

var rex = new Chien("Rex", 3, "Labrador")
print(rex.parler())   // Rex aboie !
```

## Classes abstraites et interfaces

```okp
interface IAnimal {
    fun parler(): string
    fun bouger(): void
}

abstract class Vertebre {
    var nom: string
    abstract fun respirer(): void
}

class Humain extends Vertebre implements IAnimal {
    fun __construct(n: string) { this.nom = n }

    invoke fun parler(): string { return "Je parle" }
    invoke fun bouger(): void { print("Je marche") }
    override fun respirer(): void { print("Je respire") }
}
```

## Énumérations

```okp
enum Couleur {
    ROUGE,
    VERT,
    BLEU
}

var c = Couleur.ROUGE
if c == Couleur.ROUGE {
    print("C'est rouge !")
}
```

## Gestion des erreurs

```okp
try {
    var x: int = 10 / 0
} catch (err) {
    print("Erreur : " + err)
} finally {
    print("Toujours exécuté")
}

// Lever une exception
fun diviser(a: int, b: int): float {
    if b == 0 { throw "Division par zéro !" }
    return a / b
}
```

## Modules natifs

```okp
inject Math
inject String
inject Time
inject IO

print(Math.sqrt(16))           // 4.0
print(Math.abs(-5))            // 5
print(Math.floor(3.7))         // 3
print(Math.pow(2, 10))         // 1024.0

print(String.upper("hello"))   // HELLO
print(String.lower("MONDE"))   // monde
print(String.length("okp"))    // 3
print(String.contains("oktopios", "okto"))  // true

print(Time.date())             // 2025-xx-xx xx:xx:xx

// Alias
inject Math as math
print(math.sin(0))    // 0.0
```

## Importation de fichiers

```okp
// Dans helpers.okp :
//   fun aide() { print("Je suis un helper") }

import "helpers.okp"
aide()

// Importation avec alias
import "helpers.okp" as h
h.aide()
```

## f-strings

```okp
var nom = "Oktopios"
var version = 1
print(f"Bienvenue dans {nom} v{version} !")
```

## Modificateurs d'accès

```okp
class Compte {
    private var solde: float
    public var proprietaire: string

    fun __construct(nom: string, montant: float) {
        this.proprietaire = nom
        this.solde = montant
    }

    public fun getSolde(): float {
        return this.solde
    }
}
```

## Structures de données, algorithmes, événements & synchronisation

```okp
// Graphes : BFS/DFS, plus court chemin (Dijkstra), tri topologique, cycles
inject Graph
var g = Graph.new(false)            // false = non orienté
Graph.addEdge(g, "A", "B", 1)
Graph.addEdge(g, "B", "C", 2)
print(Graph.shortestPath(g, "A", "C"))   // ["A","B","C"]
print(Graph.topoSort(Graph.new(true)))   // tri topo d'un graphe orienté

// Arbre binaire de recherche : insert + parcours préfixe/infixe/postfixe/largeur
inject Tree
var t = Tree.new()
for (v in [5, 3, 8, 1, 4]) { Tree.insert(t, v) }
print(Tree.infix(t))      // [1,3,4,5,8]  (ordre croissant)
print(Tree.prefix(t))     // préfixe (racine, gauche, droite)
print(Tree.levelOrder(t)) // parcours en largeur

// Algorithmes : tris et recherches (non destructifs)
inject Algo
print(Algo.quickSort([5, 2, 9, 1]))       // [1,2,5,9]
print(Algo.binarySearch([1, 3, 5, 7], 5)) // 2
// aussi : bubbleSort, selectionSort, insertionSort, mergeSort, countingSort,
//         radixSort, linearSearch, isSorted

// Événements (émetteur façon Node.js)
inject Event
fun onMsg(x: any): any { print("reçu: " + x) return null }
var bus = Event.create()
Event.on(bus, "msg", onMsg)
Event.emit(bus, "msg", "coucou")   // appelle les gestionnaires

// Synchronisation (sections parallel) : verrous, sémaphores, barrières, signaux
inject Sync
var m = Sync.mutex()
Sync.lock(m)
// ... section critique ...
Sync.unlock(m)
// aussi : semaphore(n)/acquire/release, barrier(n)/wait, signal()/set/clear/waitSignal
```

## Deep learning, graphiques, tortue, fenêtres, MongoDB

```okp
// Réseau de neurones (deep learning) — pur Python, aucune dépendance
inject NN
var reseau = NN.new([2, 4, 1])       // 2 entrées, couche cachée 4, 1 sortie
var X = [[0,0],[0,1],[1,0],[1,1]]
var Y = [[0],[1],[1],[0]]            // XOR
NN.train(reseau, X, Y, 4000, 0.5)
print(NN.predict(reseau, [1, 0]))    // ~ [0.9...]
// (évitez le nom de variable `net` : c'est un mot-clé réservé)

// Graphiques → SVG (style matplotlib, sans dépendance)
inject Chart
var svg = Chart.bar(["Lun","Mar","Mer"], [3, 7, 5], "Ventes")
Chart.save(svg, "ventes.svg")
// aussi : Chart.line(valeurs), Chart.pie(labels, valeurs), Chart.scatter(points)

// Dessin tortue → SVG
inject Turtle
var t = Turtle.new(300, 300)
for (i in [1,2,3,4]) { Turtle.forward(t, 80) Turtle.left(t, 90) }   // carré
Turtle.save(t, "carre.svg")

// Fenêtres graphiques (Tkinter, bibliothèque standard)
inject Window
fun bonjour(): any { Window.alert(w, "Salut 🐙") return null }
var w = Window.new("Ma fenêtre", 320, 200)
Window.label(w, "Bienvenue")
Window.button(w, "Cliquez", bonjour)   // bonjour() appelée au clic
Window.run(w)                           // boucle d'événements (bloquant)

// MongoDB (pip install oktopios[mongo])
inject Mongo
var cli = Mongo.connect("mongodb://localhost:27017")
var col = Mongo.collection(Mongo.database(cli, "test"), "users")
Mongo.insert(col, { "nom": "Awa", "age": 20 })
print(Mongo.find(col, { "age": 20 }))
Mongo.close(cli)
```
