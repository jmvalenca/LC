"""Backend de `cap4_3_chc_exemplos`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap4_3_chc_exemplos_frontend.py`.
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
def aplicacoes(f):
    """Aplicações de variáveis de predicado (funções não interpretadas → Bool com argumentos) em f."""
    out, vistos = [], set()

    def go(g):
        if g in vistos:
            return
        vistos.add(g)
        if z3.is_app(g):
            d = g.decl()
            if d.kind() == z3.Z3_OP_UNINTERPRETED and d.arity() > 0 and z3.is_bool(g):
                out.append(g)
            for c in g.children():
                go(c)
        elif z3.is_quantifier(g):
            go(g.body())

    go(f)
    return out


@app.function
def classifica(chc):
    """Devolve (n, tipo, linear) para ∀υ·(corpo → cabeça)."""
    corpo_cabeca = chc.body() if z3.is_quantifier(chc) else chc
    if not z3.is_implies(corpo_cabeca):
        return None
    corpo, cabeca = corpo_cabeca.arg(0), corpo_cabeca.arg(1)
    n = len(aplicacoes(corpo))
    objetivo = z3.is_false(cabeca)
    tipo = "objetivo" if objetivo else ("facto" if n == 0 else "regra")
    return n, tipo, n <= 1


@app.function
def tabela_chcs(chcs, nomes):
    linhas = []
    for nome, c in zip(nomes, chcs):
        r = classifica(c)
        linhas.append(f"| `{nome}` | {r[0]} | {r[1]} | {'sim' if r[2] else 'não'} |" if r else f"| `{nome}` | ? | | |")
    return "| cláusula | $n$ | tipo | linear |\n|---|---|---|---|\n" + "\n".join(linhas)


@app.function
def valida(f, timeout=10_000):
    s = z3.Solver()
    s.set("timeout", timeout)
    s.add(z3.Not(f))
    return s.check() == z3.unsat


@app.function
def invariante(phi, b, T, post, xs, xs_, init_errada=False):
    """Procura um invariante para: assume phi; while b do S od; assert post."""
    Inv = z3.Function("inv", *[v.sort() for v in xs], z3.BoolSort())
    pre, pos = Inv(*xs), Inv(*xs_)
    ini = z3.And(phi, b) if init_errada else phi
    chcs = [
        z3.ForAll(xs, z3.Implies(ini, pre)),                                     # inicialização
        z3.ForAll(xs + xs_, z3.Implies(z3.And(pre, b, T), pos)),                 # preservação
        z3.ForAll(xs, z3.Implies(z3.And(pre, z3.Not(b), z3.Not(post)), z3.BoolVal(False))),  # utilidade
    ]
    s = z3.SolverFor("HORN")
    s.add(chcs)
    r = s.check()
    return r, (s.model().eval(pre) if r == z3.sat else None), chcs


@app.function
def free_vars(fml):
    """Conjunto das constantes não interpretadas de uma fórmula."""
    seen, vs = set(), set()

    def fv(f):
        if f in seen:
            return
        seen.add(f)
        if z3.is_app(f):
            if f.num_args() == 0 and f.decl().kind() == z3.Z3_OP_UNINTERPRETED:
                vs.add(f)            # constante não interpretada: x, a, ...
            for ch in f.children():  # desce sempre, mesmo em f(x)
                fv(ch)
        elif z3.is_quantifier(f):
            fv(f.body())

    fv(fml)
    return vs


@app.function
def interpolate(A, B, timeout=10_000):
    """Interpolação de Craig binária por redução a CHC."""
    As, Bs = free_vars(A), free_vars(B)
    shared = sorted(As & Bs, key=str)
    Itp = z3.Function("Itp", *([v.sort() for v in shared] + [z3.BoolSort()]))
    C = Itp(*shared)
    chc0 = z3.ForAll(list(As), z3.Implies(A, C))
    chc1 = z3.ForAll(list(Bs), z3.Implies(z3.And(C, B), z3.BoolVal(False)))
    solver = z3.SolverFor("HORN")
    solver.set("timeout", timeout)
    solver.add(chc0, chc1)
    r = solver.check()
    return r, (solver.model().eval(C) if r == z3.sat else None)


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
def interpolate_mathsat(A, B):
    """Interpolação de Craig binária pelo MathSAT (extraída da refutação de A ∧ B), em alternativa a `interpolate`.

    Devolve um par com a mesma convenção de `interpolate`: (sat, C) se existe interpolante, (unsat, None) se
    A ∧ B é satisfazível e (unknown, None) se o MathSAT não está instalado ou não conseguiu responder."""
    if not mathsat_disponivel():
        return z3.unknown, None
    with pysmt.Solver(name="z3") as ponte:
        conv = ponte.converter
        try:
            C = pysmt.binary_interpolant(conv.back(A), conv.back(B), solver_name="msat")
        except Exception:
            return z3.unknown, None
        return (z3.unsat, None) if C is None else (z3.sat, z3.simplify(conv.convert(C)))


@app.class_definition
class TestCHCExemplos:
    """Testes pytest: `pytest cap4_3_chc_exemplos_backend.py`."""

    @staticmethod
    def clausulas():
        x, y = z3.Ints("x y")
        P = z3.Function("P", z3.IntSort(), z3.BoolSort())
        return [
            z3.ForAll([x], z3.Implies(x == 0, P(x))),                           # facto
            z3.ForAll([x], z3.Implies(z3.And(P(x), x < 5), P(x + 1))),          # regra linear
            z3.ForAll([x, y], z3.Implies(z3.And(P(x), P(y)), P(x + y))),        # regra não linear
            z3.ForAll([x], z3.Implies(z3.And(P(x), x < 0), z3.BoolVal(False))),  # objetivo
        ]

    def test_aplicacoes(self):
        chcs = self.clausulas()
        assert [len(aplicacoes(c)) for c in chcs] == [1, 2, 3, 1]

    def test_classifica(self):
        chcs = self.clausulas()
        assert [classifica(c) for c in chcs] == [
            (0, "facto", True), (1, "regra", True), (2, "regra", False), (1, "objetivo", True)]
        assert classifica(z3.Int("x") > 0) is None

    def test_tabela(self):
        txt = tabela_chcs(self.clausulas(), ["f", "r1", "r2", "o"])
        assert txt.startswith("| cláusula | $n$ | tipo | linear |") and "| `r2` | 2 | regra | não |" in txt

    def test_valida(self):
        x = z3.Int("x")
        assert valida(z3.Implies(x > 1, x > 0)) and not valida(x > 0)

    def test_invariante_de_ciclo(self):
        x, x_ = z3.Ints("x x_")
        phi, b, T = x == 0, x < 10, x_ == x + 1
        r, inv, chcs = invariante(phi, b, T, x == 10, [x], [x_])
        assert r == z3.sat and len(chcs) == 3
        assert valida(z3.Implies(phi, inv))                                   # inicialização
        assert valida(z3.Implies(z3.And(inv, z3.Not(b)), x == 10))            # utilidade
        r, inv, _ = invariante(phi, b, T, x == 11, [x], [x_])
        assert r == z3.unsat and inv is None

    def test_interpolacao(self):
        x, y, z = z3.Ints("x y z")
        A, B = z3.And(x > 0, y == x + 1), z3.And(y < 0, z == y)
        r, C = interpolate(A, B)
        assert r == z3.sat
        assert {str(v) for v in free_vars(C)} <= {"y"}
        assert valida(z3.Implies(A, C)) and valida(z3.Not(z3.And(C, B)))
        r, C = interpolate(y > 0, y > 1)                                      # A ∧ B é sat
        assert r == z3.unsat and C is None

    def test_interpolacao_com_mathsat(self):
        x, y, z = z3.Ints("x y z")
        A, B = z3.And(x > 0, y == x + 1), z3.And(y < 0, z == y)
        assert mathsat_disponivel() in (True, False)
        r, C = interpolate_mathsat(A, B)
        if not mathsat_disponivel():
            assert (r, C) == (z3.unknown, None)        # sem MathSAT a alternativa não responde
            return
        assert r == z3.sat
        assert {str(v) for v in free_vars(C)} <= {"y"}
        assert valida(z3.Implies(A, C)) and valida(z3.Not(z3.And(C, B)))
        assert interpolate_mathsat(y > 0, y > 1) == (z3.unsat, None)


if __name__ == "__main__":
    app.run()
