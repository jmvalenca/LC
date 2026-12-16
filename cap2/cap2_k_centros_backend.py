"""Backend de `cap2_k_centros`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap2_k_centros_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import itertools
    import numpy as np
    from ortools.sat.python import cp_model


@app.function
def dataset_bits(rng, M, n):
    """Dataset aleatório: M palavras de n bits (matriz M×n de 0/1)."""
    return rng.integers(0, 2, size=(M, n))


@app.function
def hamming(u, v):
    return int(np.sum(u != v))


@app.function
def abordagem_1(E, K):
    """Centros livres em B_n; restrição big-M linear; minimiza t."""
    M, n = E.shape
    mdl = cp_model.CpModel()
    A = [[mdl.NewBoolVar(f"A{k}_{i}") for i in range(n)] for k in range(K)]
    X = [[mdl.NewBoolVar(f"X{k}_{j}") for j in range(M)] for k in range(K)]
    t = mdl.NewIntVar(0, n, "t")
    for j in range(M):                                            # (a)
        mdl.Add(sum(X[k][j] for k in range(K)) == 1)
    for k in range(K):                                            # (b) com big-M
        for j in range(M):
            dist = sum(A[k][i] if E[j, i] == 0 else 1 - A[k][i] for i in range(n))
            mdl.Add(dist <= t + n * (1 - X[k][j]))
    mdl.Minimize(t)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = 30
    st = s.Solve(mdl)
    centros = [[s.Value(A[k][i]) for i in range(n)] for k in range(K)]
    return int(s.Value(t)), centros, s.StatusName(st)


@app.function
def candidatos(E, tipo):
    """Candidatos a centro: as experiências distintas ("E") ou todas as 2^n palavras ("Bn")."""
    n = E.shape[1]
    if tipo == "E":
        return np.unique(E, axis=0)
    return np.array(list(itertools.product([0, 1], repeat=n)))


@app.function
def matriz_D(C, E):
    M = len(E)
    return [[hamming(C[i], E[j]) for j in range(M)] for i in range(len(C))]


@app.function
def estrategia_i(C, E, K):
    """k fixo, minimizar t (programação linear inteira)."""
    M, n = E.shape
    D = matriz_D(C, E)
    N = len(C)
    mdl = cp_model.CpModel()
    A = [mdl.NewBoolVar(f"A{i}") for i in range(N)]
    X = [[mdl.NewBoolVar(f"X{i}_{j}") for j in range(M)] for i in range(N)]
    t = mdl.NewIntVar(0, n, "t")
    mdl.Add(sum(A) == K)
    for j in range(M):
        mdl.Add(sum(X[i][j] for i in range(N)) == 1)
        mdl.Add(sum(D[i][j] * X[i][j] for i in range(N)) <= t)
        for i in range(N):
            mdl.Add(X[i][j] <= A[i])
    mdl.Minimize(t)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = 30
    st = s.Solve(mdl)
    return int(s.Value(t)), s.StatusName(st)


@app.function
def estrategia_ii(C, E, t):
    """t fixo, minimizar k: Set Cover."""
    M = len(E)
    D = matriz_D(C, E)
    N = len(C)
    mdl = cp_model.CpModel()
    A = [mdl.NewBoolVar(f"A{i}") for i in range(N)]
    for j in range(M):
        mdl.Add(sum(A[i] for i in range(N) if D[i][j] <= t) >= 1)
    mdl.Minimize(sum(A))
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = 30
    st = s.Solve(mdl)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None, s.StatusName(st)
    return int(s.ObjectiveValue()), s.StatusName(st)


@app.class_definition
class TestKCentros:
    """Testes pytest: `pytest cap2_k_centros_backend.py`."""

    @staticmethod
    def dados():
        # dois grupos: {000, 001} e {111, 110}
        return np.array([[0, 0, 0], [0, 0, 1], [1, 1, 1], [1, 1, 0]])

    def test_dataset_e_hamming(self):
        E = dataset_bits(np.random.default_rng(1), 12, 6)
        assert E.shape == (12, 6) and set(np.unique(E)) <= {0, 1}
        assert hamming(np.array([0, 1, 1]), np.array([1, 1, 0])) == 2

    def test_candidatos_e_matriz_D(self):
        E = self.dados()
        assert len(candidatos(E, "Bn")) == 8
        C = candidatos(E, "E")
        assert len(C) == 4
        D = matriz_D(C, E)
        assert len(D) == 4 and len(D[0]) == 4
        assert sorted(min(linha) for linha in D) == [0, 0, 0, 0]

    def test_as_duas_abordagens_coincidem(self):
        E = self.dados()
        t1, centros, estado = abordagem_1(E, 2)
        assert estado == "OPTIMAL" and t1 == 1 and len(centros) == 2
        assert estrategia_i(candidatos(E, "Bn"), E, 2) == (1, "OPTIMAL")
        assert estrategia_i(candidatos(E, "E"), E, 2)[0] == 1

    def test_set_cover(self):
        E = self.dados()
        C = candidatos(E, "E")
        assert estrategia_ii(C, E, 0)[0] == 4
        assert estrategia_ii(C, E, 1)[0] == 2
        assert estrategia_ii(C, E, 3)[0] == 1


if __name__ == "__main__":
    app.run()
