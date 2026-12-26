"""
native_dsa.py — Structures de données, algorithmes et synchronisation pour
Oktopios (namespaces natifs `Graph`, `Tree`, `Algo`, `Sync`).

Tout est écrit avec la bibliothèque standard Python (aucune dépendance
externe). Les objets (`GraphObj`, `BSTObj`, verrous…) sont renvoyés tels quels
au programme Oktopios et repassés en argument aux fonctions du namespace —
il n'y a donc pas d'état global partagé entre deux programmes.
"""
import heapq as _heapq
import threading as _threading
from collections import deque as _deque

from . ast_nodes import OktopiosList as _OktopiosList


def _pylist(x):
    """Convertit une liste Oktopios (ou tout itérable) en liste Python."""
    return list(x)


# =====================================================================
#  GRAPHE  —  Graph.new / addNode / addEdge / bfs / dfs / shortestPath…
# =====================================================================

class GraphObj:
    def __init__(self, directed=False):
        self.directed = bool(directed)
        self.adj = {}          # noeud -> {voisin: poids}

    def add_node(self, v):
        self.adj.setdefault(v, {})

    def add_edge(self, a, b, w=1):
        self.add_node(a)
        self.add_node(b)
        self.adj[a][b] = w
        if not self.directed:
            self.adj[b][a] = w

    def __repr__(self):
        kind = "orienté" if self.directed else "non orienté"
        return f"Graph({kind}, {len(self.adj)} noeuds)"

    def __str__(self):
        return self.__repr__()


def _graph_bfs(g, start):
    if start not in g.adj:
        return _OktopiosList([])
    seen = {start}
    order = []
    q = _deque([start])
    while q:
        node = q.popleft()
        order.append(node)
        for nxt in g.adj.get(node, {}):
            if nxt not in seen:
                seen.add(nxt)
                q.append(nxt)
    return _OktopiosList(order)


def _graph_dfs(g, start):
    if start not in g.adj:
        return _OktopiosList([])
    seen = set()
    order = []

    def visite(node):
        seen.add(node)
        order.append(node)
        for nxt in g.adj.get(node, {}):
            if nxt not in seen:
                visite(nxt)

    visite(start)
    return _OktopiosList(order)


def _graph_shortest_path(g, start, end):
    """Dijkstra : chemin le plus court (poids >= 0). Renvoie la liste des
    noeuds du chemin, ou null si aucun chemin."""
    if start not in g.adj or end not in g.adj:
        return None
    dist = {start: 0}
    prev = {}
    heap = [(0, start)]
    vus = set()
    while heap:
        d, node = _heapq.heappop(heap)
        if node in vus:
            continue
        vus.add(node)
        if node == end:
            break
        for nxt, w in g.adj.get(node, {}).items():
            nd = d + w
            if nxt not in dist or nd < dist[nxt]:
                dist[nxt] = nd
                prev[nxt] = node
                _heapq.heappush(heap, (nd, nxt))
    if end not in dist:
        return None
    chemin = [end]
    while chemin[-1] != start:
        chemin.append(prev[chemin[-1]])
    chemin.reverse()
    return _OktopiosList(chemin)


def _graph_distance(g, start, end):
    """Distance (somme des poids) du plus court chemin, ou -1 si aucun."""
    chemin = _graph_shortest_path(g, start, end)
    if chemin is None:
        return -1
    total = 0
    items = list(chemin)
    for i in range(len(items) - 1):
        total += g.adj[items[i]][items[i + 1]]
    return total


def _graph_topo_sort(g):
    """Tri topologique (Kahn). Renvoie la liste ordonnée, ou null si cycle."""
    indeg = {v: 0 for v in g.adj}
    for v in g.adj:
        for nxt in g.adj[v]:
            indeg[nxt] = indeg.get(nxt, 0) + 1
    q = _deque(sorted([v for v in indeg if indeg[v] == 0]))
    order = []
    while q:
        node = q.popleft()
        order.append(node)
        for nxt in g.adj.get(node, {}):
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                q.append(nxt)
    if len(order) != len(indeg):
        return None   # cycle détecté
    return _OktopiosList(order)


