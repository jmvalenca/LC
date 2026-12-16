"""Backend de `cap3_sfots`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap3_sfots_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import z3


@app.class_definition
class SFOTS:
    """⟨I, T, E⟩ sobre as variáveis X = {nome: sort}. I, E: estado -> fórmula; T: (s, t) -> fórmula."""

    def __init__(self, X, I, T, E):
        self.X, self.I, self.T, self.E = X, I, T, E
        self.x = self.estado("")          # as variáveis "livres" x

    def estado(self, tag):
        return {v: z3.Const(f"{v}{tag}", s) for v, s in self.X.items()}

    def subst(self, f, de, para):
        return z3.substitute(f, *[(de[v], para[v]) for v in self.X])


@app.function
def elimina(vs, f):
    """∃ vs · f  sem quantificadores (qe + simplificação)."""
    g = z3.Goal()
    g.add(z3.Exists(vs, f))
    # qe2 (eliminação guiada por modelos) produz fórmulas bastante mais compactas do que qe
    r = z3.OrElse(z3.Then("qe2", "ctx-solver-simplify"),
                  z3.Then("qe", "ctx-solver-simplify"))(g)
    return z3.simplify(z3.Or([z3.And(*sg) for sg in r]))


@app.function
def valida(f):
    s = z3.Solver()
    s.add(z3.Not(f))
    return s.check() == z3.unsat


@app.function
def unsat(*fs):
    s = z3.Solver()
    s.add(*fs)
    return s.check() == z3.unsat


@app.function
def imagem(sf, P, inversa=False):
    """∃y · P(y) ∧ T(y,x)  (ou T⁻¹(y,x) ≡ T(x,y)), como fórmula nas variáveis x."""
    y = sf.estado("_y")
    Py = sf.subst(P, sf.x, y)
    Tyx = sf.T(sf.x, y) if inversa else sf.T(y, sf.x)
    return elimina(list(y.values()), z3.And(Py, Tyx))


@app.function
def sequencia(sf, base, K, inversa=False):
    """Devolve [S_0,...] e o índice em que a união estabiliza (ou None)."""
    S = [z3.simplify(base)]
    for k in range(1, K + 1):
        S.append(imagem(sf, S[-1], inversa))
        if valida(z3.Implies(S[-1], z3.Or(S[:-1]))):     # S_k ⊆ S_0 ∪ … ∪ S_{k-1}
            return S, k
    return S, None


@app.function
def I_E(s):
    return z3.And(s["a"] > 0, s["b"] > 0, s["c"] == 0)


@app.function
def T_E(s, t):
    a, b, c, a_, b_, c_ = s["a"], s["b"], s["c"], t["a"], t["b"], t["c"]
    return z3.Or(
        z3.And(a == b, c == 0, a_ == a, b_ == b, c_ == 1),
        z3.And(a > b, c == 0, a_ + b == a, b_ == b, c_ == 0),
        z3.And(a < b, c == 0, b_ + a == b, a_ == a, c_ == 0),
        z3.And(c == 1, c_ == 1, a_ == a, b_ == b),
    )


@app.function
def curto(f, lim=300):
    t = " ".join(str(f).split())
    return t if len(t) <= lim else t[:lim] + " …"


@app.function
def tabela(S, nome):
    return (f"| {nome} | fórmula |\n|---|---|\n"
            + "\n".join(f"| ${nome}_{{{i}}}$ | `{curto(f)}` |" for i, f in enumerate(S)))


@app.function
def pred(texto):
    amb = {n: getattr(z3, n) for n in ("And", "Or", "Not", "Implies", "If")}
    return lambda s: eval(texto, amb, dict(s))


@app.class_definition
class TestSFOTS:
    """Testes pytest: `pytest cap3_sfots_backend.py`."""

    @staticmethod
    def sistema():
        INT = z3.IntSort()
        return SFOTS({"a": INT, "b": INT, "c": INT}, I_E, T_E,
                     lambda s: z3.Or(s["a"] <= 0, s["b"] <= 0))

    def test_valida_e_unsat(self):
        x = z3.Int("x")
        assert valida(z3.Implies(x > 1, x > 0)) and not valida(x > 0)
        assert unsat(x > 0, x < 0) and not unsat(x > 0)

    def test_elimina(self):
        x, y = z3.Ints("x y")
        f = elimina([y], z3.And(y > 0, x == y + 1))
        assert valida(f == (x > 1))

    def test_estado_e_subst(self):
        sf = self.sistema()
        y = sf.estado("_y")
        assert str(y["a"]) == "a_y" and set(sf.x) == {"a", "b", "c"}
        assert valida(sf.subst(sf.x["a"] > 0, sf.x, y) == (y["a"] > 0))

    def test_imagem(self):
        sf = self.sistema()
        x = sf.x
        R1 = imagem(sf, sf.I(x))
        assert valida(z3.Implies(R1, z3.And(x["a"] > 0, x["b"] > 0)))
        assert not unsat(R1, x["c"] == 1)                 # a = b termina num passo
        U1 = imagem(sf, sf.E(x), inversa=True)
        assert unsat(U1, sf.I(x))                         # nenhum estado inicial chega ao erro num passo

    def test_sequencia(self):
        sf = self.sistema()
        S, k = sequencia(sf, sf.I(sf.x), 2)
        assert 2 <= len(S) <= 3 and (k is None or 1 <= k <= 2)
        assert valida(S[0] == sf.I(sf.x))
        assert all(unsat(R, sf.E(sf.x)) for R in S)       # R_k ∧ E é sempre inconsistente

    def test_pred_e_formatacao(self):
        sf = self.sistema()
        assert valida(pred("And(a > 0, b > 0)")(sf.x) == z3.And(sf.x["a"] > 0, sf.x["b"] > 0))
        assert curto("a   b\n c") == "a b c"
        assert curto("x" * 400).endswith(" …") and len(curto("x" * 400)) == 302
        assert tabela([z3.BoolVal(True)], "R").startswith("| R | fórmula |")


if __name__ == "__main__":
    app.run()
