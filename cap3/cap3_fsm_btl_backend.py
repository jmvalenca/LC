"""Backend de `cap3_fsm_btl`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap3_fsm_btl_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import pytest


@app.class_definition
class FSM:
    """FSM / LFSM / ETS explícita: Q, I, delta (conjunto de pares), labels e erros opcionais."""

    def __init__(self, Q, I, delta, label=None, E=None):
        self.Q = list(Q)
        self.I = set(I)
        self.delta = set(delta)
        self.label = label or {}          # estado -> conjunto de labels
        self.E = set(E or [])

    def succ(self, s):
        return [t for (a, t) in self.delta if a == s]

    def pred(self, s):
        return [a for (a, t) in self.delta if t == s]

    def fecho(self):
        """delta* : menor relação com (x,x) e (x,z)∈δ ∧ (z,y)∈δ* ⇒ (x,y)∈δ*  (ponto fixo)."""
        D = {(x, x) for x in self.Q}
        while True:
            novo = D | {(x, y) for (x, z) in self.delta for (z2, y) in D if z == z2}
            if novo == D:
                return D
            D = novo

    def alcancaveis(self):
        """R: menor conjunto com I ⊆ R e  s∈R ∧ (s,r)∈δ ⇒ r∈R."""
        R = set(self.I)
        while True:
            novo = R | {t for (s, t) in self.delta if s in R}
            if novo == R:
                return R
            R = novo

    def inseguros(self):
        """U: menor conjunto com E ⊆ U e  (e,s)∈δ ∧ s∈U ⇒ e∈U."""
        U = set(self.E)
        while True:
            novo = U | {e for (e, s) in self.delta if s in U}
            if novo == U:
                return U
            U = novo

    def tracos(self, inicio=None):
        """Enumera todos os traços limitados 'rooted' como pares (prefixo, k).
        O traço é s_0 … s_{n-1} seguido de s_k, s_{k+1}, … (loop para a posição k)."""
        res = []

        def dfs(caminho):
            s = caminho[-1]
            suc = self.succ(s)
            if not suc:                                  # estado terminal: traço finito
                res.append((tuple(caminho), len(caminho) - 1))
            for t in suc:
                if t in caminho:                         # fecha um loop
                    res.append((tuple(caminho), caminho.index(t)))
                else:
                    dfs(caminho + [t])

        for s0 in (inicio if inicio is not None else sorted(self.I, key=str)):
            dfs([s0])
        return res


@app.function
def btl(fsm, traco, phi):
    """Devolve a lista de valores lógicos de phi em cada posição i do traço (prefixo, k)."""
    pref, k = traco
    n = len(pref)
    nxt = [i + 1 if i < n - 1 else k for i in range(n)]
    op = phi[0]
    if op == "true":
        return [True] * n
    if op == "p":
        return [phi[1] in fsm.label.get(s, set()) for s in pref]
    if op == "not":
        return [not v for v in btl(fsm, traco, phi[1])]
    if op in ("imp", "and", "or"):
        a, b = btl(fsm, traco, phi[1]), btl(fsm, traco, phi[2])
        f = {"imp": lambda x, y: (not x) or y,
             "and": lambda x, y: x and y,
             "or": lambda x, y: x or y}[op]
        return [f(x, y) for x, y in zip(a, b)]
    if op == "X":
        a = btl(fsm, traco, phi[1])
        return [a[nxt[i]] for i in range(n)]
    if op == "U":
        a, b = btl(fsm, traco, phi[1]), btl(fsm, traco, phi[2])
        v = [False] * n                       # menor ponto fixo
        while True:
            novo = [b[i] or (a[i] and v[nxt[i]]) for i in range(n)]
            if novo == v:
                return v
            v = novo
    if op == "F":
        return btl(fsm, traco, ("U", ("true",), phi[1]))
    if op == "G":
        return btl(fsm, traco, ("not", ("F", ("not", phi[1]))))
    raise ValueError(op)


@app.function
def valida(fsm, phi):
    """Σ ⊨ φ : φ é válida na posição 0 de todos os traços 'rooted'.
    Devolve (True, []) ou (False, contra-exemplos)."""
    contra = [t for t in fsm.tracos() if not btl(fsm, t, phi)[0]]
    return (not contra), contra


@app.function
def mostra_traco(t):
    pref, k = t
    return f"{' → '.join(map(str, pref[:k]))}{' → ' if k else ''}({' → '.join(map(str, pref[k:]))})^ω"


@app.class_definition
class TestFSM:
    """Testes pytest: `pytest cap3_fsm_btl_backend.py`."""

    @staticmethod
    def fsm():
        # 0 → 1 ⇄ 2, mais o estado isolado 3 (com laço); p vale em 1, q vale em 2; erro: 2
        return FSM([0, 1, 2, 3], {0}, {(0, 1), (1, 2), (2, 1), (3, 3)},
                   label={1: {"p"}, 2: {"q"}}, E={2})

    def test_sucessores_e_predecessores(self):
        m = self.fsm()
        assert m.succ(0) == [1] and m.succ(3) == [3]
        assert sorted(m.pred(1)) == [0, 2]

    def test_fecho(self):
        D = self.fsm().fecho()
        assert {(0, 0), (0, 1), (0, 2), (2, 1), (1, 1)} <= D
        assert (1, 0) not in D and (0, 3) not in D

    def test_alcancaveis_e_inseguros(self):
        m = self.fsm()
        assert m.alcancaveis() == {0, 1, 2}
        assert m.inseguros() == {0, 1, 2}

    def test_tracos(self):
        assert self.fsm().tracos() == [((0, 1, 2), 1)]
        # estado terminal: o traço fecha com um laço na última posição
        assert FSM([0, 1], {0}, {(0, 1)}).tracos() == [((0, 1), 1)]

    def test_btl(self):
        m, t = self.fsm(), ((0, 1, 2), 1)
        p, q = ("p", "p"), ("p", "q")
        assert btl(m, t, p) == [False, True, False]
        assert btl(m, t, ("X", p)) == [True, False, True]
        assert btl(m, t, ("F", q)) == [True, True, True]
        assert btl(m, t, ("G", p)) == [False, False, False]
        assert btl(m, t, ("G", ("or", p, q))) == [False, True, True]
        assert btl(m, t, ("U", ("not", q), q)) == [True, True, True]
        assert btl(m, t, ("imp", p, ("X", q))) == [True, True, True]
        with pytest.raises(ValueError):
            btl(m, t, ("Z", p))

    def test_valida(self):
        m = self.fsm()
        assert valida(m, ("F", ("p", "q"))) == (True, [])
        assert valida(m, ("p", "p")) == (False, [((0, 1, 2), 1)])

    def test_mostra_traco(self):
        assert mostra_traco(((0, 1, 2), 1)) == "0 → (1 → 2)^ω"
        assert mostra_traco(((0, 1), 0)) == "(0 → 1)^ω"


if __name__ == "__main__":
    app.run()
