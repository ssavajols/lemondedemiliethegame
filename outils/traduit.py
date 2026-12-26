"""Traducteur : petit langage a syntaxe Python -> Graph DSL des Blueprints d'Unreal.

- au premier niveau : `X = 0` (entier), `X = 0.0` (reel), `X = False`, `X = [0.0] * 40` (tableau) declarent les variables du Blueprint ;
- `def nom(a: float, i: int):` devient un evenement ; un `def` dont le corps est un seul `return` est recopie sur place a chaque appel ;
- `return` et `continue` places a la fin d'un `if` sont admis (la suite passe dans le `else`) ;
- les noms locaux deviennent des variables L_<fonction>_<nom> : rien n'est recalcule deux fois.
"""
import ast
import copy

K = "KismetMathLibrary."
MATHS = {"sin": ("Sin", "f"), "cos": ("Cos", "f"), "atan2": ("Atan2", "f"), "sqrt": ("Sqrt", "f"), "clamp": ("FClamp", "f"), "alea": ("RandomFloatInRange", "f"), "puiss": ("MultiplyMultiply_FloatFloat", "f")}
OPS = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*"}
CMP = {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">="}
TYPES = {"i": "Integer", "f": "Float", "b": "Boolean"}


class Traduit:
    def __init__(self, source, constantes, natifs=None, externes=None):
        """constantes : nom -> nombre ; natifs : nom -> (gabarit DSL, types des arguments, type rendu ou None) ; externes : nom -> type ('af', 'ai'...)."""
        self.C = dict(constantes); self.N = natifs or {}; self.V = dict(externes or {}); self.init = {}; self.F = {}; self.R = {}; self.loc = {}
        for n in ast.parse(source).body:
            if isinstance(n, ast.Assign):
                self.globale(n)
            elif isinstance(n, ast.FunctionDef):
                (self.R if len(n.body) == 1 and isinstance(n.body[0], ast.Return) and n.body[0].value is not None else self.F)[n.name] = n
        self.sortie = {n: self.fonction(f) for n, f in self.F.items()}

    def globale(self, n):
        nom, v = n.targets[0].id, n.value
        if isinstance(v, ast.BinOp) and isinstance(v.left, ast.List):
            x = ast.literal_eval(v.left.elts[0]); t = "ai" if isinstance(x, int) else "af"; self.V[nom] = t; self.init[nom] = [x] * eval(compile(ast.Expression(v.right), "", "eval"), dict(self.C)); return
        x = ast.literal_eval(v); self.V[nom] = "b" if isinstance(x, bool) else "i" if isinstance(x, int) else "f"; self.init[nom] = x

    # -- expressions : renvoie (texte, type)
    def nombre(self, x, t):
        if t == "f":
            s = repr(float(x)); return s if "e" not in s else f"{float(x):.10f}"
        return str(int(x))

    def vers(self, e, t):
        s, k = e
        if k == t or t is None:
            return s
        if k == "ni":
            return self.nombre(s, t)
        if k == "nf":
            return self.nombre(s, "f") if t == "f" else self.nombre(s, "i")
        if t == "f" and k == "i":
            return f"(`{K}Conv_IntToDouble` {s})"
        if t == "b" and k == "i":
            return f"(!= {s} 0)"
        raise TypeError(f"{k} -> {t} : {s[:90]}")

    def lit(self, nom):
        if nom in self.par:
            return nom, self.par[nom]
        if nom in self.C:
            x = self.C[nom]; return x, "nf" if isinstance(x, float) else "ni"
        if nom in self.V:
            return f"(`self.{nom}`)", self.V[nom]
        c = f"L_{self.f}_{nom}"
        if c in self.loc:
            return f"(`self.{c}`)", self.loc[c]
        raise NameError(f"{self.f} : {nom}")

    def commun(self, *e):
        t = [k for _, k in e]
        if "b" in t:
            return "b"
        return "f" if "f" in t or "nf" in t else "i" if "i" in t else "ni"

    def x(self, n):
        if isinstance(n, ast.Constant):
            return ("true" if n.value else "false", "b") if isinstance(n.value, bool) else (n.value, "ni" if isinstance(n.value, int) else "nf")
        if isinstance(n, ast.Name):
            return self.lit(n.id)
        if isinstance(n, ast.Subscript):
            a, t = self.lit(n.value.id); return f"(`KismetArrayLibrary.Array_Get` {a} {self.vers(self.x(n.slice), 'i')})", t[1]
        if isinstance(n, ast.UnaryOp):
            e = self.x(n.operand)
            if isinstance(n.op, ast.Not):
                return f"(not {self.vers(e, 'b')})", "b"
            return (-e[0], e[1]) if e[1][0] == "n" else ((f"(* {e[0]} -1.0)", "f") if e[1] == "f" else (f"(* {e[0]} -1)", "i"))
        if isinstance(n, ast.BinOp):
            a, b = self.x(n.left), self.x(n.right)
            if a[1][0] == "n" and b[1][0] == "n":
                v = eval(compile(ast.Expression(ast.BinOp(ast.Constant(a[0]), n.op, ast.Constant(b[0])), lineno=1, col_offset=0), "", "eval")) if False else {ast.Add: lambda p, q: p + q, ast.Sub: lambda p, q: p - q, ast.Mult: lambda p, q: p * q, ast.Div: lambda p, q: p / q}[type(n.op)](a[0], b[0])
                return v, "ni" if isinstance(v, int) else "nf"
            if isinstance(n.op, ast.Div):
                return f"(/ {self.vers(a, 'f')} {self.vers(b, 'f')})", "f"
            t = self.commun(a, b)
            if isinstance(n.op, ast.Mod):
                return f"(mod {self.vers(a, t)} {self.vers(b, t)})", t
            if isinstance(n.op, ast.FloorDiv):
                return f"(`{K}Divide_IntInt` {self.vers(a, 'i')} {self.vers(b, 'i')})", "i"
            return f"({OPS[type(n.op)]} {self.vers(a, t)} {self.vers(b, t)})", t
        if isinstance(n, ast.Compare):
            r = []; g = self.x(n.left)
            for o, c in zip(n.ops, n.comparators):
                d = self.x(c); t = self.commun(g, d); t = "i" if t == "ni" else t; r.append(f"({CMP[type(o)]} {self.vers(g, t)} {self.vers(d, t)})"); g = d
            return (r[0] if len(r) == 1 else f"(and {' '.join(r)})"), "b"
        if isinstance(n, ast.BoolOp):
            return f"({'and' if isinstance(n.op, ast.And) else 'or'} {' '.join(self.vers(self.x(v), 'b') for v in n.values)})", "b"
        if isinstance(n, ast.IfExp):
            a, b = self.x(n.body), self.x(n.orelse); t = self.commun(a, b); t = "i" if t == "ni" else t
            return f"(select `bool` {self.vers(self.x(n.test), 'b')} :`true` {self.vers(a, t)} :`false` {self.vers(b, t)} :!type \"{TYPES[t]}\")", t
        if isinstance(n, ast.Call):
            return self.appel(n)
        raise SyntaxError(ast.dump(n)[:120])

    def appel(self, n):
        f = n.func.id; a = n.args
        if f in MATHS:
            return f"(`{K}{MATHS[f][0]}` {' '.join(self.vers(self.x(v), 'f') for v in a)})", "f"
        if f in ("min", "max"):
            e = [self.x(v) for v in a]; t = self.commun(*e); return f"(`{K}{('FMin' if f == 'min' else 'FMax') if t == 'f' else ('Min' if f == 'min' else 'Max')}` {self.vers(e[0], t)} {self.vers(e[1], t)})", t
        if f == "abs":
            e = self.x(a[0]); return (f"(`{K}Abs` {e[0]})", "f") if e[1] == "f" else (f"(`{K}Abs_Int` {self.vers(e, 'i')})", "i")
        if f == "ent":
            return f"(`{K}FFloor` {self.vers(self.x(a[0]), 'f')})", "i"
        if f == "rond":
            return f"(`{K}Round` {self.vers(self.x(a[0]), 'f')})", "i"
        if f == "reel":
            return self.vers(self.x(a[0]), "f"), "f"
        if f in self.R:  # recopie sur place
            d = self.R[f]; sub = {p.arg: v for p, v in zip(d.args.args, a)}

            class S(ast.NodeTransformer):
                def visit_Name(s, m):
                    return copy.deepcopy(sub[m.id]) if m.id in sub else m
            return self.x(S().visit(copy.deepcopy(d.body[0].value)))
        if f in self.N:
            g, ts, r = self.N[f]; return g.format(*(self.vers(self.x(v), t) if t != "s" else f'"{v.value}"' for v, t in zip(a, ts))), r
        d = self.F[f]; ts = [{"int": "i", "float": "f", "bool": "b"}[p.annotation.id] for p in d.args.args]
        assert len(ts) == len(a), f"{f} : {len(a)} arguments au lieu de {len(ts)}"
        return f"(`self.{f}`{''.join(' ' + self.vers(self.x(v), t) for v, t in zip(a, ts))})", None

    # -- instructions
    def bloc(self, corps, ind):
        r = []; I = "  " * ind
        for k, n in enumerate(corps):
            suite = corps[k + 1:]
            if isinstance(n, (ast.Return, ast.Continue)):
                assert not suite; break
            if isinstance(n, ast.If):
                fin = isinstance(n.body[-1], (ast.Return, ast.Continue)); sinon = list(n.orelse)
                if fin and suite:
                    sinon = sinon + suite
                r.append(f"{I}(if {self.vers(self.x(n.test), 'b')}"); r += self.bloc(n.body, ind + 1) or [f"{I}  _"]
                if sinon:
                    r.append(f"{I}  (else"); r += self.bloc(sinon, ind + 2) or [f"{I}    _"]; r[-1] += ")"
                r[-1] += ")"
                if fin and suite:
                    return r
                continue
            if isinstance(n, ast.For):
                v = n.target.id; a = [self.vers(self.x(q), "i") for q in n.iter.args]; self.par[v] = "i"; r.append(f"{I}(for {v} (range {' '.join(a)})"); r += self.bloc(n.body, ind + 1); r[-1] += ")"; continue
            if isinstance(n, ast.Expr):
                if isinstance(n.value, ast.Constant):
                    continue
                r.append(I + self.x(n.value)[0]); continue
            if isinstance(n, ast.AugAssign):
                n = ast.Assign([n.target], ast.BinOp(copy.deepcopy(n.target), n.op, n.value))
            if isinstance(n, ast.Assign):
                for c in n.targets:
                    e = self.x(n.value)
                    if isinstance(c, ast.Subscript):
                        a, t = self.lit(c.value.id); r.append(f"{I}(`KismetArrayLibrary.Array_Set` {a} {self.vers(self.x(c.slice), 'i')} {self.vers(e, t[1])})"); continue
                    if c.id in self.V:
                        r.append(f"{I}(set `self.{c.id}` {self.vers(e, self.V[c.id])})"); continue
                    q = f"L_{self.f}_{c.id}"
                    if q not in self.loc:
                        self.loc[q] = {"ni": "i", "nf": "f"}.get(e[1], e[1])
                    r.append(f"{I}(set `self.{q}` {self.vers(e, self.loc[q])})")
                continue
            if isinstance(n, ast.Pass):
                r.append(I + "_"); continue
            raise SyntaxError(f"{self.f} l.{n.lineno} : {type(n).__name__}")
        return r

    def fonction(self, d):
        self.f = d.name; self.par = {p.arg: {"int": "i", "float": "f", "bool": "b"}[p.annotation.id] for p in d.args.args}
        self.par.update({"tick": {"DeltaSeconds": "f"}, "dessin": {"SizeX": "i", "SizeY": "i"}}.get(d.name, {}))
        tete = {"debut": "(event `self.ReceiveBeginPlay`", "tick": "(event `self.ReceiveTick`\n  (params (DeltaSeconds))", "dessin": "(event `self.ReceiveDrawHUD`\n  (params (SizeX) (SizeY))"}.get(d.name)
        if tete is None:
            tete = f"(event `{d.name}`" + (("\n  (params " + " ".join(f"({p.arg} :type {TYPES[self.par[p.arg]]})" for p in d.args.args) + ")") if d.args.args else "")
        c = self.bloc(d.body, 1); c[-1] += ")"; return tete + "\n" + "\n".join(c) + "\n"

    def variables(self):
        r = {}; vus = {}
        for n in (*self.V, *self.loc, *self.F):  # Unreal ne distingue pas les majuscules
            assert n.lower() not in vus, f"noms confondus : {n} / {vus[n.lower()]}"; vus[n.lower()] = n
        for n, t in {**self.V, **self.loc}.items():
            r[n] = {"i": "Integer", "f": "Float", "b": "Boolean", "ai": "Array of Integer", "af": "Array of Float"}[t]
        return r
