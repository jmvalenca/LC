import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import marimo as mo
    import numpy as np
    import matplotlib.pyplot as plt
    from cap2_tsp_backend import grafo_tsp, tsp_circuit, tsp_preguicoso


@app.cell
def _():
    mo.md(r"""
    # Cap. 2 · Problema do Caixeiro Viajante (TSP)

    Exemplo «Problema do Caixeiro Viajante» do *Capítulo 2: Programação com Restrições*.

    Com $H_j \in \{0,1\}$ ($H_j = 1$ sse o ramo $j$ pertence ao ciclo) e
    $\delta(A)=\{(u,v)\in\mathcal{E} \mid u\in A,\ v\notin A\}$:

    $$
    \begin{aligned}
    \min_{H}\quad & \textstyle\sum_{j\in\mathcal{E}} c_j\,H_j\\
    \text{s.a.}\quad & \textstyle\sum_{j\in\delta(\{a\})} H_j = 2 && \forall\, a\in\mathcal{V}\\
    & \textstyle\sum_{j\in\delta(A)} H_j \ge 2 && \forall\, \emptyset\ne A\subsetneq\mathcal{V}\\
    & H\in\{0,1\}^{m}
    \end{aligned}
    $$

    Há $2^n-2$ restrições de corte, por isso não se escrevem todas.
    Usa-se **geração preguiçosa de restrições**:

    1. resolve-se o modelo só com as restrições de grau (CP-SAT);
    2. se a solução tem vários subciclos, o conjunto $A$ dos nodos de cada subciclo dá uma restrição de corte violada
       ($\sum_{j\in\delta(A)} H_j = 0$), que se acrescenta ao modelo;
    3. repete-se até a solução ser um único ciclo — que é então um ciclo Hamiltoniano ótimo.

    Para verificar, o mesmo problema é resolvido com a restrição global `AddCircuit` do CP-SAT.
    """)
    return


@app.cell
def _():
    grafo_ui = mo.ui.dropdown(
        ["exemplo do capítulo", "euclidiano aleatório"],
        value="exemplo do capítulo", label="grafo")
    custos_ui = mo.ui.dropdown(
        ["unitários", "aleatórios em {1,…,9}"],
        value="unitários", label="custos (exemplo)")
    n_ui = mo.ui.slider(4, 40, value=15, label="n (nodos, aleatório)")
    seed_ui = mo.ui.number(0, 10_000, value=1, label="semente")
    mo.vstack([
        mo.hstack([grafo_ui, custos_ui]),
        mo.hstack([n_ui, seed_ui]),
    ])
    return custos_ui, grafo_ui, n_ui, seed_ui


@app.cell
def _(custos_ui, grafo_ui, n_ui, seed_ui):
    rng = np.random.default_rng(seed_ui.value)
    nomes, pos, E, custo = grafo_tsp(grafo_ui.value, custos_ui.value, n_ui.value, rng)
    n = len(nomes)
    m = len(E)
    return E, custo, m, n, nomes, pos


@app.cell
def _(E, custo, n):
    ciclo, custo_ciclo, historico, status = tsp_preguicoso(n, E, custo)
    custo_circ, status_circ = tsp_circuit(E, custo)
    return ciclo, custo_ciclo, custo_circ, historico, status, status_circ


@app.cell
def _(E, ciclo, custo, n, nomes, pos):
    fig, ax = plt.subplots(figsize=(5, 4))
    for j, (u, v) in enumerate(E):
        no_ciclo = ciclo is not None and j in ciclo
        ax.plot(*zip(pos[u], pos[v]),
                color="C3" if no_ciclo else "0.8",
                lw=2.5 if no_ciclo else 0.8, zorder=1)
        if n <= 8:
            mx, my = (pos[u] + pos[v]) / 2
            ax.annotate(f"{j} (c={custo[j]})", (mx, my), fontsize=8,
                        ha="center", va="center",
                        bbox=dict(fc="white", ec="none", pad=0.5))
    ax.scatter(pos[:, 0], pos[:, 1], s=300 if n <= 8 else 40,
               c="white", edgecolors="k", zorder=2)
    if n <= 8:
        for k, nome in enumerate(nomes):
            ax.annotate(nome, pos[k], ha="center", va="center", zorder=3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("ciclo Hamiltoniano ótimo" if ciclo is not None else "sem ciclo Hamiltoniano")
    fig
    return


@app.cell
def _(ciclo, custo_ciclo, custo_circ, historico, m, n, status, status_circ):
    linhas = "\n".join(f"| {it} | {c} | {k} |" for it, c, k in historico)
    resultado = (
        f"ramos $H = {sorted(ciclo)}$, custo **{custo_ciclo}**"
        if ciclo is not None else f"não há ciclo Hamiltoniano ({status})"
    )
    mo.md(rf"""
    **Grafo:** {n} nodos, {m} ramos.
    Todas as restrições de corte seriam $2^{{{n}}}-2 = {2**n - 2}$.

    **Geração preguiçosa:** {resultado}, em {len(historico)} iteração(ões),
    com {sum(k for _, _, k in historico[:-1]) if ciclo is not None else "—"} restrições de corte acrescentadas.

    | iteração | custo | subciclos |
    |---|---|---|
    {linhas}

    **Verificação (`AddCircuit`, {status_circ}):** custo {custo_circ}.
    """)
    return


if __name__ == "__main__":
    app.run()
