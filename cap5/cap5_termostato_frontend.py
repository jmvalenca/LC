import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import marimo as mo
    from fractions import Fraction
    import matplotlib.pyplot as plt
    from z3 import And, Not, RealVal, is_true, substitute, simplify, unsat
    from cap5_termostato_backend import (
        OFF, ON, P, bmc, curva, estado, inducao, simula, tabela, timed_OFF, timed_ON, zeno,
    )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Capítulo 5 — O autómato híbrido *Termostato*

    Um termostato controla uma fonte de calor. A temperatura é $x$ e o relógio local é $t$.

    * **Modos:** `INIT`, `OFF`, `ON`. **Eventos:** $\{\mathit{init},\mathit{on},\mathit{off}\}$.
    * **Fluxos**
        * `INIT`: $(t = 0)\land(x = 20)$
        * `OFF`: $(\dot x = -\tfrac15 x)\land(x \ge 18)$ — arrefecimento natural à taxa de 20 %
        * `ON`: $(\dot x = 5 - \tfrac15 x)\land(x \le 22)$ — a fonte acrescenta 5 unidades por unidade de tempo
    * **Jumps** (não alteram as variáveis: $x'=x$, $t'=t$)
        * $\mathit{init}$: `INIT → OFF`
        * $\mathit{on}$: `OFF → ON` com guarda $x < 19$
        * $\mathit{off}$: `ON → OFF` com guarda $x \ge 21$
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.mermaid("""
    stateDiagram-v2
        direction LR
        [*] --> INIT
        INIT --> OFF : init
        OFF --> ON : on  [x < 19]
        ON --> OFF : off [x ≥ 21]
        INIT : INIT  t=0, x=20
        OFF : OFF  ẋ = −x/5, x ≥ 18
        ON : ON  ẋ = 5 − x/5, x ≤ 22
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 1. Comportamento contínuo exato

    As equações dos fluxos são lineares e têm solução fechada. Partindo de $x_0$ no instante $0$:

    * em `OFF`: $x(s) = x_0\,e^{-s/5}$
    * em `ON`: $x(s) = 25 - (25 - x_0)\,e^{-s/5}$

    A simulação abaixo usa a política "comutar assim que a guarda o permite": liga quando $x$
    desce a $19$ e desliga quando $x$ sobe a $21$. Os tempos de permanência são então
    $5\ln(21/19)\approx 0{,}50$ em `OFF` e $5\ln(6/4)\approx 2{,}03$ em `ON`.

    Note-se que esta é **uma** das execuções possíveis. As guardas *permitem* a transição mas não a
    *obrigam*: o modelo também admite, por exemplo, ficar em `ON` até $x = 22$.
    """)
    return


@app.cell
def _():
    horizonte = mo.ui.slider(2, 30, value=12, step=1, label="Horizonte $T$", show_value=True)
    horizonte
    return (horizonte,)


