"""
test_interpreter.py — Tests d'intégration de l'interpréteur Oktopios.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from vm.lexer import tokenize
from vm.parser import Parser
from vm.interpreter import Interpreter


def run(code: str, capsys=None):
    tokens = list(tokenize(code))
    ast = Parser(tokens).parse()
    Interpreter().interpret(ast)
    if capsys:
        return capsys.readouterr().out.strip()
    return None


def out(code: str, capsys) -> str:
    return run(code, capsys)


# ── Valeurs primitives ────────────────────────────────────────────────────────

def test_print_entier(capsys):
    assert out("print(42)", capsys) == "42"


def test_print_float(capsys):
    assert out("print(3.14)", capsys) == "3.14"


def test_print_string(capsys):
    assert out('print("Bonjour")', capsys) == "Bonjour"


def test_print_bool_true(capsys):
    assert out("print(true)", capsys) == "true"


def test_print_bool_false(capsys):
    assert out("print(false)", capsys) == "false"


# ── Arithmétique ──────────────────────────────────────────────────────────────

def test_addition(capsys):
    assert out("print(3 + 4)", capsys) == "7"


def test_soustraction(capsys):
    assert out("print(10 - 3)", capsys) == "7"


def test_multiplication(capsys):
    assert out("print(3 * 4)", capsys) == "12"


def test_division(capsys):
    result = out("print(10 / 4)", capsys)
    assert float(result) == pytest.approx(2.5)


def test_modulo(capsys):
    assert out("print(10 % 3)", capsys) == "1"


def test_priorite_ops(capsys):
    assert out("print(2 + 3 * 4)", capsys) == "14"


def test_parentheses(capsys):
    assert out("print((2 + 3) * 4)", capsys) == "20"


# ── Variables ─────────────────────────────────────────────────────────────────

def test_var_int(capsys):
    assert out("var x: int = 99\nprint(x)", capsys) == "99"


def test_var_reassign(capsys):
    assert out("var x = 1\nx = 2\nprint(x)", capsys) == "2"


def test_val_immutable():
    with pytest.raises(Exception):
        run("val x = 5\nx = 6")


def test_var_string(capsys):
    assert out('var s = "ok"\nprint(s)', capsys) == "ok"


def test_concat_string(capsys):
    assert out('print("Hello" + " " + "World")', capsys) == "Hello World"


# ── Fonctions ─────────────────────────────────────────────────────────────────

def test_fun_call(capsys):
    code = "fun double(n: int): int { return n * 2 }\nprint(double(5))"
    assert out(code, capsys) == "10"


def test_fun_default_param(capsys):
    code = 'fun salut(nom: string = "ami") { print(nom) }\nsalut()'
    assert out(code, capsys) == "ami"


def test_fun_default_override(capsys):
    code = 'fun salut(nom: string = "ami") { print(nom) }\nsalut("Ali")'
    assert out(code, capsys) == "Ali"


def test_fun_surcharge(capsys):
    code = """
fun f(a: int): int { return a }
fun f(a: int, b: int): int { return a + b }
print(f(5))
print(f(3, 4))
"""
    lines = out(code, capsys).split("\n")
    assert lines[0] == "5"
    assert lines[1] == "7"


def test_recursion(capsys):
    code = """
fun fact(n: int): int {
    if(n <= 1) { return 1 }
    return n * fact(n - 1)
}
print(fact(6))
"""
    assert out(code, capsys) == "720"


def test_fun_imbriquee(capsys):
    code = """
fun externe() {
    var msg: string = "Salut"
    fun interne() { print(msg) }
    interne()
}
externe()
"""
    assert out(code, capsys) == "Salut"


# ── Lambda ────────────────────────────────────────────────────────────────────

def test_lambda_simple(capsys):
    assert out("val double = lambda(n: int) => n * 2\nprint(double(5))", capsys) == "10"


def test_lambda_multi_param(capsys):
    assert out("val add = lambda(a: int, b: int) => a + b\nprint(add(3, 4))", capsys) == "7"


# ── Conditions ────────────────────────────────────────────────────────────────

def test_if_vrai(capsys):
    assert out("if(true) { print(1) }", capsys) == "1"


def test_if_faux(capsys):
    assert out("if(false) { print(1) } else { print(0) }", capsys) == "0"


def test_if_elif(capsys):
    code = "var n = 5\nif(n > 10) { print(\"grand\") } elif(n == 5) { print(\"cinq\") } else { print(\"autre\") }"
    assert out(code, capsys) == "cinq"


def test_comparaison_egalite(capsys):
    assert out("print(3 == 3)", capsys) == "true"


def test_comparaison_inegalite(capsys):
    assert out("print(3 != 4)", capsys) == "true"


# ── Boucles ───────────────────────────────────────────────────────────────────

def test_while(capsys):
    code = "var i = 0\nwhile(i < 3) { print(i)\ni += 1 }"
    lines = out(code, capsys).split("\n")
    assert lines == ["0", "1", "2"]


def test_for_cstyle(capsys):
    code = "for(var i: int = 0; i < 3; i += 1) { print(i) }"
    lines = out(code, capsys).split("\n")
    assert lines == ["0", "1", "2"]


def test_for_each(capsys):
    code = "var nums: int[] = [1, 2, 3]\nfor(n in nums) { print(n) }"
    lines = out(code, capsys).split("\n")
    assert lines == ["1", "2", "3"]


def test_break(capsys):
    code = "var i = 0\nwhile(i < 10) { if(i == 3) { break }\nprint(i)\ni += 1 }"
    lines = out(code, capsys).split("\n")
    assert "3" not in lines
    assert lines[-1] == "2"


# ── Classes ───────────────────────────────────────────────────────────────────

def test_class_instanciation(capsys):
    code = """
class Point {
    var x: int
    var y: int
    fun __construct(px: int, py: int) {
        this.x = px
        this.y = py
    }
    fun afficher(): string {
        return "(" + this.x + ", " + this.y + ")"
    }
}
var p = new Point(3, 4)
print(p.afficher())
"""
    assert out(code, capsys) == "(3, 4)"


def test_class_heritage(capsys):
    code = """
class Animal {
    var nom: string
    fun __construct(n: string) { this.nom = n }
    fun parler(): string { return this.nom + " parle" }
}
class Chien extends Animal {
    override fun parler(): string { return this.nom + " aboie" }
}
var rex = new Chien("Rex")
print(rex.parler())
"""
    assert out(code, capsys) == "Rex aboie"


# ── Modules natifs ────────────────────────────────────────────────────────────

def test_math_sqrt(capsys):
    assert out("inject Math\nprint(Math.sqrt(16))", capsys) == "4.0"


def test_math_abs(capsys):
    assert out("inject Math\nprint(Math.abs(-7))", capsys) == "7"


def test_string_upper(capsys):
    assert out('inject String\nprint(String.upper("hello"))', capsys) == "HELLO"


def test_string_lower(capsys):
    assert out('inject String\nprint(String.lower("MONDE"))', capsys) == "monde"


def test_string_length(capsys):
    assert out('inject String\nprint(String.length("okp"))', capsys) == "3"


# ── Gestion d'erreurs ─────────────────────────────────────────────────────────

def test_variable_inconnue():
    with pytest.raises(Exception):
        run("print(variableInexistante)")


def test_division_par_zero():
    with pytest.raises(Exception):
        run("print(1 / 0)")


def test_try_catch(capsys):
    code = """
