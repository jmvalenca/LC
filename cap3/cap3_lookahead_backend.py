"""Backend de `cap3_lookahead`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap3_lookahead_frontend.py`.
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
    s = z3.Solver()
    s.add(*fs)
    r = s.check()
    return (r == z3.unsat), (s.model() if r == z3.sat else None)


@app.function
def mostra_modelo(m, S):
    if m is None:
        return ""
    return " → ".join("(" + ", ".join(f"{v}={m.eval(x, model_completion=True)}" for v, x in s.items()) + ")"
                      for s in S)


@app.function
def paragem(fots, P):
    """P é indutivo: P(X) ∧ T(X,Y) ∧ ¬P(Y) unsat."""
    X, Y = fots.estado(0), fots.estado(1)
    ok, m = verifica(P(X), fots.trans(X, Y), z3.Not(P(Y)))
    return ok, mostra_modelo(m, [X, Y])


@app.function
def look_ahead(fots, Pstar, k):
    """Verifica G P* para um predicado P*(X_0..X_k) por indução. Devolve [(nome, ok, modelo)]."""
    X = [fots.estado(i) for i in range(k + 2)]
    base = [fots.init(X[0])] + [fots.trans(X[i], X[i + 1]) for i in range(k)] + [z3.Not(Pstar(*X[:k + 1]))]
    ok_b, m_b = verifica(*base)
    passo = ([Pstar(*X[:k + 1])] + [fots.trans(X[i], X[i + 1]) for i in range(k + 1)]
             + [z3.Not(Pstar(*X[1:k + 2]))])
    ok_p, m_p = verifica(*passo)
    return [("base  I ∧ Tᵏ ∧ ¬P∗", ok_b, mostra_modelo(m_b, X[:k + 1])),
            ("passo P∗ ∧ Tᵏ⁺¹ ∧ ¬P∗'", ok_p, mostra_modelo(m_p, X))]


@app.function
def tabela(linhas):
    return ("| condição | unsat? | modelo |\n|---|---|---|\n"
            + "\n".join(f"| {n} | {'✅' if ok else '❌'} | {m} |" for n, ok, m in linhas))


@app.function
def I(s):
    return z3.And(s["c"] == 0, s["z"] > 0)


@app.function
def T(s, t):
    c, z, c_, z_ = s["c"], s["z"], t["c"], t["z"]
    return z3.Or(
        z3.And(c == 0, z > 0, c_ == 0, z_ == z - 1),
        z3.And(c == 0, z == 0, c_ == 1, z_ == z),
        z3.And(c == 1, c_ == c, z_ == z),
    )


@app.function
def P(s):
    return z3.And(s["c"] == 1, s["z"] == 0)


@app.function
def Pstar(s, t):
    return z3.Or(z3.And(s["z"] > 0, t["z"] < s["z"]),
                 z3.And(s["z"] == 0, t["z"] == s["z"]))


@app.class_definition
class TestLookAhead:
    """Testes pytest: `pytest cap3_lookahead_backend.py`."""

    @staticmethod
    def fots():
        return FOTS({"c": z3.IntSort(), "z": z3.IntSort()}, I, T)

    def test_verifica(self):
        assert verifica(z3.BoolVal(False)) == (True, None)
        ok, m = verifica(z3.BoolVal(True))
        assert ok is False and m is not None

    def test_condicao_de_paragem_e_indutiva(self):
        ok, modelo = paragem(self.fots(), P)
        assert ok and modelo == ""

    def test_look_ahead_do_texto(self):
        linhas = look_ahead(self.fots(), Pstar, 1)
        assert len(linhas) == 2 and all(ok for _, ok, _ in linhas)
        assert all(m == "" for _, _, m in linhas)

    def test_look_ahead_errado(self):
        # "z decresce sempre" passa na base mas falha no passo, quando z chega a 0
        decresce = lambda s, t: t["z"] < s["z"]
        (_, ok_base, _), (_, ok_passo, modelo) = look_ahead(self.fots(), decresce, 1)
        assert ok_base and not ok_passo and "z=" in modelo

    def test_tabela(self):
        txt = tabela(look_ahead(self.fots(), Pstar, 1))
        assert txt.startswith("| condição | unsat? | modelo |") and txt.count("✅") == 2


if __name__ == "__main__":
    app.run()