@app.cell
def _(horizonte):
    segmentos = simula(horizonte.value)
    _fig, _ax = plt.subplots(figsize=(9, 3.5))
    for _seg in segmentos:
        _ts, _xs = curva(_seg)
        _cor = "tab:red" if _seg[0] == "ON" else "tab:blue"
        _ax.plot(_ts, _xs, color=_cor, lw=2)
        if _seg[0] == "ON":
            _ax.axvspan(_seg[1], _seg[3], color="tab:red", alpha=0.08)
    for _y, _lbl in [(18, "18"), (19, "liga (19)"), (21, "desliga (21)"), (22, "22")]:
        _ax.axhline(_y, ls=":", color="gray", lw=1)
        _ax.text(horizonte.value, _y, " " + _lbl, va="center", fontsize=8, color="gray")
    _ax.set_xlabel("t")
    _ax.set_ylabel("x (temperatura)")
    _ax.set_title("Trajetória exata (azul: OFF, vermelho: ON)")
    _ax.set_ylim(17.5, 22.5)
    _fig.tight_layout()
    _fig
    return (segmentos,)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 2. Descrição FOTS com fluxos discretizados

    O estado do FOTS é $\mathsf{X}\equiv(m,t,x)$ com $m$ um modo (tipo enumerado do Z3) e $t,x$ reais.

    $$\mathbf{init}(m,t,x)\equiv(m=\mathtt{INIT})\land(t=0)\land(x=20)$$

    **Transições *untimed*** — uma por evento; não alteram $t$ nem $x$.

    **Transições *timed*** — os fluxos têm a forma $\dot x + x/5 = c$ com uma restrição $x\le b$ ou $x\ge a$.
    Substituindo $x$ pelo seu limite obtém-se uma **relação diferencial** com coeficientes constantes
    que já é discretizável em aritmética linear:

    * `OFF`: $(5\dot x + x = 0)\land(x\ge18)\ \Rightarrow\ 5\dot x + 18 \le 0$, logo
      $5(x'-x)\le -18(t'-t)\ \land\ x\ge18\ \land\ x'\ge 18\ \land\ t'>t$
    * `ON`: $(5\dot x + x = 25)\land(x\le22)\ \Rightarrow\ 5\dot x + 22 \ge 25$, logo
      $5(x'-x)\ge 3(t'-t)\ \land\ x\le22\ \land\ x'\le 22\ \land\ t'>t$

    O parâmetro $\lambda\ge 0$ permite exigir uma duração mínima $t'-t\ge\lambda$ nas transições *timed*
    (com $\lambda=0$ usa-se apenas $t'>t$).

    $$\mathbf{trans}\equiv \bigvee_{e\in\{\mathit{init},\mathit{on},\mathit{off}\}}\mathsf{untimed}_e\ \lor
    \bigvee_{m\in\{\mathtt{OFF},\mathtt{ON}\}}\mathsf{timed}_m$$
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Validação: a trajetória exata satisfaz a discretização

    A discretização é uma **sobre-aproximação**: cada segmento da trajetória exata deve satisfazer a
    respetiva relação $\mathsf{timed}_m$. Substitui-se cada segmento simulado na fórmula do Z3 e
    simplifica-se.
    """)
    return


@app.cell
def _(segmentos):
    _X, _Y = estado("a"), estado("b")
    _linhas = []
    for _modo, _t0, _x0, _t1, _x1 in segmentos:
        if _t1 <= _t0:
            continue
        _f = timed_OFF(_X, _Y) if _modo == "OFF" else timed_ON(_X, _Y)
        _m = OFF if _modo == "OFF" else ON
        _sub = [(_X["m"], _m), (_Y["m"], _m)] + [
            (v, RealVal(str(Fraction(val).limit_denominator(10**9))))
            for v, val in [(_X["t"], _t0), (_X["x"], _x0), (_Y["t"], _t1), (_Y["x"], _x1)]
        ]
        _ok = is_true(simplify(substitute(_f, *_sub)))
        _linhas.append(f"| {_modo} | {_t0:.3f} | {_t1:.3f} | {_x0:.3f} | {_x1:.3f} | {'✅' if _ok else '❌'} |")
    mo.md("| modo | t | t' | x | x' | timed$_m$ |\n|---|---|---|---|---|---|\n" + "\n".join(_linhas))
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 3. *Bounded model checking*

    Para $k=0,1,2,\dots$ procura-se um traço
    $\mathbf{init}(\mathsf X_0)\land\bigwedge_{j<k}\mathbf{trans}(\mathsf X_j,\mathsf X_{j+1})\land\mathsf{alvo}(\mathsf X_k)$.
    Para cada passo do traço indica-se qual das transições específicas foi usada.
    """)
    return


@app.cell
def _():
    _k, _tr = bmc(lambda X, S: And(X["m"] == ON, X["x"] >= 21))
    mo.md(f"**Alvo:** `ON` com $x\\ge 21$ (o evento *off* fica disponível). Menor $k$ = **{_k}**.\n\n" + tabela(_tr))
    return