try {
    throw "Erreur test"
} catch(e) {
    print("Attrapé")
}
"""
    assert out(code, capsys) == "Attrapé"


# ── Namespace Json ─────────────────────────────────────────────────────────────
# Note: le lexer Oktopios ne supporte pas \" dans les chaînes.
# On utilise la stratégie map Oktopios → stringify → parse pour les tests.

def test_json_is_valid_array(capsys):
    """[1,2,3] est du JSON valide."""
    code = 'inject Json\nprint(Json.isValid("[1,2,3]"))'
    assert out(code, capsys) == "true"


def test_json_is_valid_false(capsys):
    """Une chaîne non-JSON retourne false."""
    code = 'inject Json\nprint(Json.isValid("not json"))'
    assert out(code, capsys) == "false"


def test_json_stringify_is_valid(capsys):
    """stringify d'un entier produit du JSON valide."""
    code = 'inject Json\nprint(Json.isValid(Json.stringify(42)))'
    assert out(code, capsys) == "true"


def test_json_stringify_map_roundtrip(capsys):
    """Un map Oktopios peut être stringify puis re-parsé, et Json.get fonctionne."""
    code = """inject Json
var m = {"score": 99, "ok": true}
var s = Json.stringify(m)
var parsed = Json.parse(s)
print(Json.get(parsed, "score"))"""
    assert out(code, capsys) == "99"


def test_json_has_true(capsys):
    """Json.has retourne true si la clé existe."""
    code = """inject Json
var m = {"x": 1}
var s = Json.stringify(m)
var obj = Json.parse(s)
print(Json.has(obj, "x"))"""
    assert out(code, capsys) == "true"


def test_json_has_false(capsys):
    """Json.has retourne false si la clé est absente."""
    code = """inject Json
var m = {"x": 1}
var s = Json.stringify(m)
var obj = Json.parse(s)
print(Json.has(obj, "missing"))"""
    assert out(code, capsys) == "false"


def test_json_set(capsys):
    """Json.set met à jour une valeur et retourne un nouvel objet."""
    code = """inject Json
var m = {"x": 1}
var s = Json.stringify(m)
var obj = Json.parse(s)
var obj2 = Json.set(obj, "x", 99)
print(Json.get(obj2, "x"))"""
    assert out(code, capsys) == "99"


def test_json_merge(capsys):
    """Json.merge fusionne deux objets."""
    code = """inject Json
var a = {"x": 1}
var b = {"y": 2}
var sa = Json.stringify(a)
var sb = Json.stringify(b)
var merged = Json.merge(Json.parse(sa), Json.parse(sb))
print(Json.has(merged, "x"))
print(Json.has(merged, "y"))"""
    lines = out(code, capsys).split("\n")
    assert lines[0] == "true"
    assert lines[1] == "true"


def test_json_keys(capsys):
    """Json.keys retourne les clés de premier niveau."""
    code = """inject Json
inject List
var m = {"a": 1, "b": 2}
var obj = Json.parse(Json.stringify(m))
var k = Json.keys(obj)
print(List.contains(k, "a"))
print(List.contains(k, "b"))"""
    lines = out(code, capsys).split("\n")
    assert lines[0] == "true"
    assert lines[1] == "true"


def test_json_get_default(capsys):
    """Json.get retourne null si la clé est absente sans default."""
    code = """inject Json
var m = {"z": 7}
var obj = Json.parse(Json.stringify(m))
print(Json.get(obj, "missing", "fallback"))"""
    assert out(code, capsys) == "fallback"


def test_json_file_roundtrip(capsys, tmp_path):
    """Json.toFile puis Json.fromFile reconstituent le même objet."""
    import os
    filepath = str(tmp_path / "test.json")
    code = f"""inject Json
var m = {{"val": 42}}
Json.toFile("{filepath}", m)
var loaded = Json.fromFile("{filepath}")
print(Json.get(loaded, "val"))"""
    assert out(code, capsys) == "42"


# ── Namespace Hash ────────────────────────────────────────────────────────────

def test_hash_sha256(capsys):
    result = out('inject Hash\nprint(Hash.sha256("hello"))', capsys)
    assert result == "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"


def test_hash_md5(capsys):
    result = out('inject Hash\nprint(Hash.md5("hello"))', capsys)
    assert result == "5d41402abc4b2a76b9719d911017c592"


def test_hash_sha1(capsys):
    result = out('inject Hash\nprint(Hash.sha1("hello"))', capsys)
    assert result == "aaf4c61ddcc5e8a2dabede0f3b482cd9aea9434d"


def test_hash_sha512_length(capsys):
    result = out('inject Hash\nprint(Hash.sha512("hello"))', capsys)
    assert len(result) == 128  # SHA-512 → 64 octets → 128 hex chars


def test_hash_b64_roundtrip(capsys):
    result = out(
        'inject Hash\nvar enc = Hash.b64encode("Oktopios")\nprint(Hash.b64decode(enc))',
        capsys,
    )
    assert result == "Oktopios"


def test_hash_b64url_roundtrip(capsys):
    result = out(
        'inject Hash\nvar t = Hash.b64urlEncode("user:42")\nprint(Hash.b64urlDecode(t))',
        capsys,
    )
    assert result == "user:42"


def test_hash_compare_equal(capsys):
    result = out(
        'inject Hash\nvar h = Hash.sha256("secret")\nprint(Hash.compare(h, h))',
        capsys,
    )
    assert result == "true"


def test_hash_compare_different(capsys):
    result = out(
        'inject Hash\nprint(Hash.compare(Hash.sha256("a"), Hash.sha256("b")))',
        capsys,
    )
    assert result == "false"


def test_hash_hmac_deterministic(capsys):
    code = 'inject Hash\nvar s1 = Hash.hmac("k","m")\nvar s2 = Hash.hmac("k","m")\nprint(Hash.compare(s1, s2))'
    assert out(code, capsys) == "true"


# ── Namespace Stats ────────────────────────────────────────────────────────────

def test_stats_mean(capsys):
    result = out("inject Stats\nprint(Stats.mean([2, 4, 6]))", capsys)
    assert float(result) == pytest.approx(4.0)


def test_stats_median_odd(capsys):
    result = out("inject Stats\nprint(Stats.median([1, 3, 5]))", capsys)
    assert float(result) == pytest.approx(3.0)


def test_stats_median_even(capsys):
    result = out("inject Stats\nprint(Stats.median([1, 2, 3, 4]))", capsys)
    assert float(result) == pytest.approx(2.5)


def test_stats_mode(capsys):
    result = out("inject Stats\nprint(Stats.modeOf([1, 2, 2, 3]))", capsys)
    assert float(result) == pytest.approx(2.0)


def test_stats_variance(capsys):
    result = out("inject Stats\nprint(Stats.variance([2, 4, 4, 4, 5, 5, 7, 9]))", capsys)
    assert float(result) == pytest.approx(4.571428, rel=1e-4)


def test_stats_stddev(capsys):
    result = out("inject Stats\nprint(Stats.stddev([2, 4, 4, 4, 5, 5, 7, 9]))", capsys)
    assert float(result) == pytest.approx(2.138089, rel=1e-4)


def test_stats_range(capsys):
    result = out("inject Stats\nprint(Stats.range([1, 5, 3, 9, 2]))", capsys)
    assert float(result) == pytest.approx(8.0)


def test_stats_normalize(capsys):
    result = out("inject Stats\nvar n = Stats.normalize([0, 5, 10])\nprint(n[1])", capsys)
    assert float(result) == pytest.approx(0.5)


