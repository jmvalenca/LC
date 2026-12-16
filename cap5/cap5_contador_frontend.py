import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import marimo as mo
    from z3 import And
    from cap5_contador_backend import inducao, traco


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Capítulo 5 — O autómato híbrido *Contador*

    O contador mede a energia consumida pelo termostato. Tem o seu próprio relógio $\tau$ e acumula
    em $c$ o tempo passado no modo `ON`.

    * **Modos:** `INIT`, `OFF`, `ON` (sem relação com os modos do termostato, apesar dos nomes).
    * **Eventos:** os mesmos do termostato, $\{\mathit{init},\mathit{on},\mathit{off}\}$.
    * **Fluxos:** `INIT`: $(c=0)\land(\tau=0)$; `OFF`: $\dot c = 0$; `ON`: $\dot c = 1$.
    * **Jumps:** sem guardas e sem alterar as variáveis.
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.mermaid("""
    stateDiagram-v2
        direction LR
        [*] --> INIT
        INIT --> OFF : init
        OFF --> ON : on
        ON --> OFF : off
        INIT : INIT  c=0, τ=0
        OFF : OFF  ċ = 0
        ON : ON  ċ = 1
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Descrição FOTS

    Estado $\mathsf Y\equiv(n,\tau,c)$. Os fluxos são da forma $\dot c = k$ (constante), por isso a
    discretização é **exata**: $c'-c = k\,(\tau'-\tau)$.

    $$
    \begin{array}{l}
    \mathbf{init}(\mathsf Y)\equiv(n=\mathtt{INIT})\land(\tau=0)\land(c=0)\\[2pt]
    \mathsf{untimed}_{\mathit{init}}\equiv(n=\mathtt{INIT})\land(n'=\mathtt{OFF})\land(\tau'=\tau)\land(c'=c)\\
    \mathsf{untimed}_{\mathit{on}}\equiv(n=\mathtt{OFF})\land(n'=\mathtt{ON})\land(\tau'=\tau)\land(c'=c)\\
    \mathsf{untimed}_{\mathit{off}}\equiv(n=\mathtt{ON})\land(n'=\mathtt{OFF})\land(\tau'=\tau)\land(c'=c)\\[2pt]
    \mathsf{timed}_{\mathtt{OFF}}\equiv(c'-c=0)\land(\tau'-\tau>0)\\
    \mathsf{timed}_{\mathtt{ON}}\equiv(c'-c=\tau'-\tau)\land(\tau'-\tau>0)
    \end{array}
    $$
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Um traço qualquer

    Isolado, o contador comuta de modo quando quiser: nada no próprio autómato decide *quando*
    a energia é contada. Por exemplo, pede-se um traço de 8 passos que termine com $\tau = 10$ e
    em que o contador ligue e volte a desligar.
    """)
    return


@app.cell
def _():
    mo.md(traco(8, lambda S: [S[8]["tau"] == 10,
                              S[2]["n"] != S[1]["n"], S[6]["n"] != S[5]["n"],
                              S[3]["tau"] > S[2]["tau"]]) or "sem traço")
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Invariante $0\le c\le\tau$

    Prova-se por 1-indução que $I\equiv 0\le c\le \tau$ é invariante. Já $c=\tau$ ou $c=0$ não o são,
    e qualquer proporção $c/\tau\in[0,1]$ é alcançável. O significado do valor de $c$ só aparece quando
    o contador é **sincronizado** com o termostato (notebook `cap5_composicao_frontend.py`).
    """)
    return


@app.cell
def _():
    proporcao = mo.ui.slider(0, 1, value=0.3, step=0.05, label="proporção $c/\\tau$ pedida em $\\tau=10$", show_value=True)
    proporcao
    return (proporcao,)


@app.cell
def _(proporcao):
    _base, _passo = inducao(lambda Y: And(0 <= Y["c"], Y["c"] <= Y["tau"]))
    _r = proporcao.value
    _tr = traco(6, lambda S: [S[6]["tau"] == 10, S[6]["c"] == 10 * _r])
    mo.md(
        f"| verificação | resultado |\n|---|---|\n"
        f"| $\\mathbf{{init}}\\land\\neg I$ | `{_base}` |\n"
        f"| $I\\land\\mathbf{{trans}}\\land\\neg I'$ | `{_passo}` |\n\n"
        f"Traço com $\\tau=10$ e $c={10 * _r:g}$:\n\n{_tr or 'sem traço com 6 passos'}"
    )
    return


if __name__ == "__main__":
    app.run()