@app.cell
def _():
    _k, _tr = bmc(lambda X, S: And(X["m"] == ON, X["x"] > 21.5))
    mo.md(
        "**Alvo:** `ON` com $x > 21{,}5$. As guardas não são urgentes, por isso o modelo admite "
        f"continuar a aquecer depois de $x \\ge 21$. Menor $k$ = **{_k}**.\n\n" + tabela(_tr)
    )
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    **Observação.** No traço acima, o aquecimento de $\approx 18{,}6$ até $21$ pode durar muito menos
    do que na trajetória exata (onde $\dot x\le 1{,}4$). A discretização de `ON` só impõe um limite
    **inferior** à taxa de subida ($\dot x\ge 3/5$). Como em `ON` também se tem $x\ge 18$ (ver a
    secção seguinte), poderia usar-se a forma bilateral $a\le x\le b$, que dá
    $3(t'-t)\le 5(x'-x)\le 7(t'-t)$. Ver o notebook `cap5_discretizacao_frontend.py`.
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 4. Propriedades de segurança

    **(a)** $P \equiv 18\le x\le 22$. Verifica-se por indução (1-indução):
    $\mathbf{init}\to P$ e $P\land\mathbf{trans}\to P'$. Se ambas as implicações forem válidas
    (a negação é `unsat`), $P$ é um invariante indutivo.

    **(b)** $Q\equiv x\ge 19$ não é invariante: o BMC encontra um contra-exemplo.
    """)
    return


@app.cell
def _():
    _base, _passo = inducao(P)
    _k, _tr = bmc(lambda X, S: Not(X["x"] >= 19))
    mo.md(
        f"""
    | verificação | resultado |
    |---|---|
    | $\\mathbf{{init}}\\land\\neg P$ | `{_base}` |
    | $P\\land\\mathbf{{trans}}\\land\\neg P'$ | `{_passo}` |

    **{"$P$ é invariante indutivo ✅" if (_base == unsat and _passo == unsat) else "$P$ não é indutivo"}**

    Contra-exemplo para $Q \\equiv x \\ge 19$ (k = {_k}):

    {tabela(_tr)}
    """
    )
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 5. Traços não divergentes (Zenão)

    Com $\lambda = 0$ a restrição $t'>t$ não impede que as durações sejam cada vez menores. Pergunta-se se
    existe um traço com $k$ transições em que o tempo total é inferior a $\delta$.
    Com $\lambda>0$ cada transição *timed* dura pelo menos $\lambda$ e, se $k$ for grande, isso torna-se impossível.
    """)
    return


@app.cell
def _():
    zk = mo.ui.slider(4, 30, value=12, label="k (passos)", show_value=True)
    zdelta = mo.ui.number(value=0.01, start=0.0001, stop=10, step=0.001, label="δ")
    zlam = mo.ui.number(value=0.05, start=0.001, stop=1, step=0.001, label="λ")
    mo.hstack([zk, zdelta, zlam])
    return zdelta, zk, zlam


@app.cell
def _(zdelta, zk, zlam):
    _r0, _ts0 = zeno(zk.value, zdelta.value, 0)
    _r1, _ = zeno(zk.value, zdelta.value, zlam.value)
    _durs = ", ".join(f"{b - a:.2g}" for a, b in zip(_ts0, _ts0[1:])) if _ts0 else "—"
    mo.md(
        f"Traço com {zk.value} passos (≥ {zk.value // 2} *timed*) e $t_k<{zdelta.value}$:\n\n"
        f"| λ | resultado |\n|---|---|\n| 0 | `{_r0}` |\n| {zlam.value} | `{_r1}` |\n\n"
        f"Durações das transições no traço encontrado com λ = 0: {_durs}"
    )
    return


if __name__ == "__main__":
    app.run()