def _graph_has_cycle(g):
    if g.directed:
        return _graph_topo_sort(g) is None
    # Non orienté : DFS avec parent.
    seen = set()

    def visite(node, parent):
        seen.add(node)
        for nxt in g.adj.get(node, {}):
            if nxt not in seen:
                if visite(nxt, node):
                    return True
            elif nxt != parent:
                return True
        return False

    for v in g.adj:
        if v not in seen:
            if visite(v, None):
                return True
    return False


def _graph_components(g):
    """Composantes connexes (non orienté) : liste de listes de noeuds."""
    seen = set()
    comps = []
    for v in g.adj:
        if v in seen:
            continue
        comp = []
        q = _deque([v])
        seen.add(v)
        while q:
            node = q.popleft()
            comp.append(node)
            for nxt in g.adj.get(node, {}):
                if nxt not in seen:
                    seen.add(nxt)
                    q.append(nxt)
        comps.append(_OktopiosList(comp))
    return _OktopiosList(comps)


GRAPH_NS = {
    "new":        lambda directed=False: GraphObj(directed),
    "addNode":    lambda g, v: (g.add_node(v), v)[1],
    "addEdge":    lambda g, a, b, w=1: (g.add_edge(a, b, w), True)[1],
    "nodes":      lambda g: _OktopiosList(list(g.adj.keys())),
    "neighbors":  lambda g, v: _OktopiosList(list(g.adj.get(v, {}).keys())),
    "edges":      lambda g: _OktopiosList(
                      [_OktopiosList([a, b, w]) for a in g.adj for b, w in g.adj[a].items()]),
    "hasNode":    lambda g, v: v in g.adj,
    "hasEdge":    lambda g, a, b: a in g.adj and b in g.adj[a],
    "weight":     lambda g, a, b: g.adj.get(a, {}).get(b, None),
    "nodeCount":  lambda g: len(g.adj),
    "bfs":        lambda g, start: _graph_bfs(g, start),
    "dfs":        lambda g, start: _graph_dfs(g, start),
    "shortestPath": lambda g, start, end: _graph_shortest_path(g, start, end),
    "distance":   lambda g, start, end: _graph_distance(g, start, end),
    "topoSort":   lambda g: _graph_topo_sort(g),
    "hasCycle":   lambda g: _graph_has_cycle(g),
    "components": lambda g: _graph_components(g),
}


# =====================================================================
#  ARBRE BINAIRE DE RECHERCHE  —  Tree.new / insert / parcours…
# =====================================================================

class _BSTNode:
    __slots__ = ("value", "left", "right")

    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


class BSTObj:
    def __init__(self):
        self.root = None
        self._size = 0

    def insert(self, value):
        if self.root is None:
            self.root = _BSTNode(value)
            self._size += 1
            return
        node = self.root
        while True:
            if value < node.value:
                if node.left is None:
                    node.left = _BSTNode(value)
                    self._size += 1
                    return
                node = node.left
            elif value > node.value:
                if node.right is None:
                    node.right = _BSTNode(value)
                    self._size += 1
                    return
                node = node.right
            else:
                return  # doublon ignoré

    def contains(self, value):
        node = self.root
        while node is not None:
            if value == node.value:
                return True
            node = node.left if value < node.value else node.right
        return False

    def _min_node(self, node):
        while node.left is not None:
            node = node.left
        return node

    def remove(self, value):
        def _rm(node, value):
            if node is None:
                return node, False
            removed = False
            if value < node.value:
                node.left, removed = _rm(node.left, value)
            elif value > node.value:
                node.right, removed = _rm(node.right, value)
            else:
                removed = True
                if node.left is None:
                    return node.right, True
                if node.right is None:
                    return node.left, True
                succ = self._min_node(node.right)
                node.value = succ.value
                node.right, _ = _rm(node.right, succ.value)
            return node, removed

        self.root, removed = _rm(self.root, value)
        if removed:
            self._size -= 1
        return removed

    def height(self):
        def h(node):
            if node is None:
                return 0
            return 1 + max(h(node.left), h(node.right))
        return h(self.root)

    def __repr__(self):
        return f"Tree(BST, {self._size} valeurs)"

    def __str__(self):
        return self.__repr__()