def test_stats_zscore_mean_zero(capsys):
    # z-scores de [2,4,6] ont une moyenne de 0
    code = (
        "inject Stats\n"
        "var z = Stats.zscore([2, 4, 6])\n"
        "print(Stats.mean(z))"
    )
    result = out(code, capsys)
    assert abs(float(result)) < 1e-9


def test_stats_correlation_perfect(capsys):
    result = out("inject Stats\nprint(Stats.correlation([1,2,3,4,5],[2,4,6,8,10]))", capsys)
    assert float(result) == pytest.approx(1.0, rel=1e-6)


def test_stats_correlation_negative(capsys):
    result = out("inject Stats\nprint(Stats.correlation([1,2,3],[6,4,2]))", capsys)
    assert float(result) == pytest.approx(-1.0, rel=1e-6)


def test_stats_percentile_50(capsys):
    result = out("inject Stats\nprint(Stats.percentile([1,2,3,4,5], 50))", capsys)
    assert float(result) == pytest.approx(3.0)


def test_stats_iqr(capsys):
    result = out("inject Stats\nprint(Stats.iqr([1,2,3,4,5,6,7]))", capsys)
    assert float(result) == pytest.approx(3.0)


def test_stats_quartiles_length(capsys):
    result = out("inject Stats\nvar q = Stats.quartiles([1,2,3,4,5,6,7])\nprint(Stats.size(q))", capsys)
    assert result == "3"


def test_stats_describe_keys(capsys):
    code = (
        "inject Stats\n"
        "var d = Stats.describe([1,2,3,4,5])\n"
        'print(d["mean"])'
    )
    result = out(code, capsys)
    assert float(result) == pytest.approx(3.0)


def test_stats_count(capsys):
    result = out("inject Stats\nprint(Stats.size([10,20,30]))", capsys)
    assert result == "3"


def test_stats_geomean(capsys):
    result = out("inject Stats\nprint(Stats.geomean([1, 10, 100]))", capsys)
    assert float(result) == pytest.approx(10.0, rel=1e-6)


# ── Réflexion & ORM (base pour un ORM générique) ──────────────────────────────

def test_reflection_type(capsys):
    code = (
        "inject Type\n"
        "class P {\n"
        "    var a: int\n"
        "    fun __construct() { this.a = 5 }\n"
        "}\n"
        "var p = new P()\n"
        "print(Type.className(p))\n"
        "print(Type.isObject(p))\n"
        "print(Type.fields(p))\n"
        "print(Type.get(p, \"a\"))\n"
        "Type.set(p, \"a\", 9)\n"
        "print(Type.get(p, \"a\"))\n"
    )
    assert out(code, capsys) == "P\ntrue\n['a']\n5\n9"


def test_type_create_hydration(capsys):
    # Type.create sans argument : instance nue (constructeur non exécuté),
    # remplie par réflexion — mécanisme d'hydratation d'un ORM.
    code = (
        "inject Type\n"
        "class M {\n"
        "    var v: int\n"
        "    fun __construct(v: int) { this.v = v }\n"
        "}\n"
        "var o = Type.create(\"M\")\n"
        "Type.set(o, \"v\", 7)\n"
        "print(Type.className(o) + \" \" + o.v)\n"
    )
    assert out(code, capsys) == "M 7"


def test_execsql_roundtrip(capsys, tmp_path):
    db = str(tmp_path / "t.db").replace("\\", "/")
    code = (
        "inject DataImport\n"
        f'DataImport.execSQL("{db}", "CREATE TABLE t (x INTEGER)", [])\n'
        f'DataImport.execSQL("{db}", "INSERT INTO t (x) VALUES (?)", [42])\n'
        f'var n = DataImport.execSQL("{db}", "UPDATE t SET x = ? WHERE x = ?", [43, 42])\n'
        "print(n)\n"
        f'print(DataImport.execSQL("{db}", "SELECT x FROM t", []))\n'
    )
    assert out(code, capsys) == "1\n[{'x': 43}]"


def test_list_arg_to_function(capsys):
    # Régression : passer une liste (ou map) en argument d'une fonction/méthode
    # utilisateur ne doit plus planter à la résolution de signature
    # (get_type_name renvoyait l'objet brut au lieu de "list"/"map").
    code = (
        "fun somme(xs: any): int {\n"
        "    var t = 0\n"
        "    for (x in xs) { t = t + x }\n"
        "    return t\n"
        "}\n"
        "print(somme([1, 2, 3]))\n"
    )
    assert out(code, capsys) == "6"


def test_reserved_words_as_member_names(capsys):
    # Mots réservés (count, from...) utilisables comme noms de champ / méthode,
    # accessibles via '.' — indispensable pour une API ORM/SQL naturelle.
    code = (
        "class Q {\n"
        "    var count: int\n"
        "    var cols: string\n"
        "    fun __construct() { this.count = 0 }\n"
        "    fun from(t: string): Q {\n"
        "        this.cols = t\n"
        "        this.count = this.count + 1\n"
        "        return this\n"
        "    }\n"
        "}\n"
        "var q = new Q()\n"
        "q.from(\"users\").from(\"more\")\n"
        "print(q.count + \" \" + q.cols)\n"
    )
    assert out(code, capsys) == "2 more"


def test_class_decorator(capsys):
    code = (
        "inject Type\n"
        "@Entity(\"users\")\n"
        "class U {\n"
        "    var id: int\n"
        "    fun __construct() { this.id = 0 }\n"
        "}\n"
        "var u = new U()\n"
        "print(Type.annotation(u, \"Entity\"))\n"
        "print(Type.hasAnnotation(u, \"Entity\"))\n"
    )
    assert out(code, capsys) == "['users']\ntrue"


def test_field_decorator(capsys):
    code = (
        "inject Type\n"
        "@Entity(\"t\")\n"
        "class M {\n"
        "    @Id\n"
        "    var id: int\n"
        "    @Column(\"full\")\n"
        "    var name: string\n"
        "    fun __construct() { this.id = 0 }\n"
        "}\n"
        "var m = new M()\n"
        "print(Type.fieldAnnotation(m, \"id\", \"Id\"))\n"
        "print(Type.fieldAnnotation(m, \"name\", \"Column\"))\n"
    )
    assert out(code, capsys) == "[]\n['full']"


def test_field_types(capsys):
    # Types déclarés des champs (pour les migrations ORM).
    code = (
        "inject Type\n"
        "class M {\n"
        "    var id: int\n"
        "    var name: string\n"
        "    var price: float\n"
        "    fun __construct() { this.id = 0 }\n"
        "}\n"
        "var m = new M()\n"
        "print(Type.fieldType(m, \"price\"))\n"
        "print(Type.fieldTypes(m))\n"
    )
    assert out(code, capsys) == "float\n{'id': 'int', 'name': 'string', 'price': 'float'}"


def test_oktopios_path_search(monkeypatch, tmp_path):
    # OKTOPIOS_PATH et sys.path (site-packages) sont ajoutés aux chemins de
    # modules -> permet d'utiliser des paquets .okp installés par pip.
    monkeypatch.setenv("OKTOPIOS_PATH", str(tmp_path))
    from vm.interpreter import Interpreter
    interp = Interpreter()
    assert str(tmp_path) in interp.module_search_paths
    import sys as _sys
    assert any(p in interp.module_search_paths for p in _sys.path if p)


