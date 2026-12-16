"""Backend de `cap3_inducao`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap3_inducao_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import z3


@app.class_definition
class FOTS:
    def __init__(self, X, init, trans):
        self.X, self.init, self.trans = X, init, trans

    def estado(self, tag):
        return {v: z3.Const(f"{v}_{tag}", s) for v, s in self.X.items()}


@app.function
def verifica(*fs):
    """Devolve (True, None) se a conjunção é unsat; (False, modelo) caso contrário."""
    s = z3.Solver()
    s.add(*fs)
    r = s.check()
    if r == z3.unsat:
        return True, None
    if r == z3.sat:
        return False, s.model()
    return None, None


@app.function
def val(m, S):
    return [{v: m.eval(x, model_completion=True) for v, x in s.items()} for s in S]


@app.function
def inducao_0(fots, P):
    x = fots.estado(0)
    ok, m = verifica(z3.Not(P(x)))
    return [("¬P(x) unsat", ok, val(m, [x]) if m else None)]


@app.function
def k_inducao(fots, P, k):
    """Condições da k-indução (k ≥ 1). Devolve lista (nome, ok, contra-exemplo)."""
    X = [fots.estado(i) for i in range(k + 1)]
    res = []
    # (a) para j = 0..k-1:  init(X0) ∧ trans(X0,X1) ∧ … ∧ trans(X_{j-1},X_j) ∧ ¬P(X_j)
    for j in range(k):
        f = [fots.init(X[0])] + [fots.trans(X[i], X[i + 1]) for i in range(j)] + [z3.Not(P(X[j]))]
        ok, m = verifica(*f)
        res.append((f"(a) j={j}", ok, val(m, X[:j + 1]) if m else None))
    # (b)  ⋀_{i<k} P(X_i) ∧ trans(X_i,X_{i+1})  ∧ ¬P(X_k)
    f = [z3.And(P(X[i]), fots.trans(X[i], X[i + 1])) for i in range(k)] + [z3.Not(P(X[k]))]
    ok, m = verifica(*f)
    res.append(("(b) passo", ok, val(m, X) if m else None))
    return res


@app.function
def inducao_1(fots, P):
    return k_inducao(fots, P, 1)


@app.function
def menor_k(fots, P, K):
    """Procura o menor k ≤ K para o qual a k-indução prova G P.
    Pára se alguma condição (a) falhar: então há um contra-exemplo real."""
    for k in range(1, K + 1):
        r = k_inducao(fots, P, k)
        if any(ok is False for (n, ok, _) in r if n.startswith("(a)")):
            return k, "contra-exemplo", r
        if all(ok for (_, ok, _) in r):
            return k, "provado", r
    return K, "inconclusivo", r


@app.function
def mostra(res):
    linhas = ["| condição | unsat? | modelo (contra-exemplo à prova) |", "|---|---|---|"]
    for nome, ok, cex in res:
        c = "" if cex is None else " → ".join(
            "(" + ", ".join(f"{v}={x}" for v, x in s.items()) + ")" for s in cex)
        linhas.append(f"| {nome} | {'✅' if ok else '❌'} | {c} |")
    return "\n".join(linhas)


@app.function
def initE(s):
    return z3.And(s["a"] > 0, s["b"] > 0, s["c"] == 0)


@app.function
def transE(s, t):
    a, b, c, a_, b_, c_ = s["a"], s["b"], s["c"], t["a"], t["b"], t["c"]
    return z3.Or(
        z3.And(a == b, c == 0, a_ == a, b_ == b, c_ == 1),
        z3.And(a > b, c == 0, a_ + b == a, b_ == b, c_ == 0),
        z3.And(a < b, c == 0, b_ + a == b, a_ == a, c_ == 0),
        z3.And(c == 1, c_ == 1, a_ == a, b_ == b),
    )


@app.function
def tau(s):
    return z3.And(s["a"] > 0, s["b"] > 0)


@app.class_definition
class TestInducao:
    """Testes pytest: `pytest cap3_inducao_backend.py`."""

    @staticmethod
    def fotsE():
        return FOTS({"a": z3.IntSort(), "b": z3.IntSort(), "c": z3.IntSort()}, initE, transE)

    @staticmethod
    def troca():
        return FOTS({"x": z3.IntSort(), "y": z3.IntSort()},
                    lambda s: z3.And(s["x"] == 0, s["y"] == 1),
                    lambda s, t: z3.And(t["x"] == s["y"], t["y"] == s["x"]))

    @staticmethod
    def contador():
        return FOTS({"x": z3.IntSort()}, lambda s: s["x"] == 0, lambda s, t: t["x"] == s["x"] + 1)

    def test_verifica(self):
        assert verifica(z3.BoolVal(False)) == (True, None)
        x = z3.Int("x")
        ok, m = verifica(x > 3)
        assert ok is False and m.eval(x).as_long() > 3

    def test_exemplo_E(self):
        f = self.fotsE()
        assert [ok for _, ok, _ in inducao_0(f, tau)] == [False]     # a 0-indução é demasiado forte
        assert all(ok for _, ok, _ in inducao_1(f, tau))             # a 1-indução prova G τ

    def test_k_inducao_no_exemplo_E(self):
        f = self.fotsE()
        P = lambda s: z3.Implies(s["c"] == 1, s["a"] > 0)
        r1 = k_inducao(f, P, 1)
        assert [n for n, _, _ in r1] == ["(a) j=0", "(b) passo"]
        assert r1[0][1] is True and r1[1][1] is False and r1[1][2] is not None
        assert menor_k(f, P, 6)[:2] == (2, "provado")

    def test_menor_k(self):
        assert menor_k(self.troca(), lambda s: s["x"] >= 0, 6)[:2] == (2, "provado")
        assert menor_k(self.troca(), lambda s: s["x"] == 0, 6)[:2] == (2, "contra-exemplo")
        # verdadeira, mas nenhuma k-indução a prova; reforçada, basta k = 1
        assert menor_k(self.contador(), lambda s: s["x"] != -1, 4)[:2] == (4, "inconclusivo")
        assert menor_k(self.contador(), lambda s: s["x"] >= 0, 4)[:2] == (1, "provado")

    def test_mostra(self):
        txt = mostra(inducao_0(self.fotsE(), tau))
        assert txt.startswith("| condição | unsat? |") and "❌" in txt


if __name__ == "__main__":
    app.run()
