"""Backend de `cap2_max_cut`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap2_max_cut_frontend.py`.
"""

import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")

with app.setup:
    import pytest
    import numpy as np
    import cvxpy as cp
    from ortools.sat.python import cp_model


@app.function
def grafo_max_cut(tipo, n, densidade, pesos_aleatorios, rng):
    """Grafo do exemplo: devolve (n, E, w), com E a lista de ramos e w o dicionário dos pesos.
    `tipo` é "C5" (ciclo de 5 nodos) ou "aleatório" (cada ramo existe com probabilidade `densidade`)."""
    if tipo == "C5":
        n = 5
        E = [(k, (k + 1) % n) for k in range(n)]
    else:
        E = [(u, v) for u in range(n) for v in range(u + 1, n)
             if rng.random() < densidade]
    w = {e: (int(rng.integers(1, 6)) if pesos_aleatorios else 1) for e in E}
    return n, E, w


@app.function
def laplaciano(n, w):
    """Laplaciano L = D - W do grafo com n nodos e pesos w."""
    L = np.zeros((n, n))
    for (u, v), we in w.items():
        L[u, u] += we; L[v, v] += we
        L[u, v] -= we; L[v, u] -= we
    return L


@app.function
def max_cut_cp(n, E, w, tempo_max=30):
    """Corte máximo exato com CP-SAT: devolve (valor, S, estado)."""
    m = cp_model.CpModel()
    x = [m.NewBoolVar(f"x{v}") for v in range(n)]
    y = {e: m.NewBoolVar(f"y{e}") for e in E}
    for (u, v), ye in y.items():
        m.Add(ye <= x[u] + x[v])
        m.Add(ye <= 2 - x[u] - x[v])
    m.Add(x[0] == 0)                      # quebra da simetria S ↔ V∖S
    m.Maximize(sum(w[e] * y[e] for e in E))
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = tempo_max
    st = s.Solve(m)
    S = {v for v in range(n) if s.Value(x[v])}
    return s.ObjectiveValue(), S, s.StatusName(st)


@app.function
def sdp_max_cut(L):
    """Relaxação SDP do corte máximo: devolve (X, valor primal, valor dual, característica de X)."""
    n = L.shape[0]
    # primal
    X = cp.Variable((n, n), PSD=True)
    primal = cp.Problem(cp.Maximize(cp.trace(L @ X) / 4), [cp.diag(X) == 1])
    primal.solve(solver=cp.CLARABEL)
    # dual
    z = cp.Variable(n)
    dual = cp.Problem(cp.Minimize(cp.sum(z)), [cp.diag(z) - L / 4 >> 0])
    dual.solve(solver=cp.CLARABEL)
    Xv = X.value
    eig = np.linalg.eigvalsh(Xv)
    rank = int(np.sum(eig > 1e-6 * eig.max()))
    return Xv, primal.value, dual.value, rank


@app.function
def peso_corte(w, S):
    """Peso do corte (S, V∖S)."""
    return sum(we for (u, v), we in w.items() if (u in S) != (v in S))


@app.function
def arredonda_gw(Xv, w, rng, sorteios):
    """Arredondamento de Goemans–Williamson: devolve o vetor dos pesos dos cortes sorteados."""
    n = Xv.shape[0]
    # X é PSD (em geral singular): decomposição espectral em vez de Cholesky
    lam, U = np.linalg.eigh(Xv)
    V = (U * np.sqrt(np.clip(lam, 0, None))).T     # colunas v_v, com X = VᵀV
    cortes = []
    for _ in range(sorteios):
        r = rng.standard_normal(n)
        S = {v for v in range(n) if r @ V[:, v] >= 0}
        cortes.append(peso_corte(w, S))
    return np.array(cortes)


@app.function
def esperado_gw(Xv, w):
    """Valor esperado exato do arredondamento: Σ w_e θ_e / π."""
    return sum(we * np.arccos(np.clip(Xv[u, v], -1, 1)) / np.pi
               for (u, v), we in w.items())


@app.function
def alpha_gw(pontos=200_000):
    """Constante α de Goemans–Williamson: min_θ (2/π)·θ/(1 - cos θ)."""
    return min(2 / np.pi * t / (1 - np.cos(t)) for t in np.linspace(1e-3, np.pi, pontos))


@app.class_definition
class TestMaxCut:
    """Testes pytest: `pytest cap2_max_cut_backend.py`."""

    @staticmethod
    def c5():
        return grafo_max_cut("C5", 0, 0.0, False, np.random.default_rng(1))

    def test_grafo_e_laplaciano(self):
        n, E, w = self.c5()
        assert n == 5 and len(E) == 5 and set(w.values()) == {1}
        L = laplaciano(n, w)
        assert np.allclose(L, L.T) and np.allclose(L.sum(axis=1), 0)
        assert np.allclose(np.diag(L), 2)
        n2, E2, w2 = grafo_max_cut("aleatório", 8, 1.0, True, np.random.default_rng(1))
        assert n2 == 8 and len(E2) == 28 and set(w2.values()) <= {1, 2, 3, 4, 5}

    def test_peso_corte(self):
        _, _, w = self.c5()
        assert peso_corte(w, {0, 2}) == 4
        assert peso_corte(w, set()) == 0

    def test_corte_maximo_exato(self):
        n, E, w = self.c5()
        valor, S, estado = max_cut_cp(n, E, w)
        assert estado == "OPTIMAL" and valor == 4
        assert peso_corte(w, S) == 4 and 0 not in S

    def test_relaxacao_sdp(self):
        n, E, w = self.c5()
        X, primal, dual, rank = sdp_max_cut(laplaciano(n, w))
        exato = (25 + 5 * 5 ** 0.5) / 8
        assert primal == pytest.approx(exato, abs=1e-3)
        assert dual == pytest.approx(primal, abs=1e-3)
        assert np.allclose(np.diag(X), 1, atol=1e-4)
        assert primal >= 4 - 1e-6                 # a relaxação é um limite superior

    def test_goemans_williamson(self):
        n, E, w = self.c5()
        X, primal, _, _ = sdp_max_cut(laplaciano(n, w))
        cortes = arredonda_gw(X, w, np.random.default_rng(1), 50)
        assert len(cortes) == 50 and cortes.max() <= 4
        alfa = alpha_gw()
        assert alfa == pytest.approx(0.87856, abs=1e-4)
        assert esperado_gw(X, w) >= alfa * primal - 1e-3


if __name__ == "__main__":
    app.run()
