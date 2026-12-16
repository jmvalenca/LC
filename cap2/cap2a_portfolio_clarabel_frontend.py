import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")

with app.setup:
    import marimo as mo
    import warnings
    import numpy as np
    from cap2a_portfolio_clarabel_backend import (
        QG, portfolio_quadratico, portfolio_soc, referencia_quadratica, referencia_soc,
    )


@app.cell
def _():
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    return


@app.cell
def _():
    mo.md(r"""
    # Cap. 2a · Problema do *portfolio* em Clarabel: verificação do código

    Este notebook corre os dois exemplos Clarabel da secção *Problema do “portfolio” em KKT*
    e compara-os com uma resolução de referência em CVXPY.

    1. **1.º problema** (objetivo quadrático, restrições lineares):
       $\min \tfrac12 x^\top Q x - \gamma\,\mu^\top x$ com $\mathsf 1^\top x = 1,\ x\ge 0$.
       O código do texto está **correto**.
    2. **2.º problema** (objetivo linear, restrição de 2.ª ordem):
       $\min \gamma\,\sigma - \mu^\top x$ com $\sigma \ge \|G x\|,\ \mathsf 1^\top x = 1,\ x\ge 0$.
       Tal como está no texto, o Clarabel declara o problema **inviável**:

       * as linhas de $A$ estão na ordem $r \mid z\,(n) \mid s\,(n) \mid t$, mas os cones estão na ordem
         `ZeroConeT(1), NonnegativeConeT(n), SecondOrderConeT(n+1)`. O Clarabel associa os cones às
         linhas **pela ordem**, por isso o cone não-negativo fica sobre $z = Gx$ e o SOC sobre $(s, t)$;
       * `zero_ = sp.csc_matrix([1.0]*n)` é um vetor de **uns**, não de zeros.

       A versão corrigida ordena as linhas como $r \mid s \mid t \mid z$.
    """)
    return


@app.cell
def _():
    n_ui = mo.ui.slider(4, 200, value=8, label="n (número de ativos)")
    gamma_ui = mo.ui.number(0.1, 10.0, value=1.0, step=0.1, label="γ")
    seed_ui = mo.ui.number(0, 10_000, value=1, label="semente")
    mo.hstack([n_ui, gamma_ui, seed_ui])
    return gamma_ui, n_ui, seed_ui


@app.cell
def _(gamma_ui, n_ui, seed_ui):
    n = n_ui.value
    gamma = gamma_ui.value
    rng = np.random.default_rng(seed_ui.value)
    Psym = QG(rng, n)            # triu(Q), Q = GᵀG
    G = QG(rng, n, chy=True)     # outra G (como no texto, gerada de novo)
    mu = rng.random(n)
    return G, Psym, gamma, mu


@app.cell
def _():
    mo.md(r"""
    ## 1.º problema: objetivo quadrático
    """)
    return


@app.cell
def _(Psym, gamma, mu):
    sol1 = portfolio_quadratico(Psym, mu, gamma)
    ref1 = referencia_quadratica(Psym, mu, gamma)
    return ref1, sol1


@app.cell
def _(ref1, sol1):
    mo.md(f"""
    | | estado | valor ótimo |
    |---|---|---|
    | Clarabel (código do texto, `P = triu(Q)`) | `{sol1.status}` | {sol1.obj_val:.6f} |
    | CVXPY, $\\tfrac12 x^\\top Q x - \\gamma\\mu^\\top x$ | `{ref1.status}` | {ref1.value:.6f} |

    Os valores coincidem: o código usa $P = Q$ (forma de Markowitz com o fator $\\tfrac12$).
    No texto escreve-se $P \\equiv \\tfrac12 Q$, o que não corresponde a nenhuma das duas formas:
    para $x^\\top Q x$ seria $P = 2Q$; para $\\tfrac12 x^\\top Q x$ é $P = Q$.
    """)
    return


@app.cell
def _():
    mo.md(r"""
    ## 2.º problema: restrição de 2.ª ordem
    """)
    return


@app.cell
def _(G, gamma, mu):
    # (a) exatamente como no texto
    sol_texto = portfolio_soc(G, mu, gamma, corrigido=False)
    # (b) corrigido: linhas r | s | t | z, pela ordem dos cones
    sol_ok = portfolio_soc(G, mu, gamma, corrigido=True)
    return sol_ok, sol_texto


@app.cell
def _(G, gamma, mu):
    ref2, x_ref2 = referencia_soc(G, mu, gamma)
    return ref2, x_ref2


@app.cell
def _(ref2, sol_ok, sol_texto, x_ref2):
    _x_ok = np.array(sol_ok.x)[1:]
    _dif = np.abs(_x_ok - x_ref2).max()
    _ov = lambda s: f"{s.obj_val:.6f}" if np.isfinite(s.obj_val) else "—"
    mo.md(f"""
    | | estado | valor ótimo |
    |---|---|---|
    | Clarabel, código do texto | `{sol_texto.status}` | {_ov(sol_texto)} |
    | Clarabel, linhas reordenadas e `zero_` corrigido | `{sol_ok.status}` | {_ov(sol_ok)} |
    | CVXPY, $\\gamma\\|Gx\\| - \\mu^\\top x$ | `{ref2.status}` | {ref2.value:.6f} |

    Diferença máxima entre o portfolio corrigido e o de referência: {_dif:.2e}.

    A matriz $A$ por blocos escrita no texto tem o mesmo problema de ordem e ainda
    $+\\mathsf{{Id}}_n$ onde deve ser $-\\mathsf{{Id}}_n$ (a restrição é $-x + s = 0$).
    """)
    return


if __name__ == "__main__":
    app.run()
