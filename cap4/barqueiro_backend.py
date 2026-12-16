"""Backend de `barqueiro`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `barqueiro_frontend.py`.
"""

import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")

with app.setup:
    from z3 import (
        And, Bool, BoolSort, BoolVal, ForAll, Function, If, Implies, Not, Or, Solver, SolverFor,
        Sum, is_true, sat,
    )
    from collections import deque
    NOMES = ["barqueiro", "lobo", "cordeiro", "couve"]
    ITENS = NOMES[1:]


@app.function
def estado(k):
    """Variáveis de estado na cópia k."""
    return [Bool(f"{n}_{k}") for n in NOMES]


@app.function
def init(s):
    return And([Not(x) for x in s])


@app.function
def objetivo(s):
    return And(s)


@app.function
def seguro(s):
    b, l, c, v = s
    return And(Not(And(l == c, c != b)),   # lobo sozinho com o cordeiro
               Not(And(c == v, c != b)))   # cordeiro sozinho com a couve


@app.function
def trans(s, t, pode_trazer=True):
    """Relação de transição entre os estados s e t.
    Com pode_trazer=False os itens só podem ir para a margem direita."""
    b, b_ = s[0], t[0]
    conds = [b_ == Not(b)]
    for i in range(1, 4):
        # o item fica, ou estava com o barqueiro e vai com ele
        conds.append(Or(t[i] == s[i], And(s[i] == b, t[i] == b_)))
        if not pode_trazer:
            conds.append(Implies(s[i], t[i]))
    # o barco leva no máximo um item
    conds.append(Sum([If(t[i] != s[i], 1, 0) for i in range(1, 4)]) <= 1)
    return And(conds)


@app.function
def avalia(m, S):
    return [[is_true(m.eval(x, model_completion=True)) for x in st] for st in S]


@app.function
def bmc(K, pode_trazer=True):
    """Devolve (k, traço, registo) para o menor k <= K, ou (None, None, registo)."""
    registo = []
    S = [estado(0)]
    s = Solver()
    s.add(init(S[0]), seguro(S[0]))
    for k in range(K + 1):
        s.push()
        s.add(objetivo(S[k]))
        r = s.check()
        registo.append((k, str(r)))
        if r == sat:
            return k, avalia(s.model(), S), registo
        s.pop()
        S.append(estado(k + 1))
        s.add(trans(S[k], S[k + 1], pode_trazer), seguro(S[k + 1]))
    return None, None, registo


@app.function
def todas_solucoes(k, pode_trazer=True):
    """Enumera todos os traços de comprimento exatamente k."""
    S = [estado(j) for j in range(k + 1)]
    s = Solver()
    s.add(init(S[0]), objetivo(S[k]))
    s.add([seguro(st) for st in S])
    s.add([trans(S[j], S[j + 1], pode_trazer) for j in range(k)])
    sols = []
    while s.check() == sat:
        tr = avalia(s.model(), S)
        sols.append(tr)
        # bloqueia este traço
        s.add(Or([x != v for st, vals in zip(S, tr) for x, v in zip(st, vals)]))
    return sols


@app.function
def descreve(tr):
    """Traduz um traço numa lista de travessias."""
    passos = []
    for s, t in zip(tr, tr[1:]):
        mov = [ITENS[i - 1] for i in range(1, 4) if s[i] != t[i]]
        sentido = "→ direita" if t[0] else "← esquerda"
        passos.append(f"leva o {mov[0]} {sentido}" if mov
                      else f"volta sozinho {sentido}")
    return passos


@app.function
def chc(pode_trazer):
    x, x_ = estado("x"), estado("x_")
    Inv = Function("Inv", *[BoolSort()] * 4, BoolSort())
    hs = SolverFor("HORN")
    hs.add(ForAll(x, Implies(init(x), Inv(*x))))
    hs.add(ForAll(x + x_, Implies(And(Inv(*x), trans(x, x_, pode_trazer), seguro(x_)),
                                  Inv(*x_))))
    hs.add(ForAll(x, Implies(And(Inv(*x), objetivo(x)), BoolVal(False))))
    r = hs.check()
    return r, (hs.model().eval(Inv(*x)) if r == sat else None)


@app.function
def seguro_py(s):
    b, l, c, v = s
    return not (l == c != b) and not (c == v != b)


@app.function
def sucessores_py(s, pode_trazer=True):
    for i in (None, 1, 2, 3):
        if i is not None and (s[i] != s[0] or (not pode_trazer and s[i])):
            continue
        t = list(s)
        t[0] = not s[0]
        if i:
            t[i] = t[0]
        if seguro_py(t):
            yield tuple(t)


@app.function
def bfs(pode_trazer=True):
    ini, fim = (False,) * 4, (True,) * 4
    dist, fila = {ini: 0}, deque([ini])
    while fila:
        s = fila.popleft()
        for t in sucessores_py(s, pode_trazer):
            if t not in dist:
                dist[t] = dist[s] + 1
                fila.append(t)
    return dist.get(fim)


@app.class_definition
class TestBarqueiro:
    """Testes pytest: `pytest barqueiro_backend.py`."""

    def test_pesquisa_explicita(self):
        assert bfs() == 7                                  # a solução clássica tem 7 travessias
        assert bfs(pode_trazer=False) is None              # sem trazer itens de volta não há solução
        assert seguro_py((True, False, True, False))       # o cordeiro vai com o barqueiro
        assert not seguro_py((True, False, False, False))  # lobo e cordeiro sozinhos
        assert set(sucessores_py((False,) * 4)) == {(True, False, True, False)}

    def test_bmc(self):
        k, traco, registo = bmc(8)
        assert k == 7 and len(traco) == 8
        assert registo == [(j, "unsat") for j in range(7)] + [(7, "sat")]
        assert traco[0] == [False] * 4 and traco[-1] == [True] * 4
        assert all(seguro_py(s) for s in traco)

    def test_bmc_sem_solucao(self):
        k, traco, registo = bmc(3)
        assert k is None and traco is None and len(registo) == 4
        assert bmc(9, pode_trazer=False)[0] is None

    def test_todas_as_solucoes(self):
        sols = todas_solucoes(7)
        assert len(sols) == 2                              # lobo primeiro ou couve primeiro
        assert todas_solucoes(5) == []
        for tr in sols:
            passos = descreve(tr)
            assert len(passos) == 7
            assert passos[0] == "leva o cordeiro → direita" and passos[1] == "volta sozinho ← esquerda"

    def test_chc(self):
        r, inv = chc(True)
        assert str(r) == "unsat" and inv is None           # o objetivo é alcançável
        r, inv = chc(False)
        assert r == sat and inv is not None                # há um invariante que exclui o objetivo


if __name__ == "__main__":
    app.run()
