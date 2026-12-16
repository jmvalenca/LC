"""Backend de `cap3_centroide`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap3_centroide_frontend.py`.
"""

import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")

with app.setup:
    import pytest
    import random as rn
    import z3
    from pysmt.shortcuts import (
        And, BV, BVAdd, BVExtract, BVULE, BVXor, BVZExt, Equals, Solver, Symbol, get_env,
    )
    import pysmt.typing as types


@app.function
def gera_amostras(m, n, semente):
    """Data set: m palavras aleatórias de n bits (listas de 0/1)."""
    gerador = rn.Random(semente)
    return [gerador.choices([0, 1], k=n) for _ in range(m)]


@app.function
def hamm(x, y):
    return z3.Sum([(x[i] + y[i]) % 2 for i in range(len(x))])


@app.function
def centroide_int(W):
    """Centróide com Z3 `IntVector` e pseudo-otimização: devolve (excentricidade, centróide, registo)."""
    m, n = len(W), len(W[0])
    x = z3.IntVector('x', n)
    e = z3.Int('e')
    s = z3.Solver()
    for i in range(n):
        s.add(x[i] >= 0, x[i] <= 1)
    for j in range(m):
        s.add(hamm(x, W[j]) <= e)
    # pseudo-otimização
    registo = []
    for t in range(0, n + 1):
        s.push()
        s.add(e == t)
        r = s.check()
        registo.append((t, str(r)))
        if r == z3.sat:
            mod = s.model()
            sol = [mod.eval(x[i]).as_long() for i in range(n)]
            s.pop()
            return t, sol, registo
        s.pop()
    return None, None, registo


@app.function
def centroide_opt(W):
    """Centróide com `z3.Optimize`: devolve (excentricidade, centróide)."""
    m, n = len(W), len(W[0])
    x = z3.IntVector('x', n)
    e = z3.Int('e')
    o = z3.Optimize()
    for i in range(n):
        o.add(x[i] >= 0, x[i] <= 1)
    for j in range(m):
        o.add(hamm(x, W[j]) <= e)
    o.minimize(e)
    o.check()
    mod = o.model()
    return mod.eval(e).as_long(), [mod.eval(x[i]).as_long() for i in range(n)]


@app.function
def solvers_pysmt():
    """Nomes dos solvers que o PySMT encontra instalados."""
    return sorted(get_env().factory.all_solvers().keys())


@app.function
def bv_de_lista(w):
    return BV(int("".join(map(str, reversed(w))), 2), len(w))   # bit i = w[i]


@app.function
def bv_sel(z, i, n):                  # i-ésimo bit de z, estendido para n bits
    return BVZExt(BVExtract(z, start=i, end=i), n - 1)


@app.function
def bv_hamm(z, n, y=None):            # distância / peso de Hamming (palavras de n bits)
    if y is not None:
        return bv_hamm(BVXor(z, y), n)
    return BVAdd(*[bv_sel(z, i, n) for i in range(n)])


@app.function
def centroide_bv(W, name):
    """Centróide com PySMT `BitVec` e o solver `name`: devolve (excentricidade, centróide)."""
    n = len(W[0])
    Wbv = [bv_de_lista(w) for w in W]
    x = Symbol('x', types.BVType(n))
    e = Symbol('e', types.BVType(n))
    problem = And([BVULE(bv_hamm(w, n, x), e) for w in Wbv])
    with Solver(name=name) as solver:
        solver.add_assertion(problem)
        for t in range(0, n + 1):
            solver.push()
            solver.add_assertion(Equals(e, BV(t, n)))
            if solver.solve():
                v = solver.get_value(x).bv_unsigned_value()
                return t, [(v >> i) & 1 for i in range(n)]
            solver.pop()
    return None, None


@app.function
def excentricidade(x, W):
    """ex(x, W): a maior distância de Hamming de x às amostras."""
    return max(sum(a != b for a, b in zip(x, w)) for w in W)


@app.class_definition
class TestCentroide:
    """Testes pytest: `pytest cap3_centroide_backend.py`."""

    @staticmethod
    def amostras():
        return [[0, 0, 0, 0], [1, 1, 1, 1]]            # qualquer centróide fica a distância 2 de ambas

    def test_gera_amostras(self):
        W = gera_amostras(8, 6, 2026)
        assert len(W) == 8 and all(len(w) == 6 and set(w) <= {0, 1} for w in W)
        assert W == gera_amostras(8, 6, 2026)          # a semente fixa o data set

    def test_excentricidade(self):
        W = self.amostras()
        assert excentricidade([0, 0, 1, 1], W) == 2
        assert excentricidade([0, 0, 0, 0], W) == 4

    def test_hamm(self):
        x = z3.IntVector("x", 3)
        s = z3.Solver()
        s.add(x[0] == 1, x[1] == 0, x[2] == 1, hamm(x, [1, 1, 1]) != 1)
        assert s.check() == z3.unsat

    def test_centroide_int(self):
        W = self.amostras()
        e, x, registo = centroide_int(W)
        assert e == 2 and registo == [(0, "unsat"), (1, "unsat"), (2, "sat")]
        assert excentricidade(x, W) == 2

    def test_centroide_opt(self):
        W = self.amostras()
        e, x = centroide_opt(W)
        assert e == 2 and excentricidade(x, W) == 2

    def test_centroide_bv(self):
        if "z3" not in solvers_pysmt():
            pytest.skip("o PySMT não encontra o solver z3")
        W = self.amostras()
        e, x = centroide_bv(W, "z3")
        assert e == 2 and len(x) == 4 and excentricidade(x, W) == 2


if __name__ == "__main__":
    app.run()