def test_template_render(capsys):
    code = (
        "inject Template\n"
        'print(Template.render("Bonjour {{nom}}, {{role|invite}} !", {"nom": "Awa"}))\n'
    )
    assert out(code, capsys) == "Bonjour Awa, invite !"


def test_zip_create_list_read(tmp_path, capsys):
    """Zip.create → Zip.list → Zip.read → Zip.isValid"""
    # Créer deux fichiers temporaires à archiver
    f1 = tmp_path / "hello.txt"
    f2 = tmp_path / "world.txt"
    f1.write_text("Bonjour Oktopios !", encoding="utf-8")
    f2.write_text("Hello World!", encoding="utf-8")

    archive = str(tmp_path / "test.zip").replace("\\", "/")
    src1 = str(f1).replace("\\", "/")
    src2 = str(f2).replace("\\", "/")

    code = (
        "inject Zip\n"
        f'var n = Zip.create("{archive}", ["{src1}", "{src2}"])\n'
        'print(n)\n'
        f'print(Zip.isValid("{archive}"))\n'
        f'var lst = Zip.list("{archive}")\n'
        f'print(Zip.read("{archive}", lst[0]))\n'
    )
    result = out(code, capsys)
    assert "2" in result
    assert "true" in result
    assert "Bonjour Oktopios !" in result


def test_zip_extract(tmp_path, capsys):
    """Zip.create → Zip.extract"""
    import zipfile
    archive = tmp_path / "data.zip"
    with zipfile.ZipFile(archive, "w") as _zf:
        _zf.writestr("msg.txt", "extrait avec succes")

    dest = tmp_path / "out"
    dest.mkdir()
    archive_str = str(archive).replace("\\", "/")
    dest_str = str(dest).replace("\\", "/")
    code = (
        "inject Zip\n"
        f'Zip.extract("{archive_str}", "{dest_str}")\n'
        'print("ok")\n'
    )
    result = out(code, capsys)
    assert result == "ok"
    assert (dest / "msg.txt").read_text(encoding="utf-8") == "extrait avec succes"


def test_text_slugify_and_cases(capsys):
    code = (
        "inject Text\n"
        'print(Text.slugify("Élève à l\'école !"))\n'
        'print(Text.snake("maVariableHTTP"))\n'
        'print(Text.camel("nom_de_famille"))\n'
        'print(Text.pascal("user-profile"))\n'
    )
    assert out(code, capsys).splitlines() == [
        "eleve-a-l-ecole", "ma_variable_http", "nomDeFamille", "UserProfile",
    ]


def test_text_fuzzy(capsys):
    code = (
        "inject Text\n"
        'print(Text.levenshtein("kitten", "sitting"))\n'
        'print(Text.closest("pritn", ["print", "input", "len"]))\n'
        'print(Text.similarity("abc", "abc"))\n'
    )
    assert out(code, capsys).splitlines() == ["3", "print", "1.0"]


def test_text_misc(capsys):
    code = (
        "inject Text\n"
        'print(Text.isPalindrome("Ésope reste ici et se repose"))\n'
        'print(Text.mask("4970123412341234", 4))\n'
        'print(Text.initials("Ali Soule Mouanwiya"))\n'
        'print(Text.wordCount("un deux trois"))\n'
    )
    assert out(code, capsys).splitlines() == [
        "true", "************1234", "ASM", "3",
    ]


# ── Suggestions « Vouliez-vous dire ? » (0.11.0) ─────────────────────────────



def test_suggestion_variable_inconnue():
    msg = _err('var compteur = 3\nprint(compter)')
    assert "Vouliez-vous dire 'compteur'" in msg


def test_suggestion_fonction_inconnue():
    msg = _err('fun saluer(n: string) { print(n) }\nsalur("x")')
    assert "Vouliez-vous dire 'saluer'" in msg
    assert "Vouliez-vous dire 'print'" in _err('pritn(3)')


def test_suggestion_namespace_natif():
    msg = _err('inject Text\nprint(Text.slugfy("A b"))')
    assert "Vouliez-vous dire 'slugify'" in msg
    assert "inject Text" in _err('print(Text.slugify("A b"))')
    assert "Vouliez-vous dire 'Text'" in _err('inject Text\nprint(Txt.slugify("A b"))')


def test_suggestion_absente_si_trop_loin():
    assert "Vouliez-vous dire" not in _err('print(zzzzqqq)')


def test_closest_name_unitaire():
    from vm.suggestions import closest_name
    assert closest_name("lenght", ["length", "list"]) == "length"
    assert closest_name("MyVar", ["myvar", "other"]) == "myvar"
    assert closest_name("f/1", []) is None
    assert closest_name("ab", ["xyz"]) is None



def _err(code: str) -> str:
    with pytest.raises(Exception) as exc:
        run(code)
    return str(exc.value)


def test_any_return_type_accepts_map(capsys):
    # Régression : un type de retour `any` accepte n'importe quelle valeur
    # (ici une map) même sur une fonction libre — requis par les contrôleurs.
    code = (
        "inject Type\n"
        "fun f(x: any): any {\n"
        '    var m = { "k": 1 }\n'
        "    return m\n"
        "}\n"
        "print(Type.type(f(0)))\n"
    )
    assert out(code, capsys) == "map"


def test_server_route_matching():
    # Namespace Server : enregistrement + matching de routes (sans démarrer le
    # serveur bloquant), avec extraction des :params.
    from vm.interpreter import Interpreter
    it = Interpreter()
    it._server_route("GET", "/users/:id", "H")
    h, params = it._match_route("GET", "/users/7")
    assert h == "H" and params == {"id": "7"}
    assert it._match_route("GET", "/users")[0] is None       # arité différente
    assert it._match_route("POST", "/users/7")[0] is None    # méthode différente



def test_do_until(capsys):
    # Régression (0.21.0) : do { } until (cond) — au moins une fois, répète tant
    # que la condition est fausse.
    assert out('var i = 0\nvar r = ""\ndo { r = r + i\n i = i + 1 } until (i >= 3)\nprint(r)', capsys) == "012"
    assert out('var i = 10\nvar n = 0\ndo { n = n + 1 } until (i < 20)\nprint(n)', capsys) == "1"


def test_math_constants(capsys):
    assert out('inject Math\nprint(Math.pi > 3.14 and Math.pi < 3.15)', capsys) == "true"
    assert out('inject Math\nprint(Math.sqrt(9))', capsys) == "3.0"


def test_enum_values(capsys):
    assert out('enum Jour { LUNDI, MARDI }\nprint(Jour.values())', capsys) == "['LUNDI', 'MARDI']"


def test_abstract_class_message():
    from vm.lexer import tokenize as _tk
    from vm.parser import Parser as _P
    from vm.interpreter import Interpreter as _I
    import pytest as _pt
    with _pt.raises(Exception) as exc:
        _I().interpret(_P(list(_tk('abstract class Forme { }\nvar f = new Forme()'))).parse())
    assert "abstraite" in str(exc.value)


def test_in_and_not_in(capsys):
    # Régression (0.20.1) : `in` et `not in` dans conditions et affectations.
    assert out('var l = [1,2,3]\nif (2 in l) { print("oui") }', capsys) == "oui"
    assert out('var l = [1,2,3]\nif (5 not in l) { print("non") }', capsys) == "non"
    assert out('var l = [1,2,3]\nvar x = 5 not in l\nprint(x)', capsys) == "true"
    assert out('var l = [1,2,3]\nprint(2 not in l)', capsys) == "false"


