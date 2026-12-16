"""Backend de `cap4_3_chc_transformadores`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap4_3_chc_transformadores_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import z3
    x, x_ = z3.Ints("x x_")
    on, on_ = z3.Bools("on on_")
    z, zon = z3.Int("z"), z3.Bool("zon")
    X, X_, Z = [x, on], [x_, on_], [z, zon]
    T = z3.Or(z3.And(on, x > 0, x_ == x - 1, on_ == on),
              z3.And(on, x == 0, x_ == x, on_ == z3.Not(on)))


@app.function
def ren(f, de, para):
    return z3.substitute(f, *zip(de, para))


@app.function
def wp(Q):
    return z3.ForAll(X_, z3.Implies(T, ren(Q, X, X_)))


@app.function
def pre(Q):
    return z3.Exists(X_, z3.And(T, ren(Q, X, X_)))


@app.function
def sp(P):
    # ∃Z · T(Z, X) ∧ P(Z)
    return z3.Exists(Z, z3.And(ren(ren(T, X, Z), X_, X), ren(P, X, Z)))


@app.function
def post(P):
    return z3.ForAll(Z, z3.Implies(ren(ren(T, X, Z), X_, X), ren(P, X, Z)))


@app.function
def valida(f, timeout=10_000):
    s = z3.Solver()
    s.set("timeout", timeout)
    s.add(z3.Not(f))
    r = s.check()
    if r == z3.unknown:
        raise RuntimeError("unknown")
    return r == z3.unsat


@app.function
def tem_quantificadores(f):
    if z3.is_quantifier(f):
        return True
    return z3.is_app(f) and any(tem_quantificadores(c) for c in f.children())


@app.function
def sem_q(f, timeout=10_000):
    """Elimina quantificadores; a tática qe2 não pode receber fórmulas sem quantificadores (devolve True)."""
    if not tem_quantificadores(f):
        return z3.simplify(f)
    g = z3.Goal()
    g.add(f)
    t = z3.TryFor(z3.OrElse(z3.Then("qe2", "ctx-solver-simplify"), z3.Then("qe", "ctx-solver-simplify")), timeout)
    return z3.simplify(z3.Or([z3.And(*sg) for sg in t(g)]))


@app.function
def resolve(*chcs):
    s = z3.SolverFor("HORN")
    s.add(*chcs)
    return s.check(), s


@app.function
def ponto_fixo(base, passo, max_k=20):
    S = sem_q(base)
    for k in range(max_k):
        novo = sem_q(z3.Or(S, passo(S)))
        if valida(z3.Implies(novo, S)):
            return S, k
        S = novo
    raise RuntimeError("não estabilizou")


@app.function
def cfa_soma(inc=2):
    """CFA do programa da soma (corpo s := s + inc): devolve (V, V_, LOCAIS, RAMOS)."""
    n, i, s = z3.Ints("n i s")
    n_, i_, s_ = z3.Ints("n_ i_ s_")
    V, V_ = [n, i, s], [n_, i_, s_]
    ident = z3.And([b == a for a, b in zip(V, V_)])
    LOCAIS = {
        "system": z3.And(n >= 0, n_ == n, i_ == 0, s_ == 0),
        "do": ident,
        "body": z3.And(n_ == n, s_ == s + inc, i_ == i + 1),
        "stop": ident,
        "error": ident,
    }
    RAMOS = [  # (origem, destino, guarda como função do estado)
        ("system", "do", lambda st: z3.BoolVal(True)),
        ("do", "body", lambda st: st[1] < st[0]),
        ("do", "stop", lambda st: st[1] >= st[0]),
        ("body", "error", lambda st: st[2] > 2 * st[0]),
        ("body", "do", lambda st: st[2] <= 2 * st[0]),
    ]
    return V, V_, LOCAIS, RAMOS


@app.function
def POS(st):
    return st[2] == 2 * st[0]


@app.function
def sistema(tipo, inc=2):
    """Resolve o sistema de CHCs com incógnitas P_ℓ ("P") ou Q_ℓ ("Q"): devolve (resultado, modelo)."""
    V, V_, LOCAIS, RAMOS = cfa_soma(inc)
    F = {l: z3.Function(f"{tipo}_{l}", *[z3.IntSort()] * 3, z3.BoolSort()) for l in LOCAIS}
    cl = []
    if tipo == "P":
        cl.append(z3.ForAll(V, F["system"](*V)))
        for o, d, sw in RAMOS:
            cl.append(z3.ForAll(V + V_, z3.Implies(z3.And(LOCAIS[o], sw(V_), F[o](*V)), F[d](*V_))))
    else:
        cl.append(z3.ForAll(V + V_, z3.Implies(LOCAIS["system"], F["system"](*V_))))
        for o, d, sw in RAMOS:
            cl.append(z3.ForAll(V + V_, z3.Implies(z3.And(LOCAIS[d], sw(V), F[o](*V)), F[d](*V_))))
    cl.append(z3.ForAll(V, z3.Implies(z3.And(F["stop"](*V), z3.Not(POS(V))), False)))
    cl.append(z3.ForAll(V, z3.Implies(F["error"](*V), False)))
    s = z3.SolverFor("HORN")
    s.set("timeout", 20_000)
    s.add(cl)
    r = s.check()
    # os modelos do Spacer podem trazer quantificadores (∃k!…); elimina-se para os mostrar
    return r, ({l: sem_q(s.model().eval(F[l](*V))) for l in LOCAIS} if r == z3.sat else None)


@app.class_definition
class TestTransformadores:
    """Testes pytest: `pytest cap4_3_chc_transformadores_backend.py`."""

    @staticmethod
    def PQ():
        # de (x = 3, on) a transição T só leva a (x = 2, on)
        return z3.And(on, x == 3), z3.And(on, x == 2)

    def test_ren_e_valida(self):
        assert valida(ren(x > 0, [x], [x_]) == (x_ > 0))
        assert valida(z3.Implies(x > 1, x > 0)) and not valida(x > 0)

    def test_quantificadores(self):
        P, Q = self.PQ()
        assert tem_quantificadores(sp(P)) and not tem_quantificadores(P)
        f = sem_q(sp(P))
        assert not tem_quantificadores(f) and valida(f == Q)       # sp(P) é exatamente Q

    def test_conexoes_de_galois(self):
        P, Q = self.PQ()
        # P → wp(Q)  sse  sp(P) → Q
        assert valida(z3.Implies(P, wp(Q))) and valida(z3.Implies(sp(P), Q))
        fraco = on                                                  # sp(P) → on, logo P → wp(on)
        assert valida(z3.Implies(sp(P), fraco)) and valida(z3.Implies(P, wp(fraco)))
        errado = z3.And(on, x == 5)
        assert not valida(z3.Implies(P, wp(errado))) and not valida(z3.Implies(sp(P), errado))
        # pre(Q) → P  sse  Q → post(P)
        assert valida(z3.Implies(pre(Q), P)) == valida(z3.Implies(Q, post(P)))
        assert valida(z3.Implies(P, pre(Q)))

    def test_ponto_fixo(self):
        I, E = z3.And(x > 0, on), z3.And(x != 0, z3.Not(on))
        acessiveis, k = ponto_fixo(I, sp)
        assert k >= 1
        assert valida(acessiveis == z3.Or(z3.And(on, x >= 0), z3.And(z3.Not(on), x == 0)))
        assert valida(z3.Not(z3.And(acessiveis, E)))               # o sistema é seguro

    def test_resolve(self):
        R = z3.Function("R", z3.IntSort(), z3.BoolSort(), z3.BoolSort())
        r, s = resolve(z3.ForAll(X, z3.Implies(z3.And(x > 0, on), R(*X))),
                       z3.ForAll(X + X_, z3.Implies(z3.And(R(*X), T), R(*X_))),
                       z3.ForAll(X, z3.Implies(z3.And(R(*X), x != 0, z3.Not(on)), False)))
        assert r == z3.sat and s.model() is not None

    def test_cfa_soma(self):
        V, V_, LOCAIS, RAMOS = cfa_soma()
        assert len(V) == len(V_) == 3 and len(RAMOS) == 5
        assert list(LOCAIS) == ["system", "do", "body", "stop", "error"]
        assert valida(POS([z3.IntVal(3), z3.IntVal(3), z3.IntVal(6)]))

    def test_sistema(self):
        r, modelo = sistema("P")
        assert r == z3.sat and set(modelo) == {"system", "do", "body", "stop", "error"}
        # com o erro s := s + 3 o local `error` é alcançável nos dois sistemas
        assert sistema("P", inc=3) == (z3.unsat, None)
        assert sistema("Q", inc=3) == (z3.unsat, None)


if __name__ == "__main__":
    app.run()
