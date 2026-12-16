"""Backend de `cap3_fots_bmc`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap3_fots_bmc_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import pytest
    import z3


@app.class_definition
class FOTS:
    """FOTS ⟨T, X, init, trans⟩ com X dado como {nome: sort z3}."""

    def __init__(self, X, init, trans, nome="Σ"):
        self.X = X
        self.init = init
        self.trans = trans
        self.nome = nome

    def estado(self, tag):
        return {v: z3.Const(f"{v}_{tag}", s) for v, s in self.X.items()}

    def tracado(self, n):
        return [self.estado(i) for i in range(n)]


@app.function
def valor(m, s):
    return {v: m.eval(x, model_completion=True) for v, x in s.items()}


@app.function
def initC(s):
    return z3.And(s["c"] == 0, s["z"] >= 0)


@app.function
def transC(s, t):
    z, c, z_, c_ = s["z"], s["c"], t["z"], t["c"]
    return z3.Or(
        z3.And(c == 0, z == 0, c_ == 2, z_ == z),
        z3.And(c == 0, z > 0, c_ == 1, z_ == z),
        z3.And(c == 1, z > 0, c_ == 0, z_ == z - 1),
        z3.And(c == 2, c_ == 2, z_ == z),
    )


@app.function
def simula(fots, n, extra=None):
    S = fots.tracado(n)
    s = z3.Solver()
    s.add(fots.init(S[0]))
    s.add([fots.trans(S[i], S[i + 1]) for i in range(n - 1)])
    if extra is not None:
        s.add(extra(S))
    if s.check() == z3.sat:
        m = s.model()
        return [valor(m, x) for x in S]
    return None


@app.function
def posicoes(i, n, k):
    """Posições visitadas a partir de i num traço (n,k), sem repetições."""
    ps = list(range(i, n))
    if i > k:
        ps += list(range(k, i))
    return ps


@app.function
def codifica(phi, S, k, i=0):
    """[[phi]]_i  num traço S=(α_0..α_{n-1}) com loop para k."""
    n = len(S)
    nxt = i + 1 if i < n - 1 else k
    op = phi[0]
    if op == "p":
        return phi[1](S[i])
    if op == "true":
        return z3.BoolVal(True)
    if op == "not":
        return z3.Not(codifica(phi[1], S, k, i))
    if op == "imp":
        return z3.Implies(codifica(phi[1], S, k, i), codifica(phi[2], S, k, i))
    if op == "and":
        return z3.And(codifica(phi[1], S, k, i), codifica(phi[2], S, k, i))
    if op == "or":
        return z3.Or(codifica(phi[1], S, k, i), codifica(phi[2], S, k, i))
    if op == "X":
        return codifica(phi[1], S, k, nxt)
    ps = posicoes(i, n, k)
    if op == "F":
        return z3.Or([codifica(phi[1], S, k, j) for j in ps])
    if op == "G":
        return z3.And([codifica(phi[1], S, k, j) for j in ps])
    if op == "U":
        return z3.Or([z3.And([codifica(phi[2], S, k, ps[j])]
                             + [codifica(phi[1], S, k, ps[l]) for l in range(j)])
                      for j in range(len(ps))])
    raise ValueError(op)


@app.function
def bmc_nk(fots, phi, n, k):
    S = fots.tracado(n)
    s = z3.Solver()
    s.add(fots.init(S[0]))
    s.add([fots.trans(S[i - 1], S[i]) for i in range(1, n)])
    s.add(fots.trans(S[n - 1], S[k]))
    s.add(z3.Not(codifica(phi, S, k)))
    r = s.check()
    cex = [valor(s.model(), x) for x in S] if r == z3.sat else None
    return r, cex


@app.function
def bmc(fots, phi, N):
    """Para n = 1..N e k = 0..n-1. Pára no primeiro contra-exemplo."""
    registo = []
    for n in range(1, N + 1):
        for k in range(n):
            r, cex = bmc_nk(fots, phi, n, k)
            registo.append((n, k, str(r)))
            if r == z3.sat:
                return (n, k, cex), registo
    return None, registo


@app.function
def Phi(fots, n, com_laco=True):
    """Φ(n) do Exemplo (C): traço de n+1 transições só com c ∈ {0, 1}; `com_laco` fecha o laço no fim."""
    S = fots.tracado(n + 2)
    s = z3.Solver()
    s.add(fots.init(S[0]))
    s.add([fots.trans(S[i], S[i + 1]) for i in range(n + 1)])
    if com_laco:
        s.add(S[n + 1]["z"] == S[n]["z"], S[n + 1]["c"] == S[n]["c"])
    s.add([z3.Or(S[i]["c"] == 0, S[i]["c"] == 1) for i in range(n + 1)])
    r = s.check()
    return r, ([valor(s.model(), x)["z"] for x in S[:1]] if r == z3.sat else None)


@app.class_definition
class TestFotsBmc:
    """Testes pytest: `pytest cap3_fots_bmc_backend.py`."""

    @staticmethod
    def fotsC():
        return FOTS({"z": z3.IntSort(), "c": z3.IntSort()}, initC, transC, "Exemplo (C)")

    def test_fots(self):
        f = self.fotsC()
        S = f.tracado(3)
        assert len(S) == 3 and str(S[2]["z"]) == "z_2" and set(S[0]) == {"z", "c"}

    def test_simula(self):
        tr = simula(self.fotsC(), 4, lambda S: S[0]["z"] == 1)
        assert [(x["z"].as_long(), x["c"].as_long()) for x in tr] == [(1, 0), (1, 1), (0, 0), (0, 2)]
        assert simula(self.fotsC(), 2, lambda S: S[0]["z"] == -1) is None

    def test_posicoes(self):
        assert posicoes(0, 3, 1) == [0, 1, 2]
        assert posicoes(2, 3, 1) == [2, 1]
        assert posicoes(1, 3, 1) == [1, 2]

    def test_codifica(self):
        S = self.fotsC().tracado(2)
        c_e_2 = ("p", lambda s: s["c"] == 2)
        s = z3.Solver()
        # no traço (2, 1), X φ na posição 1 é φ na posição 1 (o laço)
        s.add(codifica(("X", c_e_2), S, 1, 1) != (S[1]["c"] == 2))
        assert s.check() == z3.unsat
        with pytest.raises(ValueError):
            codifica(("Z",), S, 0)

    def test_bmc_sem_contra_exemplo(self):
        termina = ("F", ("p", lambda s: s["c"] == 2))
        cex, registo = bmc(self.fotsC(), termina, 3)
        assert cex is None
        assert [(n, k) for n, k, _ in registo] == [(1, 0), (2, 0), (2, 1), (3, 0), (3, 1), (3, 2)]
        assert {r for _, _, r in registo} == {"unsat"}

    def test_bmc_com_contra_exemplo(self):
        nunca_pára = ("G", ("p", lambda s: s["c"] != 2))
        cex, registo = bmc(self.fotsC(), nunca_pára, 4)
        n, k, traco = cex
        assert (n, k) == (2, 1) and registo[-1] == (2, 1, "sat") and len(registo) == 3
        assert [(x["z"].as_long(), x["c"].as_long()) for x in traco] == [(0, 0), (0, 2)]

    def test_Phi(self):
        f = self.fotsC()
        for n in (1, 2, 3):
            assert Phi(f, n, True)[0] == z3.unsat
            r, z0 = Phi(f, n, False)
            assert r == z3.sat and z0[0].as_long() >= 1


if __name__ == "__main__":
    app.run()
