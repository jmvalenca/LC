"""Backend de `cap2_dip`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap2_dip_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import itertools
    import numpy as np
    from ortools.sat.python import cp_model


@app.function
def disjuncao_exemplo(exemplo, retirar=False):
    """Disjuntos (C, c0), cada um a representar C x <= c0, dos exemplos "1D" e "2D".
    Com `retirar`, tira ao 2.º disjunto a única linha de coeficientes positivos. Devolve (n, disjuntos)."""
    if exemplo.startswith("1D"):
        n = 1
        disjuntos = [
            (np.array([[1]]), np.array([2])),              # x <= 2
            (np.array([[1], [-1]]), np.array([7, -5])),    # x <= 7  ∧  -x <= -5
        ]
    else:
        n = 2
        disjuntos = [
            (np.array([[1, 1]]), np.array([3])),                           # x1+x2 <= 3
            (np.array([[1, 1], [-1, 0], [0, -1]]), np.array([10, -4, -4])),  # x1+x2 <= 10, x1 >= 4, x2 >= 4
        ]
    if retirar:
        C2, c2 = disjuntos[1]
        disjuntos[1] = (C2[1:], c2[1:])       # a 1.ª linha é a única com coeficientes positivos
    return n, disjuntos


@app.function
def fracamente_convexo(C):
    return any(np.all(linha > 0) for linha in C)


@app.function
def modelos_eta(disjuntos, n, B):
    """Modelos de η na caixa [0, B]^n, por enumeração direta."""
    return {
        x for x in itertools.product(range(B + 1), repeat=n)
        if any(all(sum(C[i, j] * x[j] for j in range(n)) <= c0[i] for i in range(len(c0)))
               for C, c0 in disjuntos)
    }


@app.function
def modelos_M(disjuntos, n, B):
    """Valores x = Σ_k x^(k) admitidos pela formulação de Balas, com x na caixa [0, B]^n."""
    mdl = cp_model.CpModel()
    m = len(disjuntos)
    xs = [[mdl.NewIntVar(0, B, f"x{k}_{j}") for j in range(n)] for k in range(m)]
    ys = [mdl.NewBoolVar(f"y{k}") for k in range(m)]
    x = [mdl.NewIntVar(0, B, f"x_{j}") for j in range(n)]
    mdl.Add(sum(ys) == 1)                                   # μ
    for k, (C, c0) in enumerate(disjuntos):                 # φ'_k
        for i in range(len(c0)):
            mdl.Add(sum(int(C[i, j]) * xs[k][j] for j in range(n)) <= int(c0[i]) * ys[k])
    for j in range(n):
        mdl.Add(x[j] == sum(xs[k][j] for k in range(m)))

    encontrados = set()

    class Recolhe(cp_model.CpSolverSolutionCallback):
        def on_solution_callback(self):
            encontrados.add(tuple(self.Value(v) for v in x))

    s = cp_model.CpSolver()
    s.parameters.enumerate_all_solutions = True
    s.Solve(mdl, Recolhe())
    return encontrados


@app.function
def mostra_pontos(S):
    S = sorted(S)
    if len(S) > 40:
        return f"{len(S)} pontos, por exemplo {S[:12]} …"
    return str(S)


@app.class_definition
class TestDIP:
    """Testes pytest: `pytest cap2_dip_backend.py`."""

    def test_convexidade_fraca(self):
        assert fracamente_convexo(np.array([[1, 1], [-1, 0]]))
        assert not fracamente_convexo(np.array([[-1, 0], [0, -1]]))
        assert not fracamente_convexo(np.array([[1, 0]]))

    def test_exemplo_1d(self):
        n, disjuntos = disjuncao_exemplo("1D")
        assert n == 1 and len(disjuntos) == 2
        eta = modelos_eta(disjuntos, n, 10)
        assert eta == {(0,), (1,), (2,), (5,), (6,), (7,)}
        assert modelos_M(disjuntos, n, 10) == eta

    def test_exemplo_2d(self):
        n, disjuntos = disjuncao_exemplo("2D")
        assert n == 2
        eta = modelos_eta(disjuntos, n, 10)
        assert (0, 3) in eta and (5, 5) in eta and (2, 2) not in eta
        assert modelos_M(disjuntos, n, 10) == eta

    def test_sem_convexidade_fraca_a_formulacao_falha(self):
        n, disjuntos = disjuncao_exemplo("1D", retirar=True)
        assert not fracamente_convexo(disjuntos[1][0])
        eta, M = modelos_eta(disjuntos, n, 10), modelos_M(disjuntos, n, 10)
        assert eta < M                            # M admite pontos a mais
        assert (3,) in M - eta

    def test_mostra_pontos(self):
        assert mostra_pontos({(1,), (0,)}) == "[(0,), (1,)]"
        assert mostra_pontos({(k,) for k in range(50)}).startswith("50 pontos")


if __name__ == "__main__":
    app.run()
