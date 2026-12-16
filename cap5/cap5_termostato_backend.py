"""Backend de `cap5_termostato`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap5_termostato_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import pytest
    import math
    from z3 import And, Const, EnumSort, If, Not, Or, Real, Solver, Sum, is_true, sat
    Modo, (INIT, OFF, ON) = EnumSort("Modo", ["INIT", "OFF", "ON"])


@app.function
def simula(T, x0=20.0, liga=19.0, desliga=21.0):
    """Devolve a lista de segmentos (modo, t_ini, x_ini, t_fim, x_fim) até ao instante T."""
    segs, t, x, modo = [], 0.0, x0, "OFF"
    while t < T:
        if modo == "OFF":
            d = 5 * math.log(x / liga) if x > liga else 0.0
        else:
            d = 5 * math.log((25 - x) / (25 - desliga)) if x < desliga else 0.0
        d = min(d, T - t)
        x1 = x * math.exp(-d / 5) if modo == "OFF" else 25 - (25 - x) * math.exp(-d / 5)
        segs.append((modo, t, x, t + d, x1))
        t, x = t + d, x1
        modo = "ON" if modo == "OFF" else "OFF"
    return segs


@app.function
def curva(seg, n=50):
    modo, t0, x0, t1, _ = seg
    ts = [t0 + (t1 - t0) * i / n for i in range(n + 1)]
    if modo == "OFF":
        xs = [x0 * math.exp(-(s - t0) / 5) for s in ts]
    else:
        xs = [25 - (25 - x0) * math.exp(-(s - t0) / 5) for s in ts]
    return ts, xs


@app.function
def estado(k):
    return {"m": Const(f"m_{k}", Modo), "t": Real(f"t_{k}"), "x": Real(f"x_{k}")}


@app.function
def init(X):
    return And(X["m"] == INIT, X["t"] == 0, X["x"] == 20)


@app.function
def fixo(X, Y):
    return And(Y["t"] == X["t"], Y["x"] == X["x"])


@app.function
def untimed_init(X, Y):
    return And(X["m"] == INIT, Y["m"] == OFF, fixo(X, Y))


@app.function
def untimed_on(X, Y):
    return And(X["m"] == OFF, Y["m"] == ON, X["x"] < 19, fixo(X, Y))


@app.function
def untimed_off(X, Y):
    return And(X["m"] == ON, Y["m"] == OFF, X["x"] >= 21, fixo(X, Y))


@app.function
def dur(X, Y, lam):
    return Y["t"] - X["t"] >= lam if lam > 0 else Y["t"] > X["t"]


@app.function
def timed_OFF(X, Y, lam=0):
    x, x_, t, t_ = X["x"], Y["x"], X["t"], Y["t"]
    return And(X["m"] == OFF, Y["m"] == OFF,
               5 * (x_ - x) <= -18 * (t_ - t), x >= 18, x_ >= 18, dur(X, Y, lam))


@app.function
def timed_ON(X, Y, lam=0):
    x, x_, t, t_ = X["x"], Y["x"], X["t"], Y["t"]
    return And(X["m"] == ON, Y["m"] == ON,
               5 * (x_ - x) >= 3 * (t_ - t), x <= 22, x_ <= 22, dur(X, Y, lam))


@app.function
def transicoes(X, Y, lam=0):
    """Dicionário nome -> fórmula de cada transição específica."""
    return {
        "untimed init": untimed_init(X, Y),
        "untimed on": untimed_on(X, Y),
        "untimed off": untimed_off(X, Y),
        "timed OFF": timed_OFF(X, Y, lam),
        "timed ON": timed_ON(X, Y, lam),
    }


@app.function
def trans(X, Y, lam=0):
    return Or(list(transicoes(X, Y, lam).values()))


@app.function
def valor(m, v):
    r = m.eval(v, model_completion=True)
    try:
        return float(r.as_fraction())
    except Exception:
        return str(r)


@app.function
def bmc(alvo, K=12, lam=0, extra=None):
    """Menor k <= K com traço até um estado que satisfaz alvo(X_k, X)."""
    S = [estado(0)]
    s = Solver()
    s.add(init(S[0]))
    for k in range(K + 1):
        s.push()
        s.add(alvo(S[k], S))
        if extra is not None:
            s.add(extra(S))
        if s.check() == sat:
            m = s.model()
            traco = []
            for j, X in enumerate(S):
                usada = ""
                if j > 0:
                    tr = transicoes(S[j - 1], X, lam)
                    usada = next(n for n, f in tr.items() if is_true(m.eval(f, model_completion=True)))
                traco.append((j, valor(m, X["m"]), valor(m, X["t"]), valor(m, X["x"]), usada))
            return k, traco
        s.pop()
        S.append(estado(k + 1))
        s.add(trans(S[k], S[k + 1], lam))
    return None, None


@app.function
def tabela(traco):
    cab = "| k | transição | m | t | x |\n|---|---|---|---|---|\n"
    return cab + "\n".join(f"| {j} | {u} | {m} | {t:.4g} | {x:.4g} |" for j, m, t, x, u in traco)


@app.function
def P(X):
    return And(X["x"] >= 18, X["x"] <= 22)


@app.function
def inducao(P):
    X, Y = estado("X"), estado("Y")
    s0 = Solver()
    s0.add(init(X), Not(P(X)))
    s1 = Solver()
    s1.add(P(X), trans(X, Y), Not(P(Y)))
    return s0.check(), s1.check()


@app.function
def zeno(k, delta, lam):
    S = [estado(j) for j in range(k + 1)]
    s = Solver()
    s.add(init(S[0]))
    s.add([trans(S[j], S[j + 1], lam) for j in range(k)])
    s.add(S[k]["t"] < delta)
    # obriga a que pelo menos metade dos passos sejam timed
    s.add(Sum([If(timed_OFF(S[j], S[j + 1], lam), 1, 0)
               + If(timed_ON(S[j], S[j + 1], lam), 1, 0) for j in range(k)]) >= k // 2)
    r = s.check()
    ts = None
    if r == sat:
        ts = [float(s.model().eval(X["t"], model_completion=True).as_fraction()) for X in S]
    return r, ts


@app.class_definition
class TestTermostato:
    """Testes pytest: `pytest cap5_termostato_backend.py`."""

    def test_simulacao(self):
        segs = simula(10)
        assert segs[0][:3] == ("OFF", 0.0, 20.0)
        assert segs[0][3] == pytest.approx(5 * math.log(20 / 19)) and segs[0][4] == pytest.approx(19)
        assert segs[-1][3] == pytest.approx(10)
        assert [s[0] for s in segs[:4]] == ["OFF", "ON", "OFF", "ON"]
        assert all(a[3] == pytest.approx(b[1]) and a[4] == pytest.approx(b[2]) for a, b in zip(segs, segs[1:]))
        assert all(19 - 1e-9 <= s[4] <= 21 + 1e-9 for s in segs)

    def test_curva(self):
        seg = simula(10)[1]
        ts, xs = curva(seg, n=10)
        assert len(ts) == len(xs) == 11
        assert (ts[0], ts[-1]) == pytest.approx((seg[1], seg[3]))
        assert (xs[0], xs[-1]) == pytest.approx((seg[2], seg[4]))

    def test_bmc(self):
        k, traco = bmc(lambda Xk, S: Xk["m"] == ON, K=6)
        assert k == 3 and [linha[4] for linha in traco] == ["", "untimed init", "timed OFF", "untimed on"]
        assert traco[-1][1] == "ON" and traco[-1][3] < 19
        assert tabela(traco).startswith("| k | transição | m | t | x |")

    def test_bmc_sem_traco(self):
        assert bmc(lambda Xk, S: Xk["x"] > 22, K=5) == (None, None)

    def test_invariante(self):
        estados = lambda r: tuple(map(str, r))
        assert estados(inducao(P)) == ("unsat", "unsat")              # 18 ≤ x ≤ 22 é indutivo
        assert estados(inducao(lambda X: X["x"] >= 19)) == ("unsat", "sat")

    def test_zenao(self):
        r, ts = zeno(4, 0.01, 0)
        assert r == sat and ts[0] == 0 and ts[-1] < 0.01              # sem latência há traços de Zenão
        assert all(a <= b for a, b in zip(ts, ts[1:]))
        r, ts = zeno(4, 1, 1)
        assert str(r) == "unsat" and ts is None                       # com λ = 1 deixam de existir


if __name__ == "__main__":
    app.run()
