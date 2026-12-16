"""Backend de `cap4_1_mc_heuristica`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap4_1_mc_heuristica_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import random
    import z3
    from cap4_1_mc_interpolantes_backend import SFOTS, iguais, itp_forte, itp_fraco, sistemas, unsat
    from pdr_lia_backend import CFA


@app.function
def sistemas_novos():
    """Dois SFOTS onde só uma das direções (frente ou trás) converge."""
    INT = z3.IntSort()
    return {
        "Ciclo 0..5, E: x = −3 (seguro; a frente converge, trás não)": lambda: SFOTS(
            {"x": INT}, lambda s: s["x"] == 0,
            lambda s, t: t["x"] == z3.If(s["x"] == 5, 0, s["x"] + 1), lambda s: s["x"] == -3),
        "Sobe sempre, E: x = −3 (seguro; trás converge, a frente não)": lambda: SFOTS(
            {"x": INT}, lambda s: s["x"] == 0,
            lambda s, t: t["x"] == z3.If(s["x"] >= 0, s["x"] + 1, s["x"]), lambda s: s["x"] == -3),
    }


@app.function
def todos_os_sistemas():
    """Os SFOTS de `cap4_1_mc_interpolantes` mais os dois novos."""
    return {**sistemas(), **sistemas_novos()}


@app.function
def conta(fs, vs, K=6):
    """Nº de modelos distintos (projetados em vs), até K: medida grosseira do tamanho de um conjunto."""
    s = z3.Solver()
    s.set("timeout", 5000)
    s.add(*fs)
    k = 0
    while k < K and s.check() == z3.sat:
        mdl = s.model()
        k += 1
        s.add(z3.Or([v != mdl.eval(v, model_completion=True) for v in vs]))
    return k


@app.function
def model_check(sf, politica="heurística", max_iter=16, max_maj=14, K=6, seed=0):
    """politica: 'heurística' | 'forte' | 'fraco'. Devolve (veredicto, ciclos, custo = nº de chamadas ao solver)."""
    rnd = random.Random(seed)
    X = lambda i: sf.clone("X", i)
    Y = lambda j: sf.clone("Y", j)
    custo = 0

    def U(*fs):
        nonlocal custo
        custo += 1
        return unsat(*fs)

    def itp(f, A, B, topo):
        nonlocal custo
        custo += 1
        return sf.para_base(f(A, B), topo)

    def rotina_forte(A, Um, n, m):
        C = itp(itp_forte, A, Um, Y(m))
        S, fr = C, []
        for _ in range(max_maj):
            A5 = z3.And(sf.em(S, X(n)), sf.T(X(n), Y(m)))
            if not U(A5, Um):
                return False, fr
            Cs = itp(itp_forte, A5, Um, Y(m))
            if U(Cs, z3.Not(S)):
                return True, fr
            fr.append(conta([Cs, z3.Not(S)], list(sf.base.values()), K))
            S = z3.simplify(z3.Or(S, Cs))
        return False, fr

    if not U(sf.I(sf.base), sf.E(sf.base)):
        return "unsafe", 0, custo
    n = m = 0
    Rn, Um = sf.I(X(0)), sf.E(Y(0))
    aF, bF, cF, histF, histB = 1.0, 1.0, max_maj / 2, [], []
    for it in range(max_iter):
        A = z3.And(Rn, iguais(X(n), Y(m)))
        if not U(A, Um):
            return "unsafe", it + 1, custo
        usar_forte = politica == "forte"
        if politica != "forte":                       # 1) teste fraco
            Cw = itp(itp_fraco, A, Um, Y(m))
            cti = [sf.em(Cw, X(n)), sf.T(X(n), X(n + 1)), z3.Not(sf.em(Cw, X(n + 1)))]
            if U(*cti):
                return "safe", it + 1, custo
            histB.append(conta(cti, list(X(n).values()), K))
        if politica == "heurística":                  # 2) vale a pena tentar o forte?
            pF = rnd.betavariate(aF, bF)
            if len(histF) >= 2 and histF[-1] >= histF[-2] and histF[-1] >= K:
                pF *= 0.3                             # a fronteira para a frente não encolhe
            pB = 0.5 if len(histB) < 2 or histB[-1] < histB[-2] else 0.15
            poupanca = 3.0 * min(max_iter - it - 1, 1.0 / pB)
            usar_forte = pF * poupanca > cF
        if usar_forte:
            c0 = custo
            ok, fr = rotina_forte(A, Um, n, m)
            if ok:
                return "safe", it + 1, custo
            histF += fr[-2:]
            aF += 0.5 if len(histF) >= 2 and histF[-1] < histF[-2] else 0.0
            bF += 1.0
            cF = 0.5 * cF + 0.5 * (custo - c0)
        # 3) índice acoplado à direção que está a dar frutos
        if politica == "forte" or (usar_forte and not (len(histB) >= 2 and histB[-1] < histB[-2])):
            Rn = z3.And(Rn, sf.T(X(n), X(n + 1)))
            n += 1
        else:
            Um = z3.And(Um, sf.T(Y(m + 1), Y(m)))
            m += 1
    return "unknown", max_iter, custo


@app.function
def para_cfa(sf):
    """SFOTS -> CFA system → do → error; booleanos como inteiros em {0, 1}."""
    nomes = list(sf.X)
    X = {v: z3.Int(v) for v in nomes}
    Xp = {v: z3.Int(v + "'") for v in nomes}
    boo = [v for v, s in sf.X.items() if s == z3.BoolSort()]

    def st(D):
        return {v: (D[v] == 1 if v in boo else D[v]) for v in nomes}

    def dom(D):
        return z3.And([z3.And(D[v] >= 0, D[v] <= 1) for v in boo]) if boo else z3.BoolVal(True)

    ramos = {("system", "do"): z3.And(sf.I(st(Xp)), dom(Xp)),
             ("do", "do"): z3.And(dom(X), sf.T(st(X), st(Xp)), dom(Xp)),
             ("do", "error"): z3.And(dom(X), sf.E(st(X)), z3.And([Xp[v] == X[v] for v in nomes]))}
    c = CFA(nomes, ramos, "SFOTS")
    c.X, c.Xp = [X[v] for v in nomes], [Xp[v] for v in nomes]
    return c


@app.function
def com_contagem(f):
    """Corre f() e devolve (resultado, nº de chamadas a Solver.check, segundos)."""
    import time
    original, n = z3.Solver.check, [0]

    def conta(self, *a):
        n[0] += 1
        return original(self, *a)

    z3.Solver.check = conta
    t = time.time()
    try:
        r = f()
    finally:
        z3.Solver.check = original
    return r, n[0], time.time() - t


@app.class_definition
class TestHeuristica:
    """Testes pytest: `pytest cap4_1_mc_heuristica_backend.py`
    (precisa de `cap4_1_mc_interpolantes_backend.py` e `pdr_lia_backend.py` na mesma pasta)."""

    def test_sistemas(self):
        assert len(sistemas_novos()) == 2 and len(todos_os_sistemas()) == 10
        assert all(isinstance(mk(), SFOTS) for mk in sistemas_novos().values())

    def test_conta(self):
        x = z3.Int("x")
        assert conta([x >= 0, x < 3], [x]) == 3
        assert conta([x >= 0], [x], K=4) == 4
        assert conta([x < 0, x > 0], [x]) == 0

    def test_sistema_inseguro(self):
        mk = todos_os_sistemas()["Saltos +3/−2, E: x = 7 (inseguro)"]
        for politica in ("forte", "fraco", "heurística"):
            veredicto, ciclos, custo = model_check(mk(), politica)
            assert veredicto == "unsafe" and ciclos == 5 and custo > 0   # traço mais curto: 4 transições

    def test_sistema_seguro(self):
        mk = todos_os_sistemas()["Euclides, E: a ≤ 0 ∨ b ≤ 0 (seguro)"]
        veredicto, ciclos, custo = model_check(mk(), "fraco")
        assert (veredicto, ciclos) == ("safe", 1) and custo == 4

    def test_para_cfa(self):
        c = para_cfa(todos_os_sistemas()["Exemplo A: contador com on/off (seguro)"]())
        assert isinstance(c, CFA) and c.nomes == ["x", "on"]
        assert set(c.ramos) == {("system", "do"), ("do", "do"), ("do", "error")}
        assert [str(v) for v in c.Xp] == ["x'", "on'"]

    def test_com_contagem(self):
        x = z3.Int("x")
        original = z3.Solver.check
        r, chamadas, segundos = com_contagem(lambda: unsat(x > 0, x < 0))
        assert r is True and chamadas == 1 and segundos >= 0
        assert z3.Solver.check is original                     # o contador é retirado no fim


if __name__ == "__main__":
    app.run()