def _bst_preorder(t):      # préfixe : racine, gauche, droite
    out = []

    def go(n):
        if n:
            out.append(n.value); go(n.left); go(n.right)
    go(t.root)
    return _OktopiosList(out)


def _bst_inorder(t):       # infixe : gauche, racine, droite (ordre croissant)
    out = []

    def go(n):
        if n:
            go(n.left); out.append(n.value); go(n.right)
    go(t.root)
    return _OktopiosList(out)


def _bst_postorder(t):     # postfixe : gauche, droite, racine
    out = []

    def go(n):
        if n:
            go(n.left); go(n.right); out.append(n.value)
    go(t.root)
    return _OktopiosList(out)


def _bst_levelorder(t):    # parcours en largeur
    out = []
    if t.root is None:
        return _OktopiosList(out)
    q = _deque([t.root])
    while q:
        n = q.popleft()
        out.append(n.value)
        if n.left:
            q.append(n.left)
        if n.right:
            q.append(n.right)
    return _OktopiosList(out)


def _bst_min(t):
    if t.root is None:
        return None
    return t._min_node(t.root).value


def _bst_max(t):
    if t.root is None:
        return None
    node = t.root
    while node.right is not None:
        node = node.right
    return node.value


TREE_NS = {
    "new":        lambda: BSTObj(),
    "insert":     lambda t, v: (t.insert(v), v)[1],
    "contains":   lambda t, v: t.contains(v),
    "remove":     lambda t, v: t.remove(v),
    "size":       lambda t: t._size,
    "isEmpty":    lambda t: t.root is None,
    "height":     lambda t: t.height(),
    "min":        lambda t: _bst_min(t),
    "max":        lambda t: _bst_max(t),
    # Parcours (noms FR du livre + alias EN)
    "prefix":     lambda t: _bst_preorder(t),
    "preorder":   lambda t: _bst_preorder(t),
    "infix":      lambda t: _bst_inorder(t),
    "inorder":    lambda t: _bst_inorder(t),
    "sorted":     lambda t: _bst_inorder(t),
    "postfix":    lambda t: _bst_postorder(t),
    "postorder":  lambda t: _bst_postorder(t),
    "levelOrder": lambda t: _bst_levelorder(t),
    "bfs":        lambda t: _bst_levelorder(t),
}


# =====================================================================
#  ALGORITHMES  —  tris et recherches (non destructifs)
# =====================================================================

def _bubble(a):
    a = _pylist(a)
    n = len(a)
    for i in range(n):
        for j in range(0, n - i - 1):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
    return _OktopiosList(a)


def _selection(a):
    a = _pylist(a)
    n = len(a)
    for i in range(n):
        m = i
        for j in range(i + 1, n):
            if a[j] < a[m]:
                m = j
        a[i], a[m] = a[m], a[i]
    return _OktopiosList(a)


def _insertion(a):
    a = _pylist(a)
    for i in range(1, len(a)):
        cle = a[i]
        j = i - 1
        while j >= 0 and a[j] > cle:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = cle
    return _OktopiosList(a)


