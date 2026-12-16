"""Backend de `cap5_discretizacao`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap5_discretizacao_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import pytest
    import math
    from z3 import And, Goal, Optimize, Probe, Real, sat
    x, t, x_, t_ = Real("x"), Real("t"), Real("x'"), Real("t'")


@app.function
def dur(lam):
    return t_ - t >= lam if lam > 0 else t_ > t


@app.function
def forma1(c, lam=0):
    return And(x_ - x == c * (t_ - t), dur(lam))


@app.function
def forma2(c, b, lam=0):
    return And(forma1(c, lam), x <= b, x_ <= b)


@app.function
def forma3(c, a, b, lam=0):
    return And(forma1(c, lam), a <= x, x <= b, a <= x_, x_ <= b)


@app.function
def forma4(c, a, b, lam=0):
    return And((c - b) * (t_ - t) <= x_ - x, x_ - x <= (c - a) * (t_ - t),
               a <= x, x <= b, a <= x_, x_ <= b, dur(lam))


@app.function
def euler(c, lam=0):
    """Pseudo-solução: derivada aproximada por (x'-x)/(t'-t). Não é linear."""
    return And((x_ - x) + x * (t_ - t) == c * (t_ - t), dur(lam))


@app.function
def logica(f):
    g = Goal()
    g.add(f)
    grau = int(Probe("arith-max-deg")(g))
    return f"{'LRA' if grau <= 1 else 'NRA'} (grau {grau})"


@app.function
def exata(c, x0, s):
    return c + (x0 - c) * math.exp(-s)


@app.function
def saida(a, b, c, x0, smax=10.0):
    """Primeiro instante em que a solução exata sai de [a,b] (ou smax)."""
    if x0 == c:
        return smax
    alvo = b if c > x0 else a
    if (c > x0 and c <= b) or (c < x0 and c >= a):
        return smax
    return min(smax, -math.log((alvo - c) / (x0 - c)))


@app.function
def tempo_min(f):
    o = Optimize()
    o.add(f, x == 19, x_ == 21, t == 0)
    h = o.minimize(t_)
    if o.check() != sat:
        return "—"
    v = h.value()
    try:
        return f"{float(v.as_fraction()):.4f}"
    except Exception:
        return f"`{v}` (ínfimo 0, não atingido)"


@app.class_definition
class TestDiscretizacao:
    """Testes pytest: `pytest cap5_discretizacao_backend.py`."""

    def test_solucao_exata(self):
        assert exata(25, 20, 0) == 20
        assert exata(25, 20, 50) == pytest.approx(25)
        assert exata(0, 20, 5) == pytest.approx(20 * math.exp(-5))

    def test_saida(self):
        assert saida(18, 22, 25, 20) == pytest.approx(-math.log(0.6))     # sobe até b = 22
        assert saida(18, 22, 0, 20) == pytest.approx(-math.log(0.9))      # desce até a = 18
        assert saida(18, 22, 20, 20) == 10.0                              # x0 = c: não sai
        assert saida(18, 22, 21, 20) == 10.0                              # c ∈ [a, b]: não sai

    def test_logica(self):
        assert logica(forma1(3)).startswith("LRA")
        assert logica(forma4(25, 18, 22, lam=0.5)).startswith("LRA")
        assert logica(euler(3)).startswith("NRA")                         # a pseudo-solução não é linear

    def test_tempo_minimo(self):
        # de x = 19 a x' = 21, a partir de t = 0
        assert tempo_min(forma1(2)) == "1.0000"
        assert tempo_min(forma1(-1)) == "—"
        assert tempo_min(forma2(2, 22)) == "1.0000" and tempo_min(forma2(2, 20)) == "—"
        assert tempo_min(forma3(2, 18, 22)) == "1.0000" and tempo_min(forma3(2, 20, 22)) == "—"
        assert tempo_min(forma4(25, 18, 22)) == "0.2857"                  # 2 ≤ (c - a)·d  ⇒  d ≥ 2/7

    def test_latencia(self):
        assert tempo_min(And(forma1(4), dur(0))) == "0.5000"
        assert tempo_min(forma1(4, lam=1)) == "—"                         # a duração 0.5 é menor do que λ = 1


if __name__ == "__main__":
    app.run()
