import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import marimo as mo
    import z3
    from cap4_1_acessibilidade_backend import Q, contra_exemplo, exemplos, topos


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Capítulo 4 (1ª parte) — Segurança e acessibilidade em SFOTS

    Este notebook acompanha a secção *"Segurança e Acessibilidade"*.

    Um *safe first order transition system* é $\Sigma\equiv\langle X,I,T,E\rangle$: variáveis base $X$
    (com o operador $\mathsf{next}$ que gera os clones), estados iniciais $I$, transição $T$ e **condição de erro** $E$.

    * $r$ é **acessível** quando $r\in I$ ou existe $(s,r)\in T$ com $s$ acessível;
    * $u$ é **inseguro** quando $u\in E$ ou existe $(u,\upsilon)\in T$ com $\upsilon$ inseguro;
    * $\Sigma$ é **inseguro** se algum estado é simultaneamente acessível e inseguro.

    O **dual** $\Sigma^\top\equiv\langle Y,E,B,I\rangle$ troca os papéis de $I$ e $E$ e usa a transição
    inversa $B\equiv T^{-1}$, que se obtém de $T$ trocando $X$ com $X'$.

    > **Facto.** $s$ é inseguro em $\Sigma$ sse $s$ é acessível em $\Sigma^\top$;
    > $s$ é acessível em $\Sigma$ sse $s$ é inseguro em $\Sigma^\top$.
    """)
    return


@app.cell
def _():
    EXEMPLOS = exemplos()
    return (EXEMPLOS,)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Traços finitos: $R_n$, $U_m$ e a *query* $Q_{n,m}$

    Um traço com $n$ transições em $\Sigma$ e um traço com $m$ transições em $\Sigma^\top$ são

    $$
    R_n\equiv I\land T^n \quad\text{(variáveis } X_0,\dots,X_n\text{)},\qquad
    U_m\equiv E\land (T^{-1})^m \quad\text{(variáveis } Y_0,\dots,Y_m\text{)}.
    $$

    Um modelo de $R_n$ dá estados acessíveis; um modelo de $U_m$ dá estados inseguros. A *query*

    $$
    Q_{n,m}\equiv R_n\land(X_n=Y_m)\land U_m
    $$

    "cola" o topo das duas sequências. $\Sigma$ é seguro sse $\forall n,m\cdot\mathsf{SAT}(Q_{n,m})=\emptyset$.
    """)
    return


@app.cell
def _(EXEMPLOS):
    ex_ui = mo.ui.dropdown(options=list(EXEMPLOS), value=list(EXEMPLOS)[0], label="SFOTS")
    K_ui = mo.ui.slider(1, 7, value=5, label="n, m ≤ K", show_value=True)
    mo.hstack([ex_ui, K_ui])
    return K_ui, ex_ui


@app.cell
def _(EXEMPLOS, ex_ui):
    sf = EXEMPLOS[ex_ui.value]()
    dual = sf.dual()
    return dual, sf


@app.cell
def _(K_ui, sf):
    _K = K_ui.value
    _res = {}
    for _n in range(_K + 1):
        for _m in range(_K + 1):
            _s = z3.Solver()
            _s.set("timeout", 5000)
            _s.add(Q(sf, _n, _m)[0])
            _res[_n, _m] = str(_s.check())
    _simb = {"sat": "🔴 sat", "unsat": "✅", "unknown": "❔"}
    _cab = "| n \\ m | " + " | ".join(str(m) for m in range(_K + 1)) + " |\n|" + "---|" * (_K + 2)
    _lin = [f"| **{n}** | " + " | ".join(_simb[_res[n, m]] for m in range(_K + 1)) + " |" for n in range(_K + 1)]
    _sats = sorted((k for k, r in _res.items() if r == "sat"), key=lambda p: (p[0] + p[1], p))
    if _sats:
        _n, _m = _sats[0]
        _tr = contra_exemplo(sf, _n, _m)
        _passos = " → ".join("(" + ", ".join(f"{v}={a}" for v, a in st.items()) + ")" for st in _tr)
        _txt = (f"**$\\Sigma$ é inseguro.** O primeiro $Q_{{n,m}}$ satisfazível (menor $n+m$) é $Q_{{{_n},{_m}}}$; "
                f"o contra-exemplo, de $I$ até $E$, tem {_n + _m} transições:\n\n`{_passos}`")
    else:
        _txt = (f"Todos os $Q_{{n,m}}$ com $n,m\\le {_K}$ são `unsat`: **não há contra-exemplo com até "
                f"{2 * _K} transições** (BMC). Isto não prova a segurança: é uma aproximação finita.")
    mo.md(f"""
    ### $\\mathsf{{SAT}}(Q_{{n,m}})$ para $n,m\\le {_K}$

    {_cab}
    {chr(10).join(_lin)}

    {_txt}
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    **Observação.** Num modelo de $Q_{n,m}$ a sequência $X_0,\dots,X_n=Y_m,Y_{m-1},\dots,Y_0$ é um traço de
    $I$ até $E$ com **exatamente** $n+m$ transições. Por isso $\mathsf{SAT}(Q_{n,m})$ só depende de $n+m$: na tabela,
    cada anti-diagonal tem sempre a mesma cor. É esta a razão pela qual o algoritmo da secção
    *"Model-Checking usando interpolantes e invariantes"* pode avançar incrementando **um só** índice de cada vez:
    um par por cada valor de $n+m$ basta para cobrir todos os comprimentos.

    O BMC fixa um máximo para $n$ e $m$; a verificação ilimitada exige uma **aproximação finita** de
    $\forall n,m\cdot\mathsf{SAT}(Q_{n,m})=\emptyset$, tal como a indução: esse é o tema dos notebooks seguintes.
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## O dual $\Sigma^\top$ e o Facto

    $U_m$ **é** o traço de $m$ transições de $\Sigma^\top$: no código, `dual.traco(m)` usa o mesmo método que
    `sf.traco(n)`, apenas com $E$ como condição inicial e $B$ como transição. A tabela seguinte enumera, com
    $\mathsf{SAT}^+$ sobre a variável do topo, alguns estados acessíveis de $\Sigma$ (modelos de $R_n$) e alguns
    estados acessíveis de $\Sigma^\top$ (modelos de $U_m$), que são os estados **inseguros** de $\Sigma$.
    """)
    return


