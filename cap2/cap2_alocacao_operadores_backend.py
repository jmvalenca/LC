"""Backend de `cap2_alocacao_operadores`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap2_alocacao_operadores_frontend.py`.
"""

import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")

with app.setup:
    import pytest
    import numpy as np
    from ortools.linear_solver import pywraplp
    ESTADO = {
        pywraplp.Solver.OPTIMAL: "ótimo",
        pywraplp.Solver.FEASIBLE: "admissível",
        pywraplp.Solver.INFEASIBLE: "inadmissível",
        pywraplp.Solver.UNBOUNDED: "ilimitado",
        pywraplp.Solver.ABNORMAL: "anormal",
        pywraplp.Solver.NOT_SOLVED: "não resolvido",
    }


@app.function
def gera_dados(rng, N, M, densidade, tmax, mmax, pesos_aleatorios=False):
    """Instância aleatória do problema, como dicionário com as chaves
    H (habilitação N×M), t (mínimos por máquina), m (máximos por operador),
    r (rendimentos), c (custos) e custoX (custo de cada alocação, só na variante base)."""
    H = (rng.random((N, M)) < densidade).astype(int)
    t = rng.integers(1, tmax + 1, size=M)
    m = rng.integers(1, mmax + 1, size=N)
    # garante que cada máquina tem, pelo menos, t_j operadores habilitados
    for j in range(M):
        falta = t[j] - H[:, j].sum()
        if falta > 0:
            livres = np.flatnonzero(H[:, j] == 0)
            H[rng.choice(livres, size=min(falta, len(livres)), replace=False), j] = 1
    if pesos_aleatorios:
        r = rng.integers(1, 6, size=M)
        c = rng.integers(1, 4, size=N)
    else:
        r = np.ones(M, dtype=int)
        c = np.ones(N, dtype=int)
    custoX = rng.integers(1, 10, size=(N, M))  # custo de cada alocação, só na variante base
    return dict(H=H, t=t, m=m, r=r, c=c, custoX=custoX)


@app.function
def resolve(dados, variante, relaxar=False, agregado=False, custos=None):
    """Constrói e resolve uma variante do modelo.

    dados    : dicionário devolvido por `gera_dados` (H, t, m, r, c, custoX)

    variante : 'base' | 'rendimento' | 'custo' | 'combinado'
    relaxar  : True → variáveis reais em [0,1] (LP, GLOP); False → binárias (IP, SCIP)
    agregado : True → substitui X_ij ≤ Y_j por  Σ_i X_ij ≤ (Σ_i H_ij)·Y_j
    custos   : matriz N×M de custos das alocações (só na variante base)
    """
    H, t, m, r, c, custoX = (dados[k] for k in ("H", "t", "m", "r", "c", "custoX"))
    N, M = H.shape
    s = pywraplp.Solver.CreateSolver("GLOP" if relaxar else "SCIP")
    var = (lambda nome: s.NumVar(0, 1, nome)) if relaxar else (lambda nome: s.IntVar(0, 1, nome))

    X = {(i, j): var(f"X_{i}_{j}") for i in range(N) for j in range(M)}
    usaY = variante in ("rendimento", "combinado")
    usaZ = variante in ("custo", "combinado")
    Y = {j: var(f"Y_{j}") for j in range(M)} if usaY else {}
    Z = {i: var(f"Z_{i}") for i in range(N)} if usaZ else {}

    # habilitação: X_ij ≤ H_ij
    for i in range(N):
        for j in range(M):
            s.Add(X[i, j] <= int(H[i, j]))

    # obrigações (eventualmente controladas por Y_j)
    for j in range(M):
        col = s.Sum([X[i, j] for i in range(N)])
        s.Add(col >= int(t[j]) * Y[j] if usaY else col >= int(t[j]))

    # máquinas inativas não têm operadores
    if usaY:
        for j in range(M):
            if agregado:
                s.Add(s.Sum([X[i, j] for i in range(N)]) <= int(H[:, j].sum()) * Y[j])
            else:
                for i in range(N):
                    s.Add(X[i, j] <= Y[j])

    # limitações (eventualmente controladas por Z_i)
    for i in range(N):
        lin = s.Sum([X[i, j] for j in range(M)])
        s.Add(lin <= int(m[i]) * Z[i] if usaZ else lin <= int(m[i]))

    rend = s.Sum([int(r[j]) * Y[j] for j in range(M)]) if usaY else 0
    cust = s.Sum([int(c[i]) * Z[i] for i in range(N)]) if usaZ else 0
    if variante == "base":
        C = custoX if custos is None else custos
        s.Minimize(s.Sum([float(C[i, j]) * X[i, j] for i in range(N) for j in range(M)]))
    elif variante == "rendimento":
        s.Maximize(rend)
    elif variante == "custo":
        s.Minimize(cust)
    else:
        s.Maximize(rend - cust)

    st = s.Solve()
    ok = st in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE)
    Xv = np.array([[X[i, j].solution_value() for j in range(M)] for i in range(N)]) if ok else None
    Yv = np.array([Y[j].solution_value() for j in range(M)]) if ok and usaY else None
    Zv = np.array([Z[i].solution_value() for i in range(N)]) if ok and usaZ else None
    vals = [v.solution_value() for v in s.variables()] if ok else []
    return dict(
        variante=variante, relaxado=relaxar, agregado=agregado,
        estado=ESTADO.get(st, str(st)),
        objetivo=s.Objective().Value() if ok else None,
        X=Xv, Y=Yv, Z=Zv,
        # distância máxima de uma variável ao inteiro mais próximo
        frac=max((abs(v - round(v)) for v in vals), default=None),
        n_var=s.NumVariables(), n_restr=s.NumConstraints(),
        ms=s.wall_time(),
    )


