import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    from z3 import And, Const, EnumSort, Not, Or, Real, Solver, is_true, sat, unsat

    return And, Const, EnumSort, Not, Or, Real, Solver, is_true, mo, sat, unsat


@app.cell(hide_code=True)
def _(mo):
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
def _(mo):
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
def _(mo):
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


@app.cell
def _(And, Const, EnumSort, Or, Real):
    ModoC, (INIT, OFF, ON) = EnumSort("ModoC", ["INIT", "OFF", "ON"])

    def estado(k):
        return {"n": Const(f"n_{k}", ModoC), "tau": Real(f"tau_{k}"), "c": Real(f"c_{k}")}

    def init(Y):
        return And(Y["n"] == INIT, Y["tau"] == 0, Y["c"] == 0)

    def _fixo(Y, Z):
        return And(Z["tau"] == Y["tau"], Z["c"] == Y["c"])

    def transicoes(Y, Z):
        dt, dc = Z["tau"] - Y["tau"], Z["c"] - Y["c"]
        return {
            "untimed init": And(Y["n"] == INIT, Z["n"] == OFF, _fixo(Y, Z)),
            "untimed on": And(Y["n"] == OFF, Z["n"] == ON, _fixo(Y, Z)),
            "untimed off": And(Y["n"] == ON, Z["n"] == OFF, _fixo(Y, Z)),
            "timed OFF": And(Y["n"] == OFF, Z["n"] == OFF, dc == 0, dt > 0),
            "timed ON": And(Y["n"] == ON, Z["n"] == ON, dc == dt, dt > 0),
        }

    def trans(Y, Z):
        return Or(list(transicoes(Y, Z).values()))

    return estado, init, trans, transicoes


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Um traço qualquer

    Isolado, o contador comuta de modo quando quiser: nada no próprio autómato decide *quando*
    a energia é contada. Por exemplo, pede-se um traço de 8 passos que termine com $\tau = 10$ e
    em que o contador ligue e volte a desligar.
    """)
    return


@app.cell
def _(Solver, estado, init, is_true, mo, sat, trans, transicoes):
    def valor(m, v):
        r = m.eval(v, model_completion=True)
        try:
            return f"{float(r.as_fraction()):.4g}"
        except Exception:
            return str(r)

    def traco(k, restr):
        S = [estado(j) for j in range(k + 1)]
        s = Solver()
        s.add(init(S[0]), *[trans(S[j], S[j + 1]) for j in range(k)], *restr(S))
        if s.check() != sat:
            return None
        m = s.model()
        linhas = []
        for j, Y in enumerate(S):
            usada = "" if j == 0 else next(
                n for n, f in transicoes(S[j - 1], Y).items() if is_true(m.eval(f, model_completion=True)))
            linhas.append(f"| {j} | {usada} | {valor(m, Y['n'])} | {valor(m, Y['tau'])} | {valor(m, Y['c'])} |")
        return "| k | transição | n | τ | c |\n|---|---|---|---|---|\n" + "\n".join(linhas)

    mo.md(traco(8, lambda S: [S[8]["tau"] == 10,
                              S[2]["n"] != S[1]["n"], S[6]["n"] != S[5]["n"],
                              S[3]["tau"] > S[2]["tau"]]) or "sem traço")
    return (traco,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Invariante $0\le c\le\tau$

    Prova-se por 1-indução que $I\equiv 0\le c\le \tau$ é invariante. Já $c=\tau$ ou $c=0$ não o são,
    e qualquer proporção $c/\tau\in[0,1]$ é alcançável. O significado do valor de $c$ só aparece quando
    o contador é **sincronizado** com o termostato (notebook `cap5_composicao.py`).
    """)
    return


@app.cell
def _(mo):
    proporcao = mo.ui.slider(0, 1, value=0.3, step=0.05, label="proporção $c/\\tau$ pedida em $\\tau=10$", show_value=True)
    proporcao
    return (proporcao,)


@app.cell
def _(And, Not, Solver, estado, init, mo, proporcao, trans, traco):
    def inducao(P):
        Y, Z = estado("Y"), estado("Z")
        a, b = Solver(), Solver()
        a.add(init(Y), Not(P(Y)))
        b.add(P(Y), trans(Y, Z), Not(P(Z)))
        return a.check(), b.check()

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
