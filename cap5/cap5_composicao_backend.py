"""Backend de `cap5_composicao`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap5_composicao_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import pytest
    import math
    from z3 import And, Const, EnumSort, Not, Optimize, Or, Real, Solver, is_true, sat
    ModoT, (T_INIT, T_OFF, T_ON) = EnumSort("ModoT", ["INIT", "OFF", "ON"])
    ModoC, (C_INIT, C_OFF, C_ON) = EnumSort("ModoC", ["INIT", "OFF", "ON"])


@app.class_definition
class AH:
    """Autómato híbrido descrito pelas suas transições específicas."""

    def __init__(self, nome, sort, modos, variaveis, tempo, init, untimed, timed):
        self.nome, self.sort, self.modos = nome, sort, modos
        self.variaveis, self.tempo = variaveis, tempo
        self._init, self._untimed, self._timed = init, untimed, timed

    def estado(self, k):
        X = {"modo": Const(f"{self.nome}_modo_{k}", self.sort)}
        X.update({v: Real(f"{self.nome}_{v}_{k}") for v in self.variaveis})
        return X

    def init(self, X):
        return self._init(self, X)

    def dur(self, X, Y):
        return Y[self.tempo] - X[self.tempo]

    def untimed(self, X, Y):
        return self._untimed(self, X, Y)

    def timed(self, X, Y):
        return self._timed(self, X, Y)


@app.function
def duracoes(modo, lam=0.0, eps=0.1):
    """Devolve (restrição para untimed, restrição para timed) sobre a duração d."""
    if modo == "livre":
        return (lambda d: d >= 0), (lambda d: d > 0)
    if modo == "zero":
        return (lambda d: d == 0), (lambda d: d > 0)
    return (lambda d: And(d >= lam, d < eps)), (lambda d: d > 2 * eps)


@app.function
def termostato(duracao="zero", bilateral=False, lam=0.0, eps=0.1):
    du, dt = duracoes(duracao, lam, eps)

    def init(A, X):
        return And(X["modo"] == T_INIT, X["t"] == 0, X["x"] == 20)

    def untimed(A, X, Y):
        base = lambda m0, m1, *g: And(X["modo"] == m0, Y["modo"] == m1, *g,
                                      Y["x"] == X["x"], du(A.dur(X, Y)))
        return {"init": base(T_INIT, T_OFF),
                "on": base(T_OFF, T_ON, X["x"] < 19),
                "off": base(T_ON, T_OFF, X["x"] >= 21)}

    def timed(A, X, Y):
        d, dx = A.dur(X, Y), Y["x"] - X["x"]
        off = [5 * dx <= -18 * d, X["x"] >= 18, Y["x"] >= 18]
        on = [5 * dx >= 3 * d, X["x"] <= 22, Y["x"] <= 22]
        if bilateral:
            off += [5 * dx >= -22 * d, X["x"] <= 22, Y["x"] <= 22]
            on += [5 * dx <= 7 * d, X["x"] >= 18, Y["x"] >= 18]
        return {"OFF": And(X["modo"] == T_OFF, Y["modo"] == T_OFF, dt(d), *off),
                "ON": And(X["modo"] == T_ON, Y["modo"] == T_ON, dt(d), *on)}

    return AH("T", ModoT, ["INIT", "OFF", "ON"], ["t", "x"], "t", init, untimed, timed)


@app.function
def contador(duracao="zero", lam=0.0, eps=0.1):
    du, dt = duracoes(duracao, lam, eps)

    def init(A, X):
        return And(X["modo"] == C_INIT, X["tau"] == 0, X["c"] == 0)

    def untimed(A, X, Y):
        base = lambda m0, m1: And(X["modo"] == m0, Y["modo"] == m1, Y["c"] == X["c"], du(A.dur(X, Y)))
        return {"init": base(C_INIT, C_OFF), "on": base(C_OFF, C_ON), "off": base(C_ON, C_OFF)}

    def timed(A, X, Y):
        d, dc = A.dur(X, Y), Y["c"] - X["c"]
        return {"OFF": And(X["modo"] == C_OFF, Y["modo"] == C_OFF, dt(d), dc == 0),
                "ON": And(X["modo"] == C_ON, Y["modo"] == C_ON, dt(d), dc == d)}

    return AH("C", ModoC, ["INIT", "OFF", "ON"], ["tau", "c"], "tau", init, untimed, timed)


@app.class_definition
class Composicao:
    def __init__(self, A0, A1, eps=0, com_mixed=True):
        self.A0, self.A1, self.eps, self.com_mixed = A0, A1, eps, com_mixed
        self.eventos = sorted(set(A0.untimed(*[A0.estado("_")] * 2)) & set(A1.untimed(*[A1.estado("_")] * 2)))

    def estado(self, k):
        return (self.A0.estado(k), self.A1.estado(k))

    def init(self, Y):
        return And(self.A0.init(Y[0]), self.A1.init(Y[1]))

    def eqd(self, Y, Z):
        d = self.A0.dur(Y[0], Z[0]) - self.A1.dur(Y[1], Z[1])
        return d == 0 if self.eps == 0 else And(-self.eps <= d, d <= self.eps)

    def sincronismos(self, Y, Z):
        u0, u1 = self.A0.untimed(Y[0], Z[0]), self.A1.untimed(Y[1], Z[1])
        t0, t1 = self.A0.timed(Y[0], Z[0]), self.A1.timed(Y[1], Z[1])
        fam = {
            "untimed": {f"untimed {e}": And(u0[e], u1[e]) for e in self.eventos},
            "timed": {f"timed {m},{n}": And(t0[m], t1[n]) for m in t0 for n in t1},
            "mixed": {},
        }
        if self.com_mixed:
            fam["mixed"].update({f"mixed {e}|{n}": And(u0[e], t1[n]) for e in u0 for n in t1})
            fam["mixed"].update({f"mixed {m}|{e}": And(t0[m], u1[e]) for m in t0 for e in u1})
        return fam

    def todas(self, Y, Z):
        return {k: v for fam in self.sincronismos(Y, Z).values() for k, v in fam.items()}

    def trans(self, Y, Z):
        return And(self.eqd(Y, Z), Or(list(self.todas(Y, Z).values())))


@app.function
def compoe(A0, A1, eps=0, com_mixed=True):
    return Composicao(A0, A1, eps, com_mixed)


@app.function
def mixed_possivel(duracao, eps_eqd, lam=0.0, eps=0.1):
    H = compoe(termostato(duracao, lam=lam, eps=eps), contador(duracao, lam=lam, eps=eps), eps_eqd)
    Y, Z = H.estado(0), H.estado(1)
    s = Solver()
    s.add(H.eqd(Y, Z), Or(list(H.sincronismos(Y, Z)["mixed"].values())))
    return s.check()


@app.function
def trans_manual(Y, Z):
    (T, C), (T_, C_) = Y, Z
    m, t, x = T["modo"], T["t"], T["x"]
    n, tau, c = C["modo"], C["tau"], C["c"]
    m_, t_, x_ = T_["modo"], T_["t"], T_["x"]
    n_, tau_, c_ = C_["modo"], C_["tau"], C_["c"]
    fixo = And(x_ == x, c_ == c, t_ == t, tau_ == tau)
    off = And(5 * (x_ - x) <= -18 * (t_ - t), x >= 18, x_ >= 18)
    on = And(5 * (x_ - x) >= 3 * (t_ - t), x <= 22, x_ <= 22)
    return Or(
        And(m == T_INIT, n == C_INIT, m_ == T_OFF, n_ == C_OFF, fixo),
        And(m == T_OFF, n == C_OFF, m_ == T_ON, n_ == C_ON, x < 19, fixo),
        And(m == T_ON, n == C_ON, m_ == T_OFF, n_ == C_OFF, x >= 21, fixo),
        And(m == T_OFF, n == C_OFF, m_ == T_OFF, n_ == C_OFF, off,
            t_ > t, c_ == c, tau_ - tau == t_ - t),
        And(m == T_OFF, n == C_ON, m_ == T_OFF, n_ == C_ON, off,
            t_ > t, c_ - c == tau_ - tau, tau_ - tau == t_ - t),
        And(m == T_ON, n == C_OFF, m_ == T_ON, n_ == C_OFF, on,
            t_ > t, c_ == c, tau_ - tau == t_ - t),
        And(m == T_ON, n == C_ON, m_ == T_ON, n_ == C_ON, on,
            t_ > t, c_ - c == tau_ - tau, tau_ - tau == t_ - t),
    )


@app.function
def valor(m, v):
    r = m.eval(v, model_completion=True)
    try:
        return f"{float(r.as_fraction()):.4g}"
    except Exception:
        return str(r)


@app.function
def bmc(H, alvo, K=15):
    S = [H.estado(0)]
    s = Solver()
    s.add(H.init(S[0]))
    for k in range(K + 1):
        s.push()
        s.add(alvo(S))
        if s.check() == sat:
            m = s.model()
            linhas = []
            for j, (T, C) in enumerate(S):
                usada = "" if j == 0 else next(
                    nm for nm, f in H.todas(S[j - 1], S[j]).items() if is_true(m.eval(f, model_completion=True)))
                linhas.append(f"| {j} | {usada} | {valor(m, T['modo'])} | {valor(m, T['t'])} | {valor(m, T['x'])} "
                              f"| {valor(m, C['modo'])} | {valor(m, C['tau'])} | {valor(m, C['c'])} |")
            return k, ("| j | sincronismo | m | t | x | n | τ | c |\n|---|---|---|---|---|---|---|---|\n"
                       + "\n".join(linhas))
        s.pop()
        S.append(H.estado(k + 1))
        s.add(H.trans(S[k], S[k + 1]))
    return None, "sem traço"


@app.function
def I(Y):
    T, C = Y
    mesmo = Or(And(T["modo"] == T_INIT, C["modo"] == C_INIT),
               And(T["modo"] == T_OFF, C["modo"] == C_OFF),
               And(T["modo"] == T_ON, C["modo"] == C_ON))
    return And(mesmo, C["tau"] == T["t"], 0 <= C["c"], C["c"] <= T["t"], 18 <= T["x"], T["x"] <= 22)


@app.function
def simula_composto(T_fim=10.0, liga=19.0, desliga=21.0, passo=0.001):
    ts, xs, cs = [0.0], [20.0], [0.0]
    modo, t, x, c = "OFF", 0.0, 20.0, 0.0
    while t < T_fim - 1e-12:
        d = min(passo, T_fim - t)
        if modo == "OFF":
            x = x * math.exp(-d / 5)
        else:
            x = 25 - (25 - x) * math.exp(-d / 5)
            c += d
        t += d
        if modo == "OFF" and x <= liga:
            modo = "ON"
        elif modo == "ON" and x >= desliga:
            modo = "OFF"
        ts.append(t)
        xs.append(x)
        cs.append(c)
    return ts, xs, cs


@app.function
def max_c(bilateral, K, T_fim=10):
    H_ = compoe(termostato("zero", bilateral=bilateral), contador("zero"))
    S = [H_.estado(j) for j in range(K + 1)]
    o = Optimize()
    o.add(H_.init(S[0]), *[H_.trans(S[j], S[j + 1]) for j in range(K)])
    # um passo timed pode sempre ser partido em dois, por isso basta exigir t = T_fim no último passo
    o.add(S[K][0]["t"] == T_fim)
    h = o.maximize(S[K][1]["c"])
    if o.check() != sat:
        return "sem traço"
    v = h.value()
    try:
        return f"{float(v.as_fraction()):.3f}"
    except AttributeError:
        return f"`{v}` (supremo, não atingido)"


@app.class_definition
class TestComposicao:
    """Testes pytest: `pytest cap5_composicao_backend.py`."""

    @staticmethod
    def H():
        return compoe(termostato("zero"), contador("zero"))

    def test_duracoes(self):
        untimed, timed = duracoes("livre")
        assert untimed(0) and timed(1) and not timed(0)
        untimed, timed = duracoes("zero")
        assert untimed(0) and not untimed(1) and timed(1)

    def test_automatos(self):
        T, C = termostato(), contador()
        X, Y = T.estado(0), T.estado(1)
        assert set(X) == {"modo", "t", "x"} and str(X["x"]) == "T_x_0"
        assert set(T.untimed(X, Y)) == {"init", "on", "off"} and set(T.timed(X, Y)) == {"OFF", "ON"}
        assert set(C.estado(0)) == {"modo", "tau", "c"} and C.tempo == "tau"

    def test_sincronismos(self):
        H = self.H()
        assert H.eventos == ["init", "off", "on"]
        Y, Z = H.estado(0), H.estado(1)
        fam = H.sincronismos(Y, Z)
        assert [len(fam[f]) for f in ("untimed", "timed", "mixed")] == [3, 4, 12]
        assert len(H.todas(Y, Z)) == 19
        sem = compoe(termostato(), contador(), com_mixed=False)
        assert sem.sincronismos(Y, Z)["mixed"] == {}

    def test_mixed(self):
        assert str(mixed_possivel("zero", 0)) == "unsat"       # untimed dura 0 e timed dura > 0
        assert mixed_possivel("livre", 0) == sat

    def test_bmc(self):
        k, tab = bmc(self.H(), lambda S: S[-1][1]["modo"] == C_ON)
        assert k == 3 and tab.startswith("| j | sincronismo |")
        assert "untimed init" in tab and "timed OFF,OFF" in tab and "untimed on" in tab
        # o contador nunca ultrapassa o tempo decorrido
        assert bmc(self.H(), lambda S: S[-1][1]["c"] > S[-1][0]["t"], K=4) == (None, "sem traço")

    def test_invariante_indutivo(self):
        H = self.H()
        Y, Z = H.estado(0), H.estado(1)
        s = Solver()
        s.add(H.init(Y), Not(I(Y)))
        assert str(s.check()) == "unsat"
        s = Solver()
        s.add(I(Y), H.trans(Y, Z), Not(I(Z)))
        assert str(s.check()) == "unsat"

    def test_simulacao(self):
        ts, xs, cs = simula_composto(T_fim=1.0, passo=0.01)
        assert ts[0] == 0 and ts[-1] == pytest.approx(1.0) and len(ts) == len(xs) == len(cs)
        assert all(a <= b for a, b in zip(cs, cs[1:])) and 0 < cs[-1] < 1
        assert all(18.9 < x < 21.1 for x in xs)

    def test_max_c(self):
        assert max_c(False, 1, T_fim=1) == "sem traço"         # um só passo (untimed init) não chega a t = 1
        assert max_c(False, 4, T_fim=1) != "sem traço"


if __name__ == "__main__":
    app.run()