def test_string_escapes_and_block_comments(capsys):
    # Régression (0.20.0) : échappements dans les chaînes et commentaires /* */.
    assert out(r'print("a \" b")', capsys) == 'a " b'
    assert out('/* bloc\n multi */\nprint("apres")', capsys) == "apres"
    assert out('var x = 5 /* inline */\nprint(x)', capsys) == "5"


def test_char_literal(capsys):
    assert out("var c: char = 'a'\nprint(c)", capsys) == "a"


def test_string_indexing(capsys):
    assert out('var s = "Oktopios"\nprint(s[0])\nprint(s[1])', capsys) == "O\nk"


def test_global_len_range_type(capsys):
    assert out('print(len([1,2,3]))', capsys) == "3"
    assert out('print(len("abc"))', capsys) == "3"
    assert out('var r = ""\nfor (i in range(3)) { r = r + i }\nprint(r)', capsys) == "012"
    assert out('print(range(2, 5))', capsys) == "[2, 3, 4]"
    assert out('print(type(5))', capsys) == "int"
    assert out('print(type("x"))', capsys) == "string"
    assert out('print(type([1]))', capsys) == "list"


def test_logical_and_or_not(capsys):
    # Régression (0.19.0) : opérateurs logiques dans les expressions et conditions.
    assert out('var a = 5\nif (a > 2 and a < 10) { print("ok") }', capsys) == "ok"
    assert out('var a = 15\nprint(a > 20 or a > 10)', capsys) == "true"
    assert out('var a = 5\nif (not a > 7) { print("n") }', capsys) == "n"
    # précédence : (true and false) or true
    assert out('print(true and false or true)', capsys) == "true"
    # court-circuit : le côté droit n'est pas évalué si le gauche est faux
    assert out('var x = null\nif (x != null and x > 5) { print("NON") }\nprint("safe")', capsys) == "safe"


def test_return_map_literal(capsys):
    # Régression (0.19.0) : `return { ... }` (DictLiteral hérite de dict, falsy).
    assert out('fun f(): any { return { "a": 1 } }\nprint(f())', capsys) == "{'a': 1}"
    assert out('fun h(): any { return { "n": "Awa" } }\nvar r = h()\nprint(r["n"])', capsys) == "Awa"


def test_return_container_type_equivalence(capsys):
    # map ≡ dict, et list ≡ « T[] » en type de retour.
    assert out('fun d(): dict { return { "k": 1 } }\nprint(d())', capsys) == "{'k': 1}"
    assert out('fun f(): int[] { return [1, 2] }\nprint(f())', capsys) == "[1, 2]"


def test_continue_in_c_style_for(capsys):
    # Régression (0.19.0) : `continue` dans for(init;cond;inc) exécute quand même
    # l'incrément (plus de boucle infinie).
    code = (
        "for (var i: int = 0; i < 5; i += 1) {\n"
        "    if (i == 2) { continue }\n"
        "    print(i)\n"
        "}\n"
    )
    assert out(code, capsys) == "0\n1\n3\n4"


def test_fstring_this_in_method(capsys):
    # Régression (0.19.0) : f"{this.champ}" dans une méthode.
    code = (
        "class C {\n"
        '    var nom: string = "Awa"\n'
        '    fun f(): string { return f"nom={this.nom}" }\n'
        "}\n"
        "print(new C().f())\n"
    )
    assert out(code, capsys) == "nom=Awa"


def test_hash_pbkdf2(capsys):
    # Nouveau (0.18.0) : Hash.pbkdf2 pour le hachage de mot de passe
    # (déterministe par (mot de passe, sel), sensible aux deux).
    code = (
        "inject Hash\n"
        "inject String\n"
        'var h1 = Hash.pbkdf2("secret", "sel")\n'
        'var h2 = Hash.pbkdf2("secret", "sel")\n'
        'var h3 = Hash.pbkdf2("autre", "sel")\n'
        'print(String.length(h1))\n'
        'print(h1 == h2)\n'
        'print(h1 != h3)\n'
    )
    assert out(code, capsys) == "64\ntrue\ntrue"


def test_template_each_loop(capsys):
    # Nouveau (0.17.0) : boucles {{#each liste}}…{{/each}} dans les gabarits,
    # sur une liste de maps, avec variable externe accessible.
    code = (
        "inject Template\n"
        'var arts = [ {"t": "A"}, {"t": "B"} ]\n'
        'var tpl = "{{#each items}}[{{t}}{{sep}}]{{/each}}"\n'
        'print(Template.render(tpl, { "items": arts, "sep": "!" }))\n'
    )
    assert out(code, capsys) == "[A!][B!]"


def test_template_each_nested(capsys):
    # Boucles imbriquées + {{this}} pour un scalaire.
    code = (
        "inject Template\n"
        'var data = [ {"n": "A", "s": ["x", "y"]}, {"n": "B", "s": ["z"]} ]\n'
        'var tpl = "{{#each rows}}{{n}}:{{#each s}}{{this}}{{/each}};{{/each}}"\n'
        'print(Template.render(tpl, { "rows": data }))\n'
    )
    assert out(code, capsys) == "A:xy;B:z;"


def test_version_is_real_not_hardcoded():
    # Régression (0.16.1) : `okp --version` lisait un fichier absent du wheel et
    # retombait sur "0.1.0" code en dur. On lit maintenant la vraie version
    # (metadonnees du paquet installe, sinon metadata/version.txt).
    from vm.main import _version_oktopios
    v = _version_oktopios()
    assert v not in ("0.1.0", "inconnue"), v
    assert v[0].isdigit(), v


def test_list_concat_is_indexable(capsys):
    # Régression (0.16.0) : le résultat d'une concaténation de listes
    # (`liste + [x]`, motif d'accumulation) doit rester indexable — sinon
    # `resultat[0]` levait « Type non indexable : list » (ex. Repo.hydrate).
    code = (
        "var acc = []\n"
        "acc = acc + [10]\n"
        "acc = acc + [20]\n"
        "acc = acc + [30]\n"
        "print(acc[0])\n"
        "print(acc[2])\n"
    )
    assert out(code, capsys) == "10\n30"


def test_execsql_insert_returns_lastrowid(tmp_path):
    # Régression (0.15.0) : execSQL renvoie l'id de la ligne créée sur INSERT
    # (lastrowid), pas le rowcount — requis par l'ORM (save -> nouvel id).
    from vm.native_funcs import _exec_sql
    db = str(tmp_path / "t.db")
    _exec_sql(db, "CREATE TABLE a (id INTEGER PRIMARY KEY, nom TEXT)", [])
    id1 = _exec_sql(db, "INSERT INTO a (nom) VALUES (?)", ["x"])
    id2 = _exec_sql(db, "INSERT INTO a (nom) VALUES (?)", ["y"])
    assert id1 == 1 and id2 == 2


def test_string_split_is_indexable(capsys):
    # Régression (0.14.0) : String.split doit renvoyer une liste indexable
    # (et non une liste Python brute). Débloque le parsing cookie/"sel$hash".
    code = (
        "inject String\n"
        'var parts = String.split("sel$empreinte", "$")\n'
        "print(parts[0])\n"
        "print(parts[1])\n"
    )
    assert out(code, capsys) == "sel\nempreinte"