@app.function
def resumo(d):
    X = d["X"]
    return {
        "variante": d["variante"] + (" (LP)" if d["relaxado"] else "") + (" agregada" if d["agregado"] else ""),
        "estado": d["estado"],
        "objetivo": None if d["objetivo"] is None else round(d["objetivo"], 4),
        "máquinas ativas": None if X is None else int((X.sum(axis=0) > 1e-9).sum()),
        "operadores ativos": None if X is None else int((X.sum(axis=1) > 1e-9).sum()),
        "alocações Σ X": None if X is None else round(float(X.sum()), 4),
        "máx. fracionalidade": None if d["frac"] is None else round(d["frac"], 4),
        "variáveis": d["n_var"],
        "restrições": d["n_restr"],
        "tempo (ms)": d["ms"],
    }


@app.function
def admissivel(X, H, t, m):
    """A alocação X cumpre as obrigações, as limitações e a habilitação?"""
    return bool((X.sum(axis=0) >= t).all() and (X.sum(axis=1) <= m).all() and (X <= H).all())


@app.class_definition
class TestAlocacaoOperadores:
    """Testes pytest: `pytest cap2_alocacao_operadores_backend.py`."""

    @staticmethod
    def dados():
        # 3 operadores, 2 máquinas, todos habilitados; cada máquina pede 1 operador e cada operador faz 1 máquina
        return dict(H=np.ones((3, 2), dtype=int), t=np.array([1, 1]), m=np.array([1, 1, 1]),
                    r=np.ones(2, dtype=int), c=np.ones(3, dtype=int), custoX=np.ones((3, 2), dtype=int))

    def test_gera_dados(self):
        d = gera_dados(np.random.default_rng(1), 8, 6, 0.5, 2, 3)
        assert d["H"].shape == (8, 6) and d["custoX"].shape == (8, 6)
        assert len(d["t"]) == len(d["r"]) == 6 and len(d["m"]) == len(d["c"]) == 8
        # cada máquina tem, pelo menos, t_j operadores habilitados
        assert (d["H"].sum(axis=0) >= d["t"]).all()

    def test_variantes_inteiras(self):
        d = self.dados()
        esperado = {"base": 2, "rendimento": 2, "custo": 2, "combinado": 0}
        for variante, valor in esperado.items():
            sol = resolve(d, variante)
            assert sol["estado"] == "ótimo"
            assert sol["objetivo"] == pytest.approx(valor)
        X = np.rint(resolve(d, "base")["X"]).astype(int)
        assert admissivel(X, d["H"], d["t"], d["m"])

    def test_relaxacao_da_base_e_inteira(self):
        sol = resolve(self.dados(), "base", relaxar=True)
        assert sol["estado"] == "ótimo" and sol["relaxado"]
        assert sol["frac"] == pytest.approx(0, abs=1e-7)
        assert sol["objetivo"] == pytest.approx(2)

    def test_base_inadmissivel(self):
        d = self.dados()
        d["t"] = np.array([2, 2])                 # procura 4 > capacidade 3
        assert resolve(d, "base")["estado"] == "inadmissível"
        # a variante rendimento continua a responder: só uma máquina pode operar
        assert resolve(d, "rendimento")["objetivo"] == pytest.approx(1)

    def test_admissivel(self):
        d = self.dados()
        X = np.array([[1, 0], [0, 1], [0, 0]])
        assert admissivel(X, d["H"], d["t"], d["m"])
        assert not admissivel(np.zeros((3, 2), dtype=int), d["H"], d["t"], d["m"])
        assert not admissivel(np.array([[1, 1], [0, 0], [0, 0]]), d["H"], d["t"], d["m"])

    def test_resumo(self):
        linha = resumo(resolve(self.dados(), "base"))
        assert linha["variante"] == "base" and linha["estado"] == "ótimo"
        assert linha["máquinas ativas"] == 2 and linha["operadores ativos"] == 2


if __name__ == "__main__":
    app.run()
