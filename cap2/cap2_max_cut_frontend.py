import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")

with app.setup:
    import marimo as mo
    import numpy as np
    from cap2_max_cut_backend import (
        alpha_gw, arredonda_gw, esperado_gw, grafo_max_cut, laplaciano, max_cut_cp, sdp_max_cut,
    )


@app.cell
def _():
    mo.md(r"""
    # Cap. 2 · Corte máximo (*max-cut*): CP e relaxação SDP

    Verificação do exemplo «Corte máximo» do *Capítulo 2: Programação com Restrições*.

    - **CP (CP-SAT):** $\max \sum_e w_e y_e$ com $y_e \le x_u + x_v$, $y_e \le 2 - x_u - x_v$ e $x_{v_0}=0$.
    - **SDP primal:** $\max \tfrac14\langle L, X\rangle$ com $X_{vv}=1$ e $X \in \mathcal{K}^{sdp}_n$.
    - **SDP dual:** $\min \sum_v z_v$ com $\operatorname{Diag}(z) - \tfrac14 L \in \mathcal{K}^{sdp}_n$.
    - **Arredondamento de Goemans–Williamson:** $S = \{v \mid r^\top \mathbf{v}_v \ge 0\}$, com $r \sim \mathcal{N}(0,\mathrm{Id}_n)$.
    """)
    return


@app.cell
def _():
    grafo_ui = mo.ui.dropdown(["C5", "aleatório"], value="C5", label="grafo")
    n_ui = mo.ui.slider(3, 30, value=12, label="n (nodos, aleatório)")
    dens_ui = mo.ui.slider(0.1, 1.0, step=0.05, value=0.4, label="densidade")
    pesos_ui = mo.ui.checkbox(value=False, label="pesos aleatórios em {1,…,5}")
    seed_ui = mo.ui.number(0, 10_000, value=1, label="semente")
    trials_ui = mo.ui.slider(1, 500, value=100, label="sorteios GW")
    mo.vstack([
        mo.hstack([grafo_ui, n_ui, dens_ui]),
        mo.hstack([pesos_ui, seed_ui, trials_ui]),
    ])
    return dens_ui, grafo_ui, n_ui, pesos_ui, seed_ui, trials_ui


@app.cell
def _(dens_ui, grafo_ui, n_ui, pesos_ui, seed_ui):
    rng = np.random.default_rng(seed_ui.value)
    n, E, w = grafo_max_cut(grafo_ui.value, n_ui.value, dens_ui.value, pesos_ui.value, rng)
    L = laplaciano(n, w)
    return E, L, n, rng, w


@app.cell
def _(E, n, w):
    MC, S_cp, status_cp = max_cut_cp(n, E, w)
    return MC, S_cp, status_cp


@app.cell
def _(L):
    Xv, sdp_primal, sdp_dual, rank = sdp_max_cut(L)
    return Xv, rank, sdp_dual, sdp_primal


@app.cell
def _(Xv, rng, trials_ui, w):
    cortes = arredonda_gw(Xv, w, rng, trials_ui.value)
    esperado = esperado_gw(Xv, w)
    return cortes, esperado


@app.cell
def _(E, MC, S_cp, cortes, esperado, n, rank, sdp_dual, sdp_primal, status_cp):
    alpha = alpha_gw()
    exato = ""
    if n == 5 and len(E) == 5:
        exato = rf"""
    **$C_5$, valores exatos:** $\mathrm{{MC}}=4$ e $\mathrm{{SDP}} = (25+5\sqrt5)/8 = {(25 + 5 * 5**0.5) / 8:.6f}$.
    """
    mo.md(rf"""
    | grandeza | valor |
    |---|---|
    | nodos / ramos | {n} / {len(E)} |
    | MC (CP-SAT, {status_cp}) | {MC:g}, $S = {sorted(S_cp)}$ |
    | SDP primal | {sdp_primal:.6f} |
    | SDP dual | {sdp_dual:.6f} |
    | característica de $X$ | {rank} |
    | MC / SDP | {MC / sdp_primal:.4f} |
    | GW: média / máximo dos sorteios | {cortes.mean():.3f} / {cortes.max():g} |
    | GW: valor esperado $\sum_e w_e\theta_e/\pi$ | {esperado:.4f} |
    | $\alpha$ (Goemans–Williamson) | {alpha:.5f} |
    | esperado / SDP | {esperado / sdp_primal:.4f} |
    {exato}
    """)
    return


if __name__ == "__main__":
    app.run()