def test_server_request_exposes_headers():
    # Régression (0.14.0) : la requête construite par le serveur expose `headers`
    # (noms en minuscules) — base de l'authentification du framework.
    import threading, urllib.request
    from vm.interpreter import Interpreter

    it = Interpreter()
    captured = {}

    def handler(req):
        captured.update(dict(req))
        return "ok"

    it._server_route("GET", "/h", handler)
    port = 8731
    th = threading.Thread(target=it._server_run, args=(port, "127.0.0.1"), daemon=True)
    th.start()
    try:
        import time
        time.sleep(0.4)
        r = urllib.request.Request("http://127.0.0.1:%d/h" % port,
                                   headers={"X-Test": "abc"})
        urllib.request.urlopen(r, timeout=3).read()
    finally:
        it._server_shutdown()
    assert "headers" in captured
    hdrs = dict(captured["headers"])
    assert hdrs.get("x-test") == "abc"


def test_server_handles_concurrent_requests():
    # Nouveau (0.17.1) : le serveur est multi-thread — deux requêtes lentes
    # simultanées se recouvrent (durée totale ~= une seule, pas la somme).
    # On mesure avec deux sockets ouvertes en parallèle (un client urllib
    # multi-thread sérialise sur certaines plateformes et fausserait la mesure).
    import socket, threading, time
    from vm.interpreter import Interpreter

    it = Interpreter()

    def slow(req):
        time.sleep(0.4)
        return "ok"

    it._server_route("GET", "/slow", slow)
    port = 8732
    th = threading.Thread(target=it._server_run, args=(port, "127.0.0.1"), daemon=True)
    th.start()
    time.sleep(0.4)

    try:
        socks = [socket.create_connection(("127.0.0.1", port), timeout=5) for _ in range(2)]
        start = time.time()
        for s in socks:
            s.sendall(b"GET /slow HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n")
        for s in socks:
            data = b""
            while b"ok" not in data:
                chunk = s.recv(1024)
                if not chunk:
                    break
                data += chunk
            s.close()
        total = time.time() - start
    finally:
        it._server_shutdown()
    # En concurrence, 2 requêtes de ~0.4s se terminent en nettement moins de 0.8s.
    assert total < 0.7, total


def test_assign_from_call_result(capsys):
    # Régression : réassigner une variable depuis un appel de fonction, y
    # compris dans une boucle (ex. pipeline de middlewares `resp = mw(req, resp)`).
    code = (
        "fun inc(n: int): int { return n + 1 }\n"
        "var acc = 0\n"
        "var fns = [inc, inc, inc]\n"
        "for (g in fns) { acc = g(acc) }\n"
        "print(acc)\n"
    )
    assert out(code, capsys) == "3"


# ── Section 3 du rapport Oktopios Learn — bibliothèque standard ───────────────

def test_string_join_list_first(capsys):
    # 3.2 : String.join(liste, sep) — ordre documenté.
    assert out('inject String\nprint(String.join(["a","b","c"], ", "))', capsys) == "a, b, c"


def test_string_join_legacy_order(capsys):
    # Rétro-compatibilité : String.join(sep, liste) continue de marcher.
    assert out('inject String\nprint(String.join(", ", ["x","y"]))', capsys) == "x, y"


def test_fmt_plural_invariable(capsys):
    # 3.4 : un mot terminé par s/x/z est invariable au pluriel.
    assert out('inject Fmt\nprint(Fmt.plural(3, "bras"))', capsys) == "3 bras"


def test_fmt_plural_regular(capsys):
    assert out('inject Fmt\nprint(Fmt.plural(3, "chat"))', capsys) == "3 chats"
    assert out('inject Fmt\nprint(Fmt.plural(1, "chat"))', capsys) == "1 chat"


def test_fmt_plural_explicit(capsys):
    assert out('inject Fmt\nprint(Fmt.plural(2, "cheval", "chevaux"))', capsys) == "2 chevaux"


def test_text_capitalize(capsys):
    # 3.5 : Text.capitalize existe (harmonisé avec String.capitalize).
    assert out('inject Text\nprint(Text.capitalize("bonjour"))', capsys) == "Bonjour"


def test_csv_stringify_maps(capsys):
    # 3.1 : Csv.stringify accepte une liste de maps (plus d'erreur '.keys').
    code = (
        'inject Csv\n'
        'print(Csv.stringify([{"nom": "Awa", "age": 20}, {"nom": "Bob", "age": 31}]))\n'
    )
    res = out(code, capsys)
    assert "nom,age" in res and "Awa,20" in res and "Bob,31" in res


# ── Section 2 (suite) — switch multi-valeurs / deux-points, module matrix ─────

def test_switch_multi_values(capsys):
    # 2.3 : plusieurs valeurs par case, partageant le même bloc.
    code = (
        'fun classe(x: string): string {\n'
        '    switch (x) {\n'
        '        case "a", "e", "i", "o", "u" { return "voyelle" }\n'
        '        default { return "autre" }\n'
        '    }\n'
        '    return "?"\n'
        '}\n'
        'print(classe("a"))\nprint(classe("i"))\nprint(classe("z"))\n'
    )
    assert out(code, capsys) == "voyelle\nvoyelle\nautre"


def test_switch_colon_syntax(capsys):
    # 2.4 : syntaxe `case x: ...` (deux-points, sans accolades).
    code = (
        'fun jour(n: int): string {\n'
        '    switch (n) {\n'
        '        case 1: return "lundi"\n'
        '        case 6, 7: return "weekend"\n'
        '        default: return "semaine"\n'
        '    }\n'
        '    return "?"\n'
        '}\n'
        'print(jour(1))\nprint(jour(7))\nprint(jour(3))\n'
    )
    assert out(code, capsys) == "lundi\nweekend\nsemaine"


def test_switch_legacy_paren(capsys):
    # Rétro-compatibilité : l'ancienne forme case (expr) { ... }.
    code = 'switch (2) { case (1) { print("un") } case (2) { print("deux") } }'
    assert out(code, capsys) == "deux"


def test_matrix_sparse_namespace(capsys):
    # 2.13 : module `matrix` (minuscule) aligné sur le README — clairsemé.
    code = (
        'inject matrix\n'
        'var m = matrix.new([3, 3])\n'
        'matrix.set(m, [0, 0], 42)\n'
        'matrix.link(m, [0, 0], m, [1, 1])\n'
        'print(matrix.get(m, [0, 0]))\n'
        'print(matrix.traverse(m, [0, 0], "bfs"))\n'
    )
    assert out(code, capsys) == "42\n[[0, 0], [1, 1]]"


def test_matrix_dense_namespace(capsys):
    # 2.13 : matrice dense + opérations add/tensor.
    code = (
        'inject matrix\n'
        'var A = matrix.new([2, 2], true)\n'
        'var B = matrix.new([2, 2], true)\n'
        'matrix.set(A, [0, 0], 1)\n'
        'matrix.set(B, [0, 0], 10)\n'
        'var C = matrix.add(A, B)\n'
        'print(matrix.get(C, [0, 0]))\n'
        'print(matrix.shape(matrix.tensor(A, B)))\n'
    )
    assert out(code, capsys) == "11\n[2, 2, 2, 2]"


# ── Structures de données & algorithmes (namespaces Graph/Tree/Algo/Sync/Event)

def test_graph_bfs_and_shortest_path(capsys):
    code = (
        'inject Graph\n'
        'var g = Graph.new(false)\n'
        'Graph.addEdge(g, "A", "B", 1)\n'
        'Graph.addEdge(g, "B", "C", 2)\n'
        'Graph.addEdge(g, "A", "C", 5)\n'
        'print(Graph.bfs(g, "A"))\n'
        'print(Graph.shortestPath(g, "A", "C"))\n'
        'print(Graph.distance(g, "A", "C"))\n'
    )
    assert out(code, capsys) == "['A', 'B', 'C']\n['A', 'B', 'C']\n3"


