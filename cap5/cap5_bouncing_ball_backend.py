"""Backend de `cap5_bouncing_ball`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap5_bouncing_ball_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import pytest
    import time
    from fractions import Fraction
    from z3 import And, Const, EnumSort, Int, Or, Q, Real, Solver, is_true, sat
    import math
    M, G = Fraction(1), Fraction(10)
    ModoB, (INIT, B, F) = EnumSort("ModoB", ["INIT", "B", "F"])


@app.function
def t_inf(a, p0):
    """Limite dos tempos de impacto: lim tₙ = 2 p₀ / (m g (1 - a))."""
    return 2 * p0 / (M * G) / (1 - a)


@app.function
def impactos(n, a, p0):
    """Lista (n, t_n, p_n, x_n) para os n primeiros ressaltos."""
    res, t = [], Fraction(0)
    for k in range(n):
        p = a**k * p0
        d = 2 * p / (M * G)
        res.append((k, t, p, G / 8 * d * d))
        t += d
    return res


@app.function
def q(f):
    return Q(f.numerator, f.denominator)


@app.function
def estado(k):
    return {"m": Const(f"m_{k}", ModoB), "t": Real(f"t_{k}"), "x": Real(f"x_{k}"),
            "p": Real(f"p_{k}"), "n": Int(f"n_{k}")}


@app.function
def init(X, p0):
    return And(X["m"] == INIT, X["t"] == 0, X["x"] == 0, X["p"] == q(p0), X["n"] == 0)


@app.function
def transicoes(X, Y, a, variante="original", rho=None, lam=None):
    mm, gg, aa = q(M), q(G), q(a)
    d = Y["t"] - X["t"]
    igual = lambda *vs: And([Y[v] == X[v] for v in vs])
    ressalto = [X["m"] == F, Y["m"] == B, Y["p"] == -aa * X["p"], Y["x"] == X["x"], Y["n"] == X["n"] + 1]
    if variante == "rho":
        ressalto.append(Y["p"] >= rho)
    ressalto.append(Y["t"] == X["t"] + lam if variante == "lambda" else Y["t"] == X["t"])
    return {
        "init": And(X["m"] == INIT, Y["m"] == B, igual("t", "x", "p", "n")),
        "timed B": And(X["m"] == B, Y["m"] == B, d > 0,
                       Y["p"] == X["p"] - mm * gg * d,
                       mm * Y["x"] == mm * X["x"] + X["p"] * d - mm * gg * d * d / 2,
                       X["x"] >= 0, Y["x"] >= 0, Y["n"] == X["n"]),
        "impacto": And(X["m"] == B, Y["m"] == F, X["x"] == 0, X["p"] < 0, igual("t", "x", "p", "n")),
        "ressalto": And(ressalto),
    }


@app.function
def trans(X, Y, a, **kw):
    return Or(list(transicoes(X, Y, a, **kw).values()))


@app.function
def zeno(N, a, p0, variante="original", rho=None, lam=None):
    """Há um traço com N ressaltos antes de lim tₙ? Devolve (resultado, segundos, traço)."""
    lim = t_inf(a, p0)
    k = 3 * N + 1
    kw = {"variante": variante, "rho": rho, "lam": lam}
    S = [estado(j) for j in range(k + 1)]
    s = Solver()
    s.add(init(S[0], p0), *[trans(S[j], S[j + 1], a, **kw) for j in range(k)])
    s.add(S[k]["n"] == N, S[k]["t"] < Q(lim.numerator, lim.denominator))
    # sequência de modos forçada por k = 3N+1: INIT, B, (B, F, B)^N
    padrao = [INIT] + [B, B, F] * N + [B]
    s.add([X["m"] == md for X, md in zip(S, padrao)])
    t0 = time.time()
    r = s.check()
    dt = time.time() - t0
    traco = None
    if r == sat:
        m = s.model()
        traco = []
        for j, X in enumerate(S):
            usada = "" if j == 0 else next(
                nm for nm, f in transicoes(S[j - 1], X, a, **kw).items() if is_true(m.eval(f, model_completion=True)))
            val = lambda v: m.eval(X[v], model_completion=True)
            traco.append((j, usada, str(val("m")), *(float(val(v).as_fraction()) for v in ("t", "x", "p")),
                          val("n").as_long()))
    return r, dt, traco


@app.function
def max_N(a, p0, variante, **kw):
    """Maior N ≤ 12 para o qual `zeno` responde sat."""
    ultimo = 0
    for N in range(1, 13):
        r, _, _ = zeno(N, a, p0, variante, **kw)
        if r != sat:
            return ultimo
        ultimo = N
    return f"≥ {ultimo} (limite da pesquisa)"


@app.function
def teorico_rho(a, p0, rho):
    """Valor teórico com ρ: ressaltos n = 1..N com aⁿ p₀ ≥ ρ."""
    return max(0, math.floor(math.log(float(rho / p0)) / math.log(float(a)))) if rho <= p0 else 0


@app.function
def teorico_lambda(a, p0, lam):
    """Valor teórico com λ: maior N com t_N = Σ_{i<N} (2 p_i / mg) + N·λ < lim tₙ."""
    lim = t_inf(a, p0)
    N, t = 0, Fraction(0)
    while True:
        t2 = t + 2 * a**N * p0 / (M * G) + lam
        if t2 >= lim:
            return N
        N, t = N + 1, t2


@app.class_definition
class TestBouncingBall:
    """Testes pytest: `pytest cap5_bouncing_ball_backend.py`."""

    A, P0 = Fraction(1, 2), Fraction(10)

    def test_limite_dos_impactos(self):
        assert t_inf(self.A, self.P0) == 4

    def test_impactos(self):
        assert impactos(3, self.A, self.P0) == [
            (0, 0, 10, 5), (1, 2, 5, Fraction(5, 4)), (2, 3, Fraction(5, 2), Fraction(5, 16))]
        tempos = [t for _, t, _, _ in impactos(40, self.A, self.P0)]
        assert all(a < b for a, b in zip(tempos, tempos[1:])) and tempos[-1] < 4
        assert 4 - tempos[-1] < Fraction(1, 10**9)

    def test_q(self):
        assert str(q(Fraction(1, 2))) == "1/2"

    def test_transicoes(self):
        X, Y = estado(0), estado(1)
        assert set(X) == {"m", "t", "x", "p", "n"}
        assert list(transicoes(X, Y, self.A)) == ["init", "timed B", "impacto", "ressalto"]

    def test_um_ressalto(self):
        r, segundos, traco = zeno(1, self.A, self.P0)
        assert r == sat and segundos >= 0 and len(traco) == 5
        assert [linha[2] for linha in traco] == ["INIT", "B", "B", "F", "B"]
        assert [linha[1] for linha in traco] == ["", "init", "timed B", "impacto", "ressalto"]
        assert traco[3][3] == pytest.approx(2) and traco[3][4] == pytest.approx(0)   # 1.º impacto em t = 2
        assert traco[4][5] == pytest.approx(5) and traco[4][6] == 1                  # p' = -a·p

    def test_valores_teoricos(self):
        assert teorico_rho(self.A, self.P0, Fraction(1, 2)) == 4
        assert teorico_rho(self.A, self.P0, Fraction(20)) == 0
        assert teorico_lambda(self.A, self.P0, Fraction(1, 5)) == 2


if __name__ == "__main__":
    app.run()