@app.cell
def _(K_ui, dual, sf):
    _lin = [f"| {k} | {' '.join(topos(sf, k)) or '—'} | {' '.join(topos(dual, k)) or '—'} |"
            for k in range(min(K_ui.value, 4) + 1)]
    mo.md("| $k$ | acessíveis em $\\Sigma$ ($\\mathsf{top}(R_k)$) | acessíveis em $\\Sigma^\\top$ = inseguros em $\\Sigma$ ($\\mathsf{top}(U_k)$) |\n"
          "|---|---|---|\n" + "\n".join(_lin)
          + "\n\n(no máximo 6 estados por célula; em domínios infinitos a enumeração é parcial)")
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Invariantes de $T$ e de $B\equiv T^{-1}$

    $R$ e $U$ são os **menores** predicados que verificam, respetivamente,

    * $I\land\neg R$ **unsat** e $R\land T\land\neg R'$ **unsat** ($R$ é invariante de $\Sigma$);
    * $E\land\neg U$ **unsat** e $U\land T^{-1}\land\neg U'$ **unsat** ($U$ é invariante de $\Sigma^\top$).

    Como $T(s,r)\equiv B(r,s)$, $\;P$ é invariante de $T$ sse $\neg P$ é invariante de $B$. Verifique com
    predicados à escolha (sintaxe Z3 sobre as variáveis do SFOTS escolhido):
    """)
    return


@app.cell
def _(EXEMPLOS, ex_ui):
    _sug = ["x >= 0", "And(x >= 0, Or(on, x == 0))", "And(a > 0, b > 0)", "And(a > 0, b > 0)", "x != 7"]
    P_ui = mo.ui.text(value=_sug[list(EXEMPLOS).index(ex_ui.value)], label="P", full_width=True)
    P_ui
    return (P_ui,)


@app.cell
def _(P_ui, sf):
    def _pred(texto):
        amb = {n: getattr(z3, n) for n in ("And", "Or", "Not", "Implies", "If", "BoolVal")}
        amb.update(True_=z3.BoolVal(True))
        return lambda s: eval(texto, amb, dict(s))

    def _unsat(*fs):
        s = z3.Solver()
        s.set("timeout", 5000)
        s.add(*fs)
        return s.check() == z3.unsat

    try:
        _P = _pred(P_ui.value)
        _s, _t = sf.clone(0, "p"), sf.clone(1, "p")
        _invT = _unsat(_P(_s), sf.T(_s, _t), z3.Not(_P(_t)))
        _invB = _unsat(z3.Not(_P(_s)), sf.B(_s, _t), z3.Not(z3.Not(_P(_t))))
        _I = _unsat(sf.I(_s), z3.Not(_P(_s)))
        _E = _unsat(_P(_s), sf.E(_s))
        _out = mo.md(f"""
    | condição | resultado |
    |---|---|
    | $P\\land T\\land\\neg P'$ unsat ($P$ invariante de $T$) | {'✅' if _invT else '❌'} |
    | $\\neg P\\land B\\land\\neg(\\neg P)'$ unsat ($\\neg P$ invariante de $B$) | {'✅' if _invB else '❌'} |
    | $I\\to P$ | {'✅' if _I else '❌'} |
    | $P\\land E$ unsat | {'✅' if _E else '❌'} |

    {'As duas primeiras linhas coincidem, como prevê o resultado. ' if _invT == _invB else ''}
    {'Com as quatro condições, $P$ é um **limite superior indutivo** de $R$ disjunto de $E$: o SFOTS é seguro.' if all([_invT, _I, _E]) else ''}
    """)
    except Exception as _e:
        _out = mo.md(f"Erro a interpretar $P$: `{_e}`")
    _out
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Aproximações

    Para domínios infinitos, $R$ e $U$ são limites de sequências infinitas e em geral não têm descrição finita
    computável. Há duas alternativas:

    * **aproximações inferiores** $R_n\subseteq R$, $U_m\subseteq U$ — uma interseção prova que $\Sigma$ é
      **inseguro** (é o que a tabela de $Q_{n,m}$ faz);
    * **aproximações superiores** invariantes $\overline R\supseteq R$, $\overline U\supseteq U$ — se
      $\overline R\land\overline U$ é `unsat`, $\Sigma$ é **seguro** (ver também `cap3/cap3_sfots_frontend.py`).

    Os interpolantes de Craig, no notebook seguinte, são a forma de construir aproximações superiores a partir
    de provas de que um $Q_{n,m}$ é `unsat`.
    """)
    return


if __name__ == "__main__":
    app.run()