def test_graph_toposort_and_cycle(capsys):
    code = (
        'inject Graph\n'
        'var d = Graph.new(true)\n'
        'Graph.addEdge(d, "a", "b")\n'
        'Graph.addEdge(d, "b", "c")\n'
        'print(Graph.topoSort(d))\n'
        'print(Graph.hasCycle(d))\n'
        'Graph.addEdge(d, "c", "a")\n'
        'print(Graph.hasCycle(d))\n'
        'print(Graph.topoSort(d))\n'
    )
    assert out(code, capsys) == "['a', 'b', 'c']\nfalse\ntrue\nnull"


def test_tree_bst_traversals(capsys):
    code = (
        'inject Tree\n'
        'var t = Tree.new()\n'
        'for (v in [5, 3, 8, 1, 4]) { Tree.insert(t, v) }\n'
        'print(Tree.infix(t))\n'      # trié
        'print(Tree.prefix(t))\n'
        'print(Tree.postfix(t))\n'
        'print(Tree.levelOrder(t))\n'
        'print(Tree.contains(t, 4))\n'
        'print(Tree.height(t))\n'
    )
    assert out(code, capsys) == (
        "[1, 3, 4, 5, 8]\n[5, 3, 1, 4, 8]\n[1, 4, 3, 8, 5]\n[5, 3, 8, 1, 4]\ntrue\n3"
    )


def test_algo_sorts(capsys):
    code = (
        'inject Algo\n'
        'var a = [5, 2, 9, 1, 7, 3]\n'
        'print(Algo.bubbleSort(a))\n'
        'print(Algo.quickSort(a))\n'
        'print(Algo.mergeSort(a))\n'
        'print(Algo.countingSort(a))\n'
        'print(Algo.radixSort([170, 45, 75, 2, 802]))\n'
    )
    expected = "[1, 2, 3, 5, 7, 9]"
    assert out(code, capsys) == f"{expected}\n{expected}\n{expected}\n{expected}\n[2, 45, 75, 170, 802]"


def test_algo_search(capsys):
    code = (
        'inject Algo\n'
        'print(Algo.binarySearch([1, 3, 5, 7, 9], 7))\n'
        'print(Algo.linearSearch([10, 20, 30], 30))\n'
        'print(Algo.binarySearch([1, 2, 3], 42))\n'
        'print(Algo.isSorted([1, 2, 2, 3]))\n'
    )
    assert out(code, capsys) == "3\n2\n-1\ntrue"


def test_sync_mutex(capsys):
    code = (
        'inject Sync\n'
        'var m = Sync.mutex()\n'
        'print(Sync.tryLock(m))\n'    # true : libre
        'print(Sync.tryLock(m))\n'    # false : déjà pris (non réentrant)
        'Sync.unlock(m)\n'
        'print("ok")\n'
    )
    assert out(code, capsys) == "true\nfalse\nok"


def test_event_emitter(capsys):
    code = (
        'inject Event\n'
        'var recu = []\n'
        'fun h(x: any): any { recu = recu + [x] return null }\n'
        'var bus = Event.create()\n'
        'Event.on(bus, "msg", h)\n'
        'print(Event.emit(bus, "msg", "a"))\n'
        'print(Event.emit(bus, "msg", "b"))\n'
        'print(recu)\n'
        'print(Event.listenerCount(bus, "msg"))\n'
    )
    assert out(code, capsys) == "1\n1\n['a', 'b']\n1"


def test_event_once(capsys):
    code = (
        'inject Event\n'
        'var n = [0]\n'
        'fun h(x: any): any { n = [n[0] + 1] return null }\n'
        'var bus = Event.create()\n'
        'Event.once(bus, "x", h)\n'
        'Event.emit(bus, "x", 1)\n'
        'Event.emit(bus, "x", 1)\n'   # ne doit plus déclencher
        'print(n)\n'
        'print(Event.listenerCount(bus, "x"))\n'
    )
    assert out(code, capsys) == "[1]\n0"


# ── Vague 2 : deep learning (NN), graphiques (Chart), tortue (Turtle), Mongo ──

def test_nn_learns_xor(capsys):
    code = (
        'inject NN\n'
        'var reseau = NN.new([2, 4, 1], 42)\n'
        'var X = [[0,0],[0,1],[1,0],[1,1]]\n'
        'var Y = [[0],[1],[1],[0]]\n'
        'var perte = NN.train(reseau, X, Y, 3000, 0.5)\n'
        'print(perte < 0.05)\n'
        'var a = NN.predict(reseau, [0,0])\n'
        'var b = NN.predict(reseau, [1,0])\n'
        'print(a[0] < 0.2)\n'
        'print(b[0] > 0.8)\n'
    )
    assert out(code, capsys) == "true\ntrue\ntrue"


def test_chart_svg(capsys):
    code = (
        'inject Chart\n'
        'inject String\n'
        'var bar = Chart.bar(["A","B"], [3, 7], "T")\n'
        'print(String.contains(bar, "<rect") and String.contains(bar, "</svg>"))\n'
        'print(String.contains(Chart.line([1,2,3], ""), "<polyline"))\n'
        'print(String.contains(Chart.pie(["x","y"], [1,1]), "<path"))\n'
    )
    assert out(code, capsys) == "true\ntrue\ntrue"


def test_turtle_svg(capsys):
    code = (
        'inject Turtle\n'
        'inject String\n'
        'var t = Turtle.new(100, 100)\n'
        'for (i in [1,2,3,4]) { Turtle.forward(t, 40) Turtle.left(t, 90) }\n'
        'var svg = Turtle.toSVG(t)\n'
        'print(String.contains(svg, "<line"))\n'
    )
    assert out(code, capsys) == "true"


def test_mongo_graceful_without_pymongo(capsys):
    # Sans pymongo installé, Mongo.connect doit lever une erreur claire.
    import pytest
    try:
        import pymongo  # noqa: F401
        pytest.skip("pymongo installé : le chemin d'erreur gracieuse ne s'applique pas")
    except ImportError:
        pass
    import vm.interpreter as I
    it = I.Interpreter()
    assert "Mongo" in it.native_funcs
    try:
        it.native_funcs["Mongo"]["connect"]("mongodb://localhost")
        assert False, "aurait dû lever ImportError"
    except Exception as e:
        assert "pymongo" in str(e)


def test_window_namespace_registered():
    # On ne crée pas de fenêtre (bloquant/GUI) ; on vérifie l'enregistrement.
    import vm.interpreter as I
    it = I.Interpreter()
    assert "Window" in it.native_funcs
    for fn in ("new", "label", "button", "entry", "run"):
        assert fn in it.native_funcs["Window"]


# ── Corrections remontées par le site (maps, conversions, print, Event.off) ───

def test_map_mutation_visible_everywhere(capsys):
    # Régression : une clé ajoutée après création doit être visible partout
    # (in / for / Map.has / Map.size), pas seulement en lecture indexée.
    code = (
        'inject Map\n'
        'var m = {"a": 1}\n'
        'm["b"] = 2\n'
        'print("b" in m)\n'
        'print(Map.has(m, "b"))\n'
        'print(Map.size(m))\n'
        'var ks = []\n'
        'for (k in m) { ks = ks + [k] }\n'
        'print(ks)\n'
    )
    assert out(code, capsys) == "true\ntrue\n2\n['a', 'b']"


