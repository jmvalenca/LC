"""Backend de `chc_multiplicacao_overflow_a_priori`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `chc_multiplicacao_overflow_a_priori_frontend.py`.
"""

import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")

with app.setup:
    import z3
    import time
    L = 2**16 - 1
    NAMES = ["a", "b", "x", "y", "z"]
    LOCS = ["system", "do", "even", "odd", "stop", "error"]
    EDGES = [("system", "do"), ("do", "even"), ("do", "odd"),
             ("even", "do"), ("odd", "do"),
             ("do", "stop"), ("do", "error")]


@app.function
def cfa(restringir=False):
    """CFA da multiplicação com teste de overflow a priori: variáveis, T_ℓ, sw_{ℓ,ℓ'} e φ."""
    X = {n: z3.Int(n) for n in NAMES}
    Xp = {n: z3.Int(n + "'") for n in NAMES}

    def same(*vs):
        return z3.And([Xp[v] == X[v] for v in vs])

    T = {
        "system": same("x", "y", "z"),          # havoc(a,b)
        "do": same(*NAMES),
        "stop": same(*NAMES),
        "error": same(*NAMES),
        "even": z3.And(Xp["x"] == 2 * X["x"], Xp["y"] == X["y"] / 2, same("z", "a", "b")),
        "odd": z3.And(Xp["x"] == X["x"], Xp["y"] == X["y"] - 1,
                      Xp["z"] == X["x"] + X["z"], same("a", "b")),
    }

    def sw(e, S):
        """guarda do ramo e, avaliada no vetor de variáveis S"""
        even = S["y"] % 2 == 0
        ovf_even = 2 * S["x"] > L            # o passo even daria x' = 2x > L
        ovf_odd = S["x"] + S["z"] > L        # o passo odd daria z' = x + z > L
        init = [S["x"] == S["a"], S["y"] == S["b"], S["z"] == 0,
                S["a"] >= 0, S["a"] <= L, S["b"] >= 0, S["b"] <= L]  # positivos representáveis
        if restringir:
            init += [S["a"] * S["b"] <= L]
        g = {
            ("system", "do"): z3.And(init),
            ("do", "even"): z3.And(S["y"] != 0, even, z3.Not(ovf_even)),
            ("do", "odd"): z3.And(S["y"] != 0, z3.Not(even), z3.Not(ovf_odd)),
            ("do", "error"): z3.And(S["y"] != 0, z3.Or(z3.And(even, ovf_even),
                                                       z3.And(z3.Not(even), ovf_odd))),
            ("even", "do"): z3.BoolVal(True),
            ("odd", "do"): z3.BoolVal(True),
            ("do", "stop"): S["y"] == 0,
        }
        return g[e]

    def phi(S):
        return S["z"] == S["a"] * S["b"]

    return dict(X=X, Xp=Xp, T=T, sw=sw, phi=phi)


@app.function
def chc_system(M, abordagem):
    """Lista de CHC's (sem quantificadores; variáveis X, X' universais)."""
    X, Xp, T, sw, phi = M["X"], M["Xp"], M["T"], M["sw"], M["phi"]
    V = [X[n] for n in NAMES]
    Vp = [Xp[n] for n in NAMES]
    I = z3.IntSort()
    pre = abordagem == "pre"
    R = {l: z3.Function(("P_" if pre else "Q_") + l, *[I] * 5, z3.BoolSort()) for l in LOCS}
    clauses, nomes = [], []
    for (l, m) in EDGES:
        if pre:   # T_ℓ(X,X') ∧ sw_{ℓ,ℓ'}(X') ∧ P_ℓ(X) → P_ℓ'(X')
            clauses.append(z3.Implies(z3.And(T[l], sw((l, m), Xp), R[l](*V)), R[m](*Vp)))
        else:     # T_ℓ(X,X') ∧ sw_{ℓ',ℓ}(X) ∧ Q_ℓ'(X) → Q_ℓ(X')   (ℓ' = l, ℓ = m)
            clauses.append(z3.Implies(z3.And(T[m], sw((l, m), X), R[l](*V)), R[m](*Vp)))
        nomes.append(f"ramo ({l},{m})")
    if pre:
        clauses.append(R["system"](*V))                                  # True → P_system(X)
    else:
        clauses.append(z3.Implies(T["system"], R["system"](*Vp)))        # T_system → Q_system(X')
    clauses.append(z3.Implies(z3.And(z3.Not(phi(X)), R["stop"](*V)), False))
    clauses.append(z3.Implies(R["error"](*V), False))
    nomes += ["system", "stop: ¬φ ∧ · → False", "error: · → False"]
    return R, clauses, V + Vp, nomes


@app.function
def modelo_candidato(M, abordagem):
    """Interpretação explícita das variáveis de predicado (só para o caso com restrição)."""
    a, b, x, y, z = [M["X"][n] for n in NAMES]
    base = z3.And(a >= 0, b >= 0, a * b <= L, x >= 0, y >= 0, z >= 0, z + x * y == a * b)
    T, F = z3.BoolVal(True), z3.BoolVal(False)
    if abordagem == "pre":   # P_ℓ: estados à entrada de ℓ
        return {"system": T, "do": base,
                "even": z3.And(base, y != 0, y % 2 == 0, 2 * x <= L),
                "odd": z3.And(base, y % 2 == 1, x + z <= L),
                "stop": z3.And(base, y == 0), "error": F}
    else:                    # Q_ℓ: estados à saída de ℓ
        return {"system": T, "do": base,
                "even": z3.And(base, y >= 1),
                "odd": base,
                "stop": z3.And(base, y == 0), "error": F}


