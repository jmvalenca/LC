"""Backend de `cap2a_portfolio_clarabel`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap2a_portfolio_clarabel_frontend.py`.
"""

import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")

with app.setup:
    import pytest
    import numpy as np
    import scipy.sparse as sp
    import clarabel
    import cvxpy as cvx


@app.function
# Funções auxiliares, tal como no texto
def ZeroP(n):
    return sp.csc_matrix((n, n))


@app.function
def ZeroC(n):
    return sp.csc_matrix(np.zeros(n).reshape((n, 1)))


@app.function
def QG(rng, n, chy=False, band=3, beta=0.1):
    """Gera G triangular superior (banda) e devolve G ou triu(GᵀG)."""
    G = np.identity(n) + sum(
        (beta**d) * np.diag(rng.random(n - d), k=d) for d in range(1, band + 1)
    )
    if chy:
        return sp.csc_matrix(np.triu(G))
    return sp.csc_matrix(np.triu(G.T @ G))


@app.function
def resolve(P, q, A, b, cones):
    """Chama o Clarabel e devolve a solução (o estado vem em .status).

    Nota: `solver.solve()` não lança exceção quando o problema é inviável,
    por isso o `try/except` do texto nunca mostra a inviabilidade.
    """
    settings = clarabel.DefaultSettings()
    settings.verbose = False          # no texto: clarabel.verbose = False (sem efeito)
    return clarabel.DefaultSolver(P, q, A, b, cones, settings).solve()


@app.function
def portfolio_quadratico(Psym, mu, gamma):
    """1.º problema em Clarabel (código do texto): min ½xᵀQx - γμᵀx, 1ᵀx = 1, x ≥ 0, com P = triu(Q)."""
    n = len(mu)
    q = -gamma * mu
    A = sp.vstack([sp.csc_matrix([1.0] * n), -sp.identity(n)]).tocsc()
    b = np.concatenate([[1.0], np.zeros(n)])
    cones = [clarabel.ZeroConeT(1), clarabel.NonnegativeConeT(n)]
    return resolve(Psym, q, A, b, cones)


@app.function
def referencia_quadratica(Psym, mu, gamma):
    """O mesmo problema em CVXPY; devolve o problema já resolvido (.status, .value)."""
    n = len(mu)
    Q = Psym.toarray()
    Q = np.triu(Q) + np.triu(Q, 1).T
    x = cvx.Variable(n)
    ref = cvx.Problem(
        cvx.Minimize(0.5 * cvx.quad_form(x, cvx.psd_wrap(Q)) - gamma * mu @ x),
        [cvx.sum(x) == 1, x >= 0],
    )
    ref.solve()
    return ref


@app.function
def portfolio_soc(G, mu, gamma, corrigido=True):
    """2.º problema em Clarabel: min γσ - μᵀx com σ ≥ ‖Gx‖, 1ᵀx = 1, x ≥ 0 (variáveis (σ, x)).
    Com `corrigido=False` usa a matriz A exatamente como no texto (que o Clarabel declara inviável);
    com `corrigido=True` as linhas ficam na ordem r | s | t | z, a ordem dos cones."""
    n = len(mu)
    P = ZeroP(n + 1)
    q = np.concatenate([[gamma], -mu])
    one = sp.csc_matrix([1.0] * n)
    id_ = sp.identity(n)
    cones = [clarabel.ZeroConeT(1), clarabel.NonnegativeConeT(n),
             clarabel.SecondOrderConeT(n + 1)]
    b = np.concatenate([[1.0], np.zeros(2 * n + 1)])
    if corrigido:
        zero = sp.csc_matrix((1, n))
        A = sp.block_array([[[0], one],              # 1ᵀx + r = 1,  r ∈ {0}
                            [ZeroC(n), -id_],        # -x + s = 0,   s ∈ ℝ₊ⁿ
                            [[-1], zero],            # -σ + t = 0
                            [ZeroC(n), -G]]).tocsc()   # -Gx + z = 0, (t, z) ∈ SOC
    else:
        zero_texto = sp.csc_matrix([1.0] * n)        # (sic) uns
        A = sp.block_array([[[0], one], [ZeroC(n), G], [ZeroC(n), -id_],
                            [[-1], zero_texto]]).tocsc()
    return resolve(P, q, A, b, cones)


@app.function
def referencia_soc(G, mu, gamma):
    """O 2.º problema em CVXPY; devolve (problema resolvido, x ótimo)."""
    x = cvx.Variable(len(mu))
    ref = cvx.Problem(cvx.Minimize(gamma * cvx.norm(G.toarray() @ x) - mu @ x),
                      [cvx.sum(x) == 1, x >= 0])
    ref.solve()
    return ref, x.value


@app.class_definition
class TestPortfolioClarabel:
    """Testes pytest: `pytest cap2a_portfolio_clarabel_backend.py`."""

    @staticmethod
    def dados(n=6, semente=1):
        rng = np.random.default_rng(semente)
        return QG(rng, n), QG(rng, n, chy=True), rng.random(n)

    def test_auxiliares(self):
        assert ZeroP(3).shape == (3, 3) and ZeroP(3).nnz == 0
        assert ZeroC(3).shape == (3, 1)
        Psym, G, _ = self.dados()
        assert Psym.shape == G.shape == (6, 6)
        assert np.allclose(np.tril(G.toarray(), -1), 0)       # triangular superior

    def test_problema_quadratico(self):
        Psym, _, mu = self.dados()
        sol = portfolio_quadratico(Psym, mu, 1.0)
        ref = referencia_quadratica(Psym, mu, 1.0)
        assert "Solved" in str(sol.status) and ref.status == "optimal"
        assert sol.obj_val == pytest.approx(ref.value, abs=1e-4)
        x = np.array(sol.x)
        assert x.sum() == pytest.approx(1, abs=1e-5) and x.min() >= -1e-6

    def test_codigo_do_texto_e_inviavel(self):
        _, G, mu = self.dados()
        assert "Solved" not in str(portfolio_soc(G, mu, 1.0, corrigido=False).status)

    def test_problema_soc_corrigido(self):
        _, G, mu = self.dados()
        sol = portfolio_soc(G, mu, 1.0, corrigido=True)
        ref, x_ref = referencia_soc(G, mu, 1.0)
        assert "Solved" in str(sol.status)
        assert sol.obj_val == pytest.approx(ref.value, abs=1e-4)
        assert np.abs(np.array(sol.x)[1:] - x_ref).max() < 1e-3


if __name__ == "__main__":
    app.run()
