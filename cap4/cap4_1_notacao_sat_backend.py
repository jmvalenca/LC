"""Backend de `cap4_1_notacao_sat`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap4_1_notacao_sat_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import z3


@app.function
def SAT(*P):
    """m ← SAT(P): devolve um modelo (dicionário) ou None (o caso m = ∅)."""
    s = z3.Solver()
    s.add(*P)
    r = s.check()
    if r == z3.unknown:
        raise RuntimeError("o solver respondeu 'unknown'")
    if r == z3.unsat:
        return None
    m = s.model()
    return {str(d): m[d] for d in sorted(m.decls(), key=str)}


@app.function
def SAT_mais(P, vs, limite=64):
    """SAT⁺(P): enumera os modelos de P restritos às variáveis vs (bloqueando cada um)."""
    s = z3.Solver()
    s.add(P)
    modelos = []
    while len(modelos) < limite and s.check() == z3.sat:
        m = s.model()
        vals = [m.eval(v, model_completion=True) for v in vs]
        modelos.append(dict(zip(map(str, vs), vals)))
        s.add(z3.Or([v != a for v, a in zip(vs, vals)]))
    return modelos


@app.function
def tautologia(P):
    """(True, None) se ⊨ ∀x·P; senão (False, contra-exemplo)."""
    m = SAT(z3.Not(P))
    return m is None, m


@app.function
def implica(P, Q):
    """⊨ ∀x·P → Q  sse  SAT(P ∧ ¬Q) = ∅."""
    m = SAT(P, z3.Not(Q))
    return m is None, m


@app.class_definition
class Clones:
    """Variáveis base X = {nome: sort} e os seus clones X_i, criados uma única vez (next determinístico)."""

    def __init__(self, X, prefixo=""):
        self.X, self.prefixo, self._cache = dict(X), prefixo, {}

    def __getitem__(self, i):
        if i not in self._cache:
            self._cache[i] = {v: z3.Const(f"{self.prefixo}{v}_{i}", s) for v, s in self.X.items()}
        return self._cache[i]

    def lista(self, i):
        return list(self[i].values())


@app.class_definition
class Pred:
    """Predicado n-ário sobre os clones X_0 … X_{n-1} de uma família `Clones`."""

    def __init__(self, cl, fml, n):
        self.cl, self.fml, self.n = cl, fml, n

    @staticmethod
    def unario(cl, f):
        """f: dicionário de variáveis -> fórmula; devolve o predicado unário f(X_0)."""
        return Pred(cl, f(cl[0]), 1)

    @staticmethod
    def binario(cl, f):
        """f: (s, t) -> fórmula; devolve o predicado binário f(X_0, X_1)."""
        return Pred(cl, f(cl[0], cl[1]), 2)

    def linha(self):
        """P' ≡ P{X_i / X_{i+1}, i < n}: as variáveis passam a ser X_1 … X_n (top = X_n)."""
        if self.n == 0:
            return self
        pares = [(a, b) for i in range(self.n) for a, b in zip(self.cl.lista(i), self.cl.lista(i + 1))]
        return Pred(self.cl, z3.substitute(self.fml, *pares), self.n + 1)

    def top(self):
        return self.cl[max(self.n - 1, 0)]

    def __and__(self, outro):
        return Pred(self.cl, z3.And(self.fml, outro.fml), max(self.n, outro.n))

    def __invert__(self):
        return Pred(self.cl, z3.Not(self.fml), self.n)


@app.function
def verdade(cl):
    """True: um predicado sem variáveis (aridade 0)."""
    return Pred(cl, z3.BoolVal(True), 0)


@app.function
def potencia(P, n):
    """P^0 ≡ True ;  P^{n+1} ≡ P ∧ (P^n)'   (vale para unários e binários)."""
    R = verdade(P.cl)
    for _ in range(n):
        R = P & R.linha()
    return R


@app.class_definition
class TestNotacaoSAT:
    """Testes pytest: `pytest cap4_1_notacao_sat_backend.py`."""

    @staticmethod
    def clones():
        return Clones({"x": z3.IntSort()})

    def test_SAT(self):
        x = z3.Int("x")
        assert SAT(x > 0, x < 0) is None
        m = SAT(x == 3)
        assert list(m) == ["x"] and m["x"].as_long() == 3

    def test_SAT_mais(self):
        x = z3.Int("x")
        modelos = SAT_mais(z3.And(x >= 0, x < 3), [x])
        assert sorted(m["x"].as_long() for m in modelos) == [0, 1, 2]
        assert len(SAT_mais(x >= 0, [x], limite=4)) == 4

    def test_tautologia_e_implica(self):
        x = z3.Int("x")
        assert tautologia(z3.Or(x > 0, x <= 0)) == (True, None)
        ok, cex = tautologia(x > 0)
        assert not ok and cex["x"].as_long() <= 0
        assert implica(x > 1, x > 0)[0] and not implica(x > 0, x > 1)[0]

    def test_clones(self):
        cl = self.clones()
        assert cl[0] is cl[0] and str(cl[1]["x"]) == "x_1"
        assert [str(v) for v in cl.lista(2)] == ["x_2"]

    def test_predicados(self):
        cl = self.clones()
        P = Pred.unario(cl, lambda s: s["x"] > 0)
        assert P.n == 1 and P.top() is cl[0]
        P1 = P.linha()
        assert P1.n == 2 and P1.top() is cl[1]
        assert tautologia(P1.fml == (cl[1]["x"] > 0))[0]
        assert tautologia((~P).fml == (cl[0]["x"] <= 0))[0]
        assert (P & P1).n == 2
        V = verdade(cl)
        assert V.n == 0 and V.linha() is V

    def test_potencia(self):
        cl = self.clones()
        T = Pred.binario(cl, lambda s, t: t["x"] == s["x"] + 1)
        assert potencia(T, 0).n == 0
        T2 = potencia(T, 2)
        assert T2.n == 3 and T2.top() is cl[2]
        assert implica(T2.fml, cl[2]["x"] == cl[0]["x"] + 2)[0]
        # (P ∧ T)^n ≡ P^n ∧ T^n, porque next é determinístico
        P = Pred.unario(cl, lambda s: s["x"] > 0)
        assert tautologia(potencia(P & T, 2).fml == z3.And(potencia(P, 2).fml, T2.fml))[0]


if __name__ == "__main__":
    app.run()