def _quick(a):
    a = _pylist(a)

    def qs(arr):
        if len(arr) <= 1:
            return arr
        pivot = arr[len(arr) // 2]
        gauche = [x for x in arr if x < pivot]
        milieu = [x for x in arr if x == pivot]
        droite = [x for x in arr if x > pivot]
        return qs(gauche) + milieu + qs(droite)

    return _OktopiosList(qs(a))


def _merge(a):
    a = _pylist(a)

    def ms(arr):
        if len(arr) <= 1:
            return arr
        mid = len(arr) // 2
        g = ms(arr[:mid])
        d = ms(arr[mid:])
        res = []
        i = j = 0
        while i < len(g) and j < len(d):
            if g[i] <= d[j]:
                res.append(g[i]); i += 1
            else:
                res.append(d[j]); j += 1
        res.extend(g[i:])
        res.extend(d[j:])
        return res

    return _OktopiosList(ms(a))


def _counting(a):
    a = [int(x) for x in _pylist(a)]
    if not a:
        return _OktopiosList([])
    mn, mx = min(a), max(a)
    comptes = [0] * (mx - mn + 1)
    for x in a:
        comptes[x - mn] += 1
    out = []
    for i, c in enumerate(comptes):
        out.extend([i + mn] * c)
    return _OktopiosList(out)


def _radix(a):
    a = [int(x) for x in _pylist(a)]
    if any(x < 0 for x in a):
        raise ValueError("Algo.radixSort n'accepte que des entiers >= 0")
    if not a:
        return _OktopiosList([])
    maxv = max(a)
    exp = 1
    while maxv // exp > 0:
        seaux = [[] for _ in range(10)]
        for x in a:
            seaux[(x // exp) % 10].append(x)
        a = [x for seau in seaux for x in seau]
        exp *= 10
    return _OktopiosList(a)


def _linear_search(a, target):
    for i, x in enumerate(_pylist(a)):
        if x == target:
            return i
    return -1


def _binary_search(a, target):
    a = _pylist(a)
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] == target:
            return mid
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def _is_sorted(a):
    a = _pylist(a)
    return all(a[i] <= a[i + 1] for i in range(len(a) - 1))


ALGO_NS = {
    "bubbleSort":    _bubble,
    "selectionSort": _selection,
    "insertionSort": _insertion,
    "quickSort":     _quick,
    "mergeSort":     _merge,
    "countingSort":  _counting,
    "radixSort":     _radix,
    "linearSearch":  _linear_search,
    "binarySearch":  _binary_search,
    "isSorted":      _is_sorted,
}


# =====================================================================
#  SYNCHRONISATION  —  Sync.mutex / semaphore / barrier / signal
#  (verrous et primitives threading pour les sections `parallel`)
# =====================================================================

class _SyncHandle:
    """Enveloppe une primitive threading pour un affichage Oktopios lisible
    (`<Sync.mutex>`) au lieu du repr Python brut (`<unlocked _thread.lock ...>`)."""
    __slots__ = ("kind", "inner")

    def __init__(self, kind, inner):
        self.kind = kind
        self.inner = inner

    def __repr__(self):
        return f"<Sync.{self.kind}>"

    __str__ = __repr__


SYNC_NS = {
    # Verrou d'exclusion mutuelle
    "mutex":    lambda: _SyncHandle("mutex", _threading.Lock()),
    "lock":     lambda m: m.inner.acquire(),
    "unlock":   lambda m: (m.inner.release(), True)[1],
    "tryLock":  lambda m: m.inner.acquire(blocking=False),
    # Verrou réentrant
    "rlock":    lambda: _SyncHandle("rlock", _threading.RLock()),
    # Sémaphore
    "semaphore": lambda n=1: _SyncHandle("semaphore", _threading.Semaphore(int(n))),
    "acquire":  lambda s: s.inner.acquire(),
    "release":  lambda s: (s.inner.release(), True)[1],
    # Barrière (rendez-vous de N threads)
    "barrier":  lambda n: _SyncHandle("barrier", _threading.Barrier(int(n))),
    "wait":     lambda b: b.inner.wait(),
    # Signal / attente (événement bas niveau — « attente et signal »)
    "signal":   lambda: _SyncHandle("signal", _threading.Event()),
    "set":      lambda e: (e.inner.set(), True)[1],
    "clear":    lambda e: (e.inner.clear(), True)[1],
    "isSet":    lambda e: e.inner.is_set(),
    "waitSignal": lambda e, timeout=None: e.inner.wait(None if timeout is None else float(timeout)),
}


# =====================================================================
#  Export
# =====================================================================

NativeDSAFuncs = {
    "Graph": GRAPH_NS,
    "Tree":  TREE_NS,
    "Algo":  ALGO_NS,
    "Sync":  SYNC_NS,
}
