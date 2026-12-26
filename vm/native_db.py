"""
native_db.py — Accès MongoDB pour Oktopios (namespace `Mongo`).

S'appuie sur `pymongo`, installé à la demande :  pip install oktopios[mongo]
Si `pymongo` est absent, chaque appel lève un message clair expliquant quoi
installer (le cœur d'Oktopios reste léger).

    inject Mongo
    var cli = Mongo.connect("mongodb://localhost:27017")
    var db  = Mongo.database(cli, "test")
    var col = Mongo.collection(db, "users")
    Mongo.insert(col, { "nom": "Awa", "age": 20 })
    print(Mongo.find(col, { "age": 20 }))
    Mongo.close(cli)
"""
from . ast_nodes import OktopiosList as _OktopiosList, OktopiosMap as _OktopiosMap

try:
    import pymongo as _pymongo
except ImportError:
    _pymongo = None


def _require():
    if _pymongo is None:
        raise ImportError(
            "Le module Python 'pymongo' n'est pas installé. "
            "Lancez : pip install oktopios[mongo]  (ou : pip install pymongo) "
            "pour utiliser le namespace Mongo."
        )
    return _pymongo


def _as_pydict(x):
    """Convertit un map Oktopios en dict Python (profond)."""
    if isinstance(x, dict):
        return {k: _as_pydict(v) for k, v in dict(x).items()}
    if isinstance(x, (list, _OktopiosList)):
        return [_as_pydict(v) for v in x]
    return x


def _doc_out(doc):
    """Convertit un document Mongo en map Oktopios (l'_id devient une chaîne)."""
    if doc is None:
        return None
    out = {}
    for k, v in doc.items():
        if k == "_id":
            out[k] = str(v)
        elif isinstance(v, dict):
            out[k] = _doc_out(v)
        elif isinstance(v, list):
            out[k] = _OktopiosList([_doc_out(i) if isinstance(i, dict) else i for i in v])
        else:
            out[k] = v
    return _OktopiosMap(out)


def _connect(uri="mongodb://localhost:27017", timeout=2000):
    pm = _require()
    return pm.MongoClient(str(uri), serverSelectionTimeoutMS=int(timeout))


def _find(coll, query=None):
    q = _as_pydict(query) if query is not None else {}
    return _OktopiosList([_doc_out(d) for d in coll.find(q)])


def _find_one(coll, query=None):
    q = _as_pydict(query) if query is not None else {}
    return _doc_out(coll.find_one(q))


def _insert(coll, doc):
    res = coll.insert_one(_as_pydict(doc))
    return str(res.inserted_id)


def _insert_many(coll, docs):
    res = coll.insert_many([_as_pydict(d) for d in docs])
    return _OktopiosList([str(i) for i in res.inserted_ids])


def _update(coll, query, new_values, many=False):
    q = _as_pydict(query)
    upd = {"$set": _as_pydict(new_values)}
    res = coll.update_many(q, upd) if many else coll.update_one(q, upd)
    return res.modified_count


def _delete(coll, query, many=False):
    q = _as_pydict(query)
    res = coll.delete_many(q) if many else coll.delete_one(q)
    return res.deleted_count


NativeDbFuncs = {
    "Mongo": {
        "connect":    lambda uri="mongodb://localhost:27017", timeout=2000: _connect(uri, timeout),
        "database":   lambda client, name: client[str(name)],
        "collection": lambda db, name: db[str(name)],
        "insert":     lambda coll, doc: _insert(coll, doc),
        "insertMany": lambda coll, docs: _insert_many(coll, docs),
        "find":       lambda coll, query=None: _find(coll, query),
        "findOne":    lambda coll, query=None: _find_one(coll, query),
        "update":     lambda coll, query, values: _update(coll, query, values, False),
        "updateMany": lambda coll, query, values: _update(coll, query, values, True),
        "delete":     lambda coll, query: _delete(coll, query, False),
        "deleteMany": lambda coll, query: _delete(coll, query, True),
        "count":      lambda coll, query=None: coll.count_documents(_as_pydict(query) if query is not None else {}),
        "drop":       lambda coll: (coll.drop(), True)[1],
        "close":      lambda client: (client.close(), True)[1],
    }
}
