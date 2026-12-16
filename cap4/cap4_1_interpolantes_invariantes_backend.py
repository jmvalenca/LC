"""Backend de `cap4_1_interpolantes_invariantes`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap4_1_interpolantes_invariantes_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import pytest
    import z3
    try:                                # o PySMT (e, através dele, o MathSAT) é opcional
        import pysmt.shortcuts as pysmt
    except Exception:
        pysmt = None


@app.function
def free_vars(fml):
    """Conjunto das constantes não interpretadas (variáveis livres) de uma fórmula Z3."""
    seen, vs = set(), set()

    def fv(f):
        if f in seen:
            return
        seen.add(f)
        if z3.is_app(f):
            if f.num_args() == 0 and f.decl().kind() == z3.Z3_OP_UNINTERPRETED:
                vs.add(f)
            for ch in f.children():
                fv(ch)
        elif z3.is_quantifier(f):
            fv(f.body())

    fv(fml)
    return vs


@app.function
def tem_quantificadores(f):
    if z3.is_quantifier(f):
        return True
    return z3.is_app(f) and any(tem_quantificadores(ch) for ch in f.children())


@app.function
def sem_quantificadores(f, timeout=10_000):
    """Elimina os quantificadores de f (táticas qe2/qe), simplificando o resultado."""
    if not tem_quantificadores(f):
        return z3.simplify(f)       # atenção: a tática qe2 devolve [] (True!) para fórmulas sem quantificadores
    g = z3.Goal()
    g.add(f)
    t = z3.TryFor(z3.OrElse(z3.Then("qe2", "ctx-solver-simplify"),
                            z3.Then("qe", "ctx-solver-simplify")), timeout)
    return z3.simplify(z3.Or([z3.And(*sg) for sg in t(g)]))


@app.function
def existe(vs, f):
    """∃ vs · f, já sem quantificadores."""
    return sem_quantificadores(z3.Exists(list(vs), f)) if vs else z3.simplify(f)


@app.function
def unsat(*fs, timeout=10_000):
    s = z3.Solver()
    s.set("timeout", timeout)
    s.add(*fs)
    r = s.check()
    if r == z3.unknown:
        raise RuntimeError("o solver respondeu 'unknown'")
    return r == z3.unsat


@app.function
def itp_forte(A, B):
    comuns = free_vars(A) & free_vars(B)
    return existe(free_vars(A) - comuns, A)


@app.function
def itp_fraco(A, B):
    comuns = free_vars(A) & free_vars(B)
    return z3.simplify(z3.Not(existe(free_vars(B) - comuns, B)))


@app.function
def itp_spacer(A, B, timeout=10_000):
    """Interpolação binária por redução a CHC (Exemplo C da 3ª parte)."""
    As, Bs = free_vars(A), free_vars(B)
    comuns = sorted(As & Bs, key=str)
    Itp = z3.Function("Itp", *([v.sort() for v in comuns] + [z3.BoolSort()]))
    C = Itp(*comuns)
    s = z3.SolverFor("HORN")
    s.set("timeout", timeout)
    s.add(z3.ForAll(list(As), z3.Implies(A, C)),
          z3.ForAll(list(Bs), z3.Implies(z3.And(C, B), z3.BoolVal(False))))
    r = s.check()
    if r != z3.sat:
        raise RuntimeError(f"o Spacer respondeu {r}")
    C = s.model().eval(C)
    # o modelo pode trazer quantificadores (∃k · …); elimina-se para simplificar os testes seguintes
    return sem_quantificadores(C) if "Exists" in str(C) or "ForAll" in str(C) else C


@app.function
def mathsat_disponivel():
    """Esta máquina tem o MathSAT instalado e acessível através do PySMT?
    (Instala-se com `pip install pysmt` seguido de `pysmt-install --msat`.)"""
    if pysmt is None:
        return False
    try:
        return "msat" in pysmt.get_env().factory.all_solvers()
    except Exception:
        return False


@app.function
def itp_mathsat(A, B):
    """Interpolante de Craig calculado pelo MathSAT, que o extrai da prova por refutação de A ∧ B.
    É a alternativa ao cálculo via CHC's de `itp_spacer`; só funciona se `mathsat_disponivel()`.

    As fórmulas Z3 são convertidas para o PySMT (e o resultado de volta) pelo conversor do solver z3 do PySMT."""
    if not mathsat_disponivel():
        raise RuntimeError("o MathSAT não está instalado nesta máquina")
    with pysmt.Solver(name="z3") as ponte:
        conv = ponte.converter
        try:
            C = pysmt.binary_interpolant(conv.back(A), conv.back(B), solver_name="msat")
        except Exception as e:
            raise RuntimeError(f"o MathSAT não calculou o interpolante: {e}")
        if C is None:
            raise RuntimeError("A ∧ B é satisfazível: não existe interpolante")
        return z3.simplify(conv.convert(C))


@app.function
def verifica_itp(A, B, C):
    """Verifica as três condições definidoras de interpolante."""
    return {
        "só variáveis comuns": free_vars(C) <= (free_vars(A) & free_vars(B)),
        "A → C": unsat(A, z3.Not(C)),
        "C ∧ B unsat": unsat(C, B),
    }


@app.class_definition
class SFOTS:
    def __init__(self, X, I, T, E):
        self.X, self.I, self.T, self.E = X, I, T, E
        self._c = {}

    def clone(self, p, i):
        if (p, i) not in self._c:
            self._c[(p, i)] = {v: z3.Const(f"{p}{i}.{v}", s) for v, s in self.X.items()}
        return self._c[(p, i)]

    def R(self, n):
        X = [self.clone("X", i) for i in range(n + 1)]
        return z3.And([self.I(X[0])] + [self.T(X[i], X[i + 1]) for i in range(n)])

    def U(self, m):
        Y = [self.clone("Y", j) for j in range(m + 1)]
        return z3.And([self.E(Y[0])] + [self.T(Y[j + 1], Y[j]) for j in range(m)])


@app.function
def subst(f, de, para):
    return z3.substitute(f, *[(de[v], para[v]) for v in de])


@app.function
def iguais(s, t):
    return z3.And([s[v] == t[v] for v in s])


@app.class_definition
class TestInterpolantes:
    """Testes pytest: `pytest cap4_1_interpolantes_invariantes_backend.py`."""

    @staticmethod
    def par():
        x, y, z = z3.Ints("x y z")
        return z3.And(x > 0, y == x + 1), z3.And(y < 0, z == y), y      # A, B, variável comum

    def test_free_vars_e_quantificadores(self):
        A, B, y = self.par()
        assert {str(v) for v in free_vars(A)} == {"x", "y"}
        assert {str(v) for v in free_vars(A) & free_vars(B)} == {"y"}
        x = z3.Int("x")
        assert tem_quantificadores(z3.Exists([x], A)) and not tem_quantificadores(A)
        assert {str(v) for v in free_vars(z3.Exists([x], A))} == {"y"}

    def test_eliminacao_de_quantificadores(self):
        A, _, y = self.par()
        x = z3.Int("x")
        f = sem_quantificadores(z3.Exists([x], A))
        assert not tem_quantificadores(f) and unsat(f != (y > 1))
        assert unsat(existe([x], A) != (y > 1))
        assert unsat(existe([], A) != A)

    def test_unsat(self):
        x = z3.Int("x")
        assert unsat(x > 0, x < 0) and not unsat(x > 0)

    def test_os_tres_interpolantes(self):
        A, B, y = self.par()
        forte, fraco, spacer = itp_forte(A, B), itp_fraco(A, B), itp_spacer(A, B)
        for C in (forte, fraco, spacer):
            assert all(verifica_itp(A, B, C).values())
        assert unsat(forte != (y > 1)) and unsat(fraco != (y >= 0))
        assert unsat(forte, z3.Not(spacer)) and unsat(spacer, z3.Not(fraco))   # forte → C → fraco

    def test_verifica_itp_rejeita(self):
        A, B, y = self.par()
        r = verifica_itp(A, B, y > 5)
        assert r["só variáveis comuns"] and not r["A → C"] and r["C ∧ B unsat"]

    def test_sfots(self):
        INT = z3.IntSort()
        sf = SFOTS({"x": INT}, lambda s: s["x"] == 0, lambda s, t: t["x"] == s["x"] + 2, lambda s: s["x"] == 7)
        X2, Y0, Y1 = sf.clone("X", 2), sf.clone("Y", 0), sf.clone("Y", 1)
        assert sf.clone("X", 2) is X2 and str(X2["x"]) == "X2.x"
        assert unsat(sf.R(2), X2["x"] != 4)
        assert unsat(sf.U(1), Y1["x"] != 5)
        assert unsat(sf.R(2), iguais(X2, Y0), sf.U(0))
        assert unsat(subst(X2["x"] > 0, X2, Y0) != (Y0["x"] > 0))

    def test_mathsat(self):
        x, y, z = z3.Ints("x y z")
        A, B = z3.And(x > 0, y == x + 1), z3.And(y < 0, z == y)
        assert mathsat_disponivel() in (True, False)
        if not mathsat_disponivel():
            with pytest.raises(RuntimeError):          # sem MathSAT a opção recusa-se, não devolve lixo
                itp_mathsat(A, B)
            return
        C = itp_mathsat(A, B)
        assert {str(v) for v in free_vars(C)} <= {"y"}
        assert unsat(A, z3.Not(C)) and unsat(C, B)
        with pytest.raises(RuntimeError):              # A ∧ B satisfazível: não há interpolante
            itp_mathsat(x > 0, x < 5)


if __name__ == "__main__":
    app.run()