def test_global_conversions(capsys):
    code = (
        'print(int("42"))\n'
        'print(int(3.9))\n'
        'print(float("2.5"))\n'
        'print(str(true))\n'
        'print(str(null))\n'
        'print(bool(0))\n'
        'print(bool("x"))\n'
    )
    assert out(code, capsys) == "42\n3\n2.5\ntrue\nnull\nfalse\ntrue"


def test_print_inside_lambda(capsys):
    code = (
        'var f = lambda(x) => print("valeur: " + x)\n'
        'f(42)\n'
    )
    assert out(code, capsys) == "valeur: 42"


def test_event_off_single_handler(capsys):
    code = (
        'inject Event\n'
        'var c = [0]\n'
        'fun ha(v: any): any { c = [c[0] + 1] return null }\n'
        'fun hb(v: any): any { c = [c[0] + 100] return null }\n'
        'var bus = Event.create()\n'
        'Event.on(bus, "e", ha)\n'
        'Event.on(bus, "e", hb)\n'
        'Event.off(bus, "e", ha)\n'      # retire seulement ha
        'Event.emit(bus, "e", 1)\n'
        'print(c[0])\n'                  # seul hb : 100
        'print(Event.listenerCount(bus, "e"))\n'
    )
    assert out(code, capsys) == "100\n1"


def test_sync_handle_repr(capsys):
    code = (
        'inject Sync\n'
        'print(Sync.mutex())\n'
        'print(Sync.semaphore(2))\n'
    )
    assert out(code, capsys) == "<Sync.mutex>\n<Sync.semaphore>"


def test_net_basics(capsys):
    code = (
        'inject Net\n'
        'print(Net.resolveDns("localhost"))\n'   # 127.0.0.1
        'print(Net.serviceName(80))\n'           # http
        'print(Net.tcpConnect("127.0.0.1", 1, 0.3))\n'  # false (port 1 fermé)
    )
    assert out(code, capsys) == "127.0.0.1\nhttp\nfalse"


def test_hash_hex(capsys):
    code = (
        'inject Hash\n'
        'print(Hash.hexEncode("AB"))\n'   # 4142
        'print(Hash.hexDecode("4142"))\n' # AB
    )
    assert out(code, capsys) == "4142\nAB"


def test_otp_totp_hotp(capsys):
    # Vecteurs de test officiels RFC 4226 / RFC 6238 (secret ASCII
    # "12345678901234567890" -> Base32 "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ").
    code = (
        'inject Otp\n'
        'val s = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"\n'
        'print(Otp.hotp(s, 0))\n'             # 755224  (RFC 4226)
        'print(Otp.hotp(s, 1))\n'             # 287082
        'print(Otp.totp(s, 8, 30, 59))\n'     # 94287082 (RFC 6238 SHA-1)
        'print(Otp.verify(s, Otp.totp(s, 8, 30, 59), 1, 8, 30, 59))\n'  # true
        'print(Otp.verify(s, "000000", 1, 8, 30, 59))\n'                # false
    )
    assert out(code, capsys) == "755224\n287082\n94287082\ntrue\nfalse"


def test_otp_uri_espace_encode(capsys):
    # L'émetteur avec espace doit s'encoder en %20 (et non « + », que Google
    # Authenticator afficherait littéralement).
    code = (
        'inject Otp\n'
        'inject String\n'
        'val u = Otp.uri("JBSWY3DPEHPK3PXP", "alice", "Ma Boutique")\n'
        'print(String.contains(u, "issuer=Ma%20Boutique"))\n'  # true
        'print(String.contains(u, "+"))\n'                     # false
    )
    assert out(code, capsys) == "true\nfalse"


def test_file_delete_alias(capsys, tmp_path):
    p = (tmp_path / "x.txt").as_posix()
    code = (
        'inject File\n'
        f'File.write("{p}", "x")\n'
        f'File.delete("{p}")\n'          # alias de remove
        f'print(File.exists("{p}"))\n'
    )
    assert out(code, capsys) == "false"


def test_method_calls_global_function(capsys):
    # Une méthode de classe peut appeler une fonction libre de premier niveau.
    code = (
        'fun helper(x: any): any { return x + 1 }\n'
        'class C {\n'
        '    fun m(y: any): any { return helper(y) * 10 }\n'
        '}\n'
        'print(new C().m(5))\n'
    )
    assert out(code, capsys) == "60"


def test_print_collection_bool_null(capsys):
    # Les maps/listes affichent true/false/null (pas True/False/None).
    assert out('print([true, false, null, 1])', capsys) == "[true, false, null, 1]"
    assert out('print({ "ok": true, "x": null })', capsys) == "{'ok': true, 'x': null}"


def test_template_autoescape(capsys):
    # {{var}} échappe le HTML (anti-XSS) ; {{{var}}} et Template.raw insèrent brut.
    code = (
        'inject Template\n'
        'var t = "a={{x}} b={{{y}}} c={{z}} d={{flag}}"\n'
        'var v = { "x": "<b>&", "y": "<i>", "z": Template.raw("<u>"), "flag": true }\n'
        'print(Template.render(t, v))\n'
    )
    assert out(code, capsys) == "a=&lt;b&gt;&amp; b=<i> c=<u> d=true"


def test_concat_bool_null_rendering(capsys):
    # Régression : "x " + true doit donner "x true" (pas "x True"), idem false/null.
    code = (
        'print("a " + true)\n'
        'print("b " + false)\n'
        'print("c " + null)\n'
        'print(true + " d")\n'
    )
    assert out(code, capsys) == "a true\nb false\nc null\ntrue d"


def test_dataimport_mysql_descriptor(capsys):
    # DataImport.mysql renvoie un descripteur de connexion (map).
    code = (
        'inject DataImport\n'
        'var d = DataImport.mysql("h", "u", "p", "base", 3307)\n'
        'print(d["driver"])\n'
        'print(d["host"])\n'
        'print(d["port"])\n'
    )
    assert out(code, capsys) == "mysql\nh\n3307"


def test_execsql_mysql_live():
    # Test réel contre un MySQL/MariaDB local (XAMPP). Ignoré si indisponible.
    import pytest
    try:
        import pymysql
    except ImportError:
        pytest.skip("pymysql non installé")
    try:
        c = pymysql.connect(host="127.0.0.1", user="root", password="",
                            port=3306, connect_timeout=2, autocommit=True)
    except Exception:
        pytest.skip("aucun serveur MySQL local joignable")
    c.cursor().execute("CREATE DATABASE IF NOT EXISTS oktopios_ci_test")
    c.close()
    from vm.native_funcs import _exec_sql
    dsn = {"driver": "mysql", "host": "127.0.0.1", "user": "root",
           "password": "", "database": "oktopios_ci_test", "port": 3306}
    _exec_sql(dsn, "DROP TABLE IF EXISTS t_ci", [])
    _exec_sql(dsn, "CREATE TABLE t_ci (id INTEGER PRIMARY KEY AUTO_INCREMENT, n TEXT)", [])
    rid = _exec_sql(dsn, "INSERT INTO t_ci (n) VALUES (?)", ["x"])
    assert rid == 1
    rows = list(_exec_sql(dsn, "SELECT n FROM t_ci WHERE id = ?", [1]))
    assert rows[0]["n"] == "x"
    _exec_sql(dsn, "DROP TABLE IF EXISTS t_ci", [])