@app.function
def resolve(M, abordagem, timeout_ms=5_000, sementes=range(12)):
    """Spacer (SolverFor('HORN')). O Spacer pode devolver 'unknown' consoante a semente
    aleatória (por causa da multiplicação não-linear em φ); tenta-se várias sementes."""
    R, clauses, allv, _ = chc_system(M, abordagem)
    t0 = time.time()
    r = None
    for seed in sementes:
        s = z3.SolverFor("HORN")
        s.set("timeout", timeout_ms)
        s.set("random_seed", seed)
        for c in clauses:
            s.add(z3.ForAll(allv, c))
        r = s.check()
        if r != z3.unknown:
            break
    return dict(res=str(r), model=s.model() if r == z3.sat else None, R=R,
                tempo=time.time() - t0, semente=seed)


@app.function
def verifica_modelo(M, abordagem):
    """Substitui as variáveis de predicado pelo modelo candidato e prova cada CHC."""
    R, clauses, allv, nomes = chc_system(M, abordagem)
    C = modelo_candidato(M, abordagem)
    V = [M["X"][n] for n in NAMES]
    subs = [(R[l], z3.substitute(C[l], *[(V[i], z3.Var(i, z3.IntSort())) for i in range(5)]))
            for l in LOCS]
    linhas = []
    for nome, c in zip(nomes, clauses):
        s = z3.Solver()
        s.set("timeout", 30_000)
        s.add(z3.Not(z3.substitute_funs(c, *subs)))
        t0 = time.time()
        r = s.check()
        linhas.append({"CHC": nome, "válida": r == z3.unsat,
                       "z3": str(r), "tempo (s)": round(time.time() - t0, 3)})
    return linhas, C


@app.function
def contraexemplo(M, max_passos=40):
    """BMC sobre o CFA: procura uma execução que chegue a `error`, ou a `stop` com ¬φ.
    A execução é a mesma qualquer que seja a abordagem (pré ou pós-condições)."""
    locs = list(LOCS)
    cod = {l: i for i, l in enumerate(locs)}

    def sub(f, A, B):
        return z3.substitute(f, *[(M["X"][n], A[n]) for n in NAMES],
                             *[(M["Xp"][n], B[n]) for n in NAMES])

    St = [{n: z3.Int(f"{n}_0") for n in NAMES}]
    pc = [z3.Int("pc_0")]
    s = z3.Solver()
    s.add(pc[0] == cod["system"])
    for d in range(1, max_passos + 1):
        St.append({n: z3.Int(f"{n}_{d}") for n in NAMES})
        pc.append(z3.Int(f"pc_{d}"))
        s.add(z3.Or([z3.And(pc[d - 1] == cod[l], pc[d] == cod[m],
                            sub(M["T"][l], St[d - 1], St[d]),
                            sub(M["sw"]((l, m), M["Xp"]), St[d - 1], St[d]))
                     for (l, m) in EDGES]))
        mau = z3.Or(pc[d] == cod["error"],
                    z3.And(pc[d] == cod["stop"], z3.Not(sub(M["phi"](M["X"]), St[d], St[d]))))
        s.push()
        s.add(mau)
        if s.check() == z3.sat:
            mdl = s.model()
            estados = [{"local": locs[mdl.eval(pc[i]).as_long()],
                        **{n: mdl.eval(St[i][n], model_completion=True).as_long() for n in NAMES}}
                       for i in range(d + 1)]
            return dict(path=[e["local"] for e in estados], estados=estados)
        s.pop()
    return None


@app.class_definition
class TestMultiplicacaoOverflow:
    """Testes pytest: `pytest chc_multiplicacao_overflow_a_priori_backend.py`."""

    def test_cfa(self):
        M = cfa()
        assert set(M) == {"X", "Xp", "T", "sw", "phi"}
        assert list(M["X"]) == NAMES and set(M["T"]) == set(LOCS)
        assert all(z3.is_bool(M["sw"](e, M["X"])) for e in EDGES)
        assert str(M["phi"](M["X"])) == "z == a*b"

    def test_chc_system(self):
        for abordagem in ("pre", "pos"):
            R, clauses, variaveis, nomes = chc_system(cfa(True), abordagem)
            assert set(R) == set(LOCS) and len(variaveis) == 10
            assert len(clauses) == len(nomes) == len(EDGES) + 3
        assert nomes[-3:] == ["system", "stop: ¬φ ∧ · → False", "error: · → False"]

    def test_sem_restricao_ha_contraexemplo(self):
        ce = contraexemplo(cfa(restringir=False))
        assert ce["path"][0] == "system" and ce["path"][-1] == "error"
        e0 = ce["estados"][1]
        assert 0 <= e0["a"] <= L and 0 <= e0["b"] <= L and e0["a"] * e0["b"] > L

    def test_modelo_candidato(self):
        M = cfa(restringir=True)
        assert list(modelo_candidato(M, "pre")) == LOCS and list(modelo_candidato(M, "pos")) == LOCS
        linhas, _ = verifica_modelo(M, "pre")
        assert len(linhas) == len(EDGES) + 3
        assert all(l["válida"] for l in linhas)            # as 10 CHCs são válidas com o modelo candidato


if __name__ == "__main__":
    app.run()
