"""Backend de `cap4_1_acessibilidade`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap4_1_acessibilidade_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import z3


@app.class_definition
class SFOTS:
    """Σ ≡ ⟨X, I, T, E⟩. X = {nome: sort}; I, E: estado -> fórmula; T: (s, t) -> fórmula."""

    def __init__(self, X, I, T, E, nome="Σ", prefixo="x"):
        self.X, self.I, self.T, self.E, self.nome, self.prefixo = X, I, T, E, nome, prefixo
        self._cache = {}

    def clone(self, i, prefixo=None):
        """next determinístico: o clone i é criado uma única vez."""
        p = self.prefixo if prefixo is None else prefixo
        if (p, i) not in self._cache:
            self._cache[(p, i)] = {v: z3.Const(f"{p.upper()}{i}.{v}", s) for v, s in self.X.items()}
        return self._cache[(p, i)]

    def B(self, s, t):
        """Transição inversa: B(s, t) ≡ T(t, s)."""
        return self.T(t, s)

    def dual(self):
        """Σ^⊤ ≡ ⟨Y, E, B, I⟩ (as variáveis Y são clones de X com outro prefixo)."""
        d = SFOTS(self.X, self.E, self.B, self.I, nome=self.nome + "^⊤", prefixo="y")
        d._cache = self._cache
        return d

    def traco(self, n, prefixo=None):
        """R_n ≡ I(X_0) ∧ T(X_0,X_1) ∧ … ∧ T(X_{n-1},X_n)  (traço de exatamente n transições)."""
        S = [self.clone(i, prefixo) for i in range(n + 1)]
        return z3.And([self.I(S[0])] + [self.T(S[i], S[i + 1]) for i in range(n)]), S


@app.function
def iguais(s, t):
    return z3.And([s[v] == t[v] for v in s])


@app.function
def exemplos():
    INT, BOOL = z3.IntSort(), z3.BoolSort()

    def ex_1():
        # atribuição x ← x − 1:  T ≡ (x = x' + 1)
        return SFOTS({"x": INT}, lambda s: s["x"] == 5,
                     lambda s, t: s["x"] == t["x"] + 1,
                     lambda s: s["x"] < 0)

    def ex_A():
        def T(s, t):
            x, on, x_, on_ = s["x"], s["on"], t["x"], t["on"]
            return z3.Or(z3.And(on, x > 0, x_ == x - 1, on_ == on),
                         z3.And(on, x == 0, x_ == x, on_ == z3.Not(on)))
        return SFOTS({"x": INT, "on": BOOL}, lambda s: z3.And(s["x"] > 0, s["on"]), T,
                     lambda s: z3.And(s["x"] != 0, z3.Not(s["on"])))

    def euclides(E):
        def T(s, t):
            a, b, c, a_, b_, c_ = s["a"], s["b"], s["c"], t["a"], t["b"], t["c"]
            return z3.Or(z3.And(a == b, c == 0, a_ == a, b_ == b, c_ == 1),
                         z3.And(a > b, c == 0, a_ + b == a, b_ == b, c_ == 0),
                         z3.And(a < b, c == 0, b_ + a == b, a_ == a, c_ == 0),
                         z3.And(c == 1, c_ == 1, a_ == a, b_ == b))
        return lambda: SFOTS({"a": INT, "b": INT, "c": INT},
                             lambda s: z3.And(s["a"] > 0, s["b"] > 0, s["c"] == 0), T, E)

    def saltos():
        return SFOTS({"x": INT}, lambda s: s["x"] == 0,
                     lambda s, t: z3.Or(t["x"] == s["x"] + 3, t["x"] == s["x"] - 2),
                     lambda s: s["x"] == 7)

    return {
        "Exemplo 1: x ← x − 1, I: x = 5, E: x < 0 (inseguro)": ex_1,
        "Exemplo A (3ª parte): contador com on/off (seguro)": ex_A,
        "Euclides, E: a ≤ 0 ∨ b ≤ 0 (seguro)": euclides(lambda s: z3.Or(s["a"] <= 0, s["b"] <= 0)),
        "Euclides, E: c = 1 ∧ a > 2 (inseguro)": euclides(lambda s: z3.And(s["c"] == 1, s["a"] > 2)),
        "Saltos +3/−2, I: x = 0, E: x = 7 (inseguro)": saltos,
    }


@app.function
def Q(sf, n, m):
    """Q_{n,m} ≡ R_n ∧ (X_n = Y_m) ∧ U_m  e as listas de clones usadas."""
    Rn, Xs = sf.traco(n)
    Um, Ys = sf.dual().traco(m)
    return z3.And(Rn, iguais(Xs[n], Ys[m]), Um), Xs, Ys


@app.function
def contra_exemplo(sf, n, m):
    """Se Q_{n,m} é sat: o traço X_0 … X_n = Y_m … Y_0 (de I até E)."""
    f, Xs, Ys = Q(sf, n, m)
    s = z3.Solver()
    s.add(f)
    if s.check() != z3.sat:
        return None
    md = s.model()
    val = lambda st: {v: md.eval(c, model_completion=True) for v, c in st.items()}
    return [val(st) for st in Xs] + [val(st) for st in reversed(Ys[:-1])]


@app.function
def topos(sist, n, limite=6):
    """SAT⁺ restrito ao topo X_n: estados distintos que terminam um traço de n transições."""
    f, S = sist.traco(n)
    s = z3.Solver()
    s.set("timeout", 3000)
    s.add(f)
    vs = list(S[n].values())
    out = []
    while len(out) < limite and s.check() == z3.sat:
        md = s.model()
        vals = [md.eval(v, model_completion=True) for v in vs]
        out.append("(" + ", ".join(f"{k}={a}" for k, a in zip(sist.X, vals)) + ")")
        s.add(z3.Or([v != a for v, a in zip(vs, vals)]))
    return out


@app.class_definition
class TestAcessibilidade:
    """Testes pytest: `pytest cap4_1_acessibilidade_backend.py`."""

    @staticmethod
    def ex1():
        return exemplos()["Exemplo 1: x ← x − 1, I: x = 5, E: x < 0 (inseguro)"]()

    @staticmethod
    def sat(f):
        s = z3.Solver()
        s.add(f)
        return s.check() == z3.sat

    def test_exemplos(self):
        ex = exemplos()
        assert len(ex) == 5 and all(isinstance(mk(), SFOTS) for mk in ex.values())

    def test_clones_e_dual(self):
        sf = self.ex1()
        assert sf.clone(0) is sf.clone(0) and str(sf.clone(2)["x"]) == "X2.x"
        d = sf.dual()
        assert str(d.clone(1)["x"]) == "Y1.x" and d.nome == "Σ^⊤"
        s, t = sf.clone(0), sf.clone(1)
        assert not self.sat(sf.B(s, t) != sf.T(t, s))

    def test_traco(self):
        sf = self.ex1()
        Rn, Xs = sf.traco(3)
        assert len(Xs) == 4 and not self.sat(z3.And(Rn, Xs[3]["x"] != 2))

    def test_Q(self):
        sf = self.ex1()
        # X_n = 5 - n e Y_m = y0 + m com y0 < 0: Q_{n,m} é sat sse n + m ≥ 6
        assert not self.sat(Q(sf, 3, 2)[0])
        assert self.sat(Q(sf, 4, 2)[0]) and self.sat(Q(sf, 6, 0)[0])

    def test_contra_exemplo(self):
        sf = self.ex1()
        assert contra_exemplo(sf, 3, 2) is None
        tr = contra_exemplo(sf, 4, 2)
        assert [st["x"].as_long() for st in tr] == [5, 4, 3, 2, 1, 0, -1]

    def test_sistema_seguro(self):
        sf = exemplos()["Euclides, E: a ≤ 0 ∨ b ≤ 0 (seguro)"]()
        assert all(contra_exemplo(sf, n, m) is None for n in range(3) for m in range(2))

    def test_topos(self):
        sf = self.ex1()
        assert topos(sf, 2) == ["(x=3)"]
        inseguros = topos(sf.dual(), 1, limite=3)
        assert len(inseguros) == 3 and all(t.startswith("(x=") for t in inseguros)


if __name__ == "__main__":
    app.run()
