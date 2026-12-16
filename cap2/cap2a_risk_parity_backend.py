"""Backend de `cap2a_risk_parity`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap2a_risk_parity_frontend.py`.
"""

import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")

with app.setup:
    import pytest
    import numpy as np
    import cvxpy as cvx


@app.function
def dados_rpp(rng, n):
    """Instância aleatória: Q = RᵀR (semidefinida positiva) e orçamento de risco b, com Σb = 1."""
    R = rng.random((n, n))
    Q = R.T @ R                      # RᵀR é sempre semidefinida positiva
    b = rng.random(n)
    return Q, b / b.sum()


@app.function
def resolve_rpp(Q, b):
    """Código do texto (sem o ciclo while/psd_wrap, que é desnecessário).
    Minimiza ½ zᵀQz - Σ b_i log z_i com o cone exponencial; devolve (z, estado)."""
    n = len(b)
    z = cvx.Variable(n)
    t = cvx.Variable(n)                # t_i ≤ log z_i  (igualdade no ótimo, porque b > 0)
    obj = 0.5 * cvx.quad_form(z, cvx.psd_wrap(Q)) - b @ t
    prob = cvx.Problem(cvx.Minimize(obj), [cvx.exp(t) <= z])
    prob.solve()
    return z.value, prob.status


@app.function
def contribuicoes_risco(Q, x):
    """Contribuições de risco x_i (Qx)_i / xᵀQx."""
    return x * (Q @ x) / (x @ Q @ x)


@app.function
def erro_rpp(Q, b, z):
    """Erro máximo |z_i (Qz)_i - b_i| da condição de otimalidade."""
    return np.abs(z * (Q @ z) - b).max()


@app.class_definition
class TestRiskParity:
    """Testes pytest: `pytest cap2a_risk_parity_backend.py`."""

    def test_dados(self):
        Q, b = dados_rpp(np.random.default_rng(2), 6)
        assert Q.shape == (6, 6) and np.allclose(Q, Q.T)
        assert np.linalg.eigvalsh(Q).min() >= -1e-9
        assert b.sum() == pytest.approx(1) and (b > 0).all()

    def test_contribuicoes_somam_um(self):
        Q, _ = dados_rpp(np.random.default_rng(2), 5)
        x = np.full(5, 0.2)
        assert contribuicoes_risco(Q, x).sum() == pytest.approx(1)

    def test_solucao_do_texto(self):
        Q, b = dados_rpp(np.random.default_rng(2), 6)
        z, estado = resolve_rpp(Q, b)
        assert estado in ("optimal", "optimal_inaccurate")
        assert (z > 0).all()
        assert erro_rpp(Q, b, z) < 1e-3
        x = z / z.sum()
        assert np.abs(contribuicoes_risco(Q, x) - b).max() < 1e-3

    def test_normalizacao(self):
        Q, b = dados_rpp(np.random.default_rng(2), 6)
        z, _ = resolve_rpp(Q, b)
        x = z / z.sum()
        z_certo = x / np.sqrt(x @ Q @ x)
        z_texto = x / (x @ Q @ x)
        assert erro_rpp(Q, b, z_certo) < 1e-3
        assert erro_rpp(Q, b, z_texto) > erro_rpp(Q, b, z_certo)


if __name__ == "__main__":
    app.run()
