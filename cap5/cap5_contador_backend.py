"""Backend de `cap5_contador`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap5_contador_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    from z3 import And, Const, EnumSort, Not, Or, Real, Solver, is_true, sat
    ModoC, (INIT, OFF, ON) = EnumSort("ModoC", ["INIT", "OFF", "ON"])


@app.function
def estado(k):
    return {"n": Const(f"n_{k}", ModoC), "tau": Real(f"tau_{k}"), "c": Real(f"c_{k}")}


@app.function
def init(Y):
    return And(Y["n"] == INIT, Y["tau"] == 0, Y["c"] == 0)


@app.function
def fixo(Y, Z):
    return And(Z["tau"] == Y["tau"], Z["c"] == Y["c"])


@app.function
def transicoes(Y, Z):
    dt, dc = Z["tau"] - Y["tau"], Z["c"] - Y["c"]
    return {
        "untimed init": And(Y["n"] == INIT, Z["n"] == OFF, fixo(Y, Z)),
        "untimed on": And(Y["n"] == OFF, Z["n"] == ON, fixo(Y, Z)),
        "untimed off": And(Y["n"] == ON, Z["n"] == OFF, fixo(Y, Z)),
        "timed OFF": And(Y["n"] == OFF, Z["n"] == OFF, dc == 0, dt > 0),
        "timed ON": And(Y["n"] == ON, Z["n"] == ON, dc == dt, dt > 0),
    }


@app.function
def trans(Y, Z):
    return Or(list(transicoes(Y, Z).values()))


@app.function
def valor(m, v):
    r = m.eval(v, model_completion=True)
    try:
        return f"{float(r.as_fraction()):.4g}"
    except Exception:
        return str(r)


@app.function
def traco(k, restr):
    S = [estado(j) for j in range(k + 1)]
    s = Solver()
    s.add(init(S[0]), *[trans(S[j], S[j + 1]) for j in range(k)], *restr(S))
    if s.check() != sat:
        return None
    m = s.model()
    linhas = []
    for j, Y in enumerate(S):
        usada = "" if j == 0 else next(
            n for n, f in transicoes(S[j - 1], Y).items() if is_true(m.eval(f, model_completion=True)))
        linhas.append(f"| {j} | {usada} | {valor(m, Y['n'])} | {valor(m, Y['tau'])} | {valor(m, Y['c'])} |")
    return "| k | transição | n | τ | c |\n|---|---|---|---|---|\n" + "\n".join(linhas)


@app.function
def inducao(P):
    Y, Z = estado("Y"), estado("Z")
    a, b = Solver(), Solver()
    a.add(init(Y), Not(P(Y)))
    b.add(P(Y), trans(Y, Z), Not(P(Z)))
    return a.check(), b.check()


@app.class_definition
class TestContador:
    """Testes pytest: `pytest cap5_contador_backend.py`."""

    def test_estado_e_transicoes(self):
        Y, Z = estado(0), estado(1)
        assert set(Y) == {"n", "tau", "c"} and str(Y["c"]) == "c_0"
        assert list(transicoes(Y, Z)) == ["untimed init", "untimed on", "untimed off", "timed OFF", "timed ON"]

    def test_traco(self):
        t = traco(3, lambda S: [S[3]["c"] == 2])
        assert t.startswith("| k | transição | n | τ | c |")
        linhas = t.splitlines()[2:]
        assert len(linhas) == 4
        assert [l.split("|")[2].strip() for l in linhas] == ["", "untimed init", "untimed on", "timed ON"]
        assert linhas[-1].split("|")[3:6] == [" ON ", " 2 ", " 2 "]

    def test_traco_impossivel(self):
        assert traco(2, lambda S: [S[2]["c"] > 0]) is None            # c só cresce no modo ON
        assert traco(3, lambda S: [S[3]["c"] > S[3]["tau"]]) is None

    def test_inducao(self):
        estados = lambda r: tuple(map(str, r))
        assert estados(inducao(lambda Y: Y["c"] >= 0)) == ("unsat", "unsat")
        assert estados(inducao(lambda Y: Y["c"] <= Y["tau"])) == ("unsat", "unsat")
        assert estados(inducao(lambda Y: Y["c"] == 0)) == ("unsat", "sat")
        assert estados(inducao(lambda Y: Y["n"] == OFF)) == ("sat", "sat")

    def test_valor(self):
        Y = estado(0)
        s = Solver()
        s.add(init(Y))
        assert s.check() == sat
        m = s.model()
        assert valor(m, Y["tau"]) == "0" and valor(m, Y["n"]) == "INIT"


if __name__ == "__main__":
    app.run()
