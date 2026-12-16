import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import marimo as mo
    import z3
    from cap4_1_mc_interpolantes_backend import (
        interpolantes, mathsat_disponivel, model_check, sistemas, unsat,
    )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Capítulo 4 (1ª parte) — *Model-checking* com interpolantes e invariantes

    Este notebook implementa o algoritmo da secção *"Model-Checking usando interpolantes e invariantes"*.
    Dado um SFOTS $\Sigma\equiv\langle X,I,T,E\rangle$ com $\mathsf{SAT}(I\land E)=\emptyset$, quer-se provar que
    $Q_{n,m}\equiv R_n\land(X_n=Y_m)\land U_m$ é insatisfazível para todos os $n,m$. O algoritmo assenta em

    > **Resultado.** Se $C$ é invariante de $T$ e, para um par $(n,m)$, $R_n\to C(X_n)$ e $U_m\to\neg C(Y_m)$
    > são tautologias, então $Q_{n',m'}$ é insatisfazível para todos $n'\ge n$ e $m'\ge m$.

    (Prova: por indução, todos os $R_{n'}$ ficam contidos em $C$; como $\neg C$ é invariante de $B\equiv T^{-1}$,
    todos os $U_{m'}$ ficam contidos em $\neg C$; logo nunca se intersectam.)

    ### O algoritmo

    1. $n=m=0$, $R_0\equiv I$, $U_0\equiv E$.
    2. Se $Q_{n,m}$ é satisfazível: **unsafe**.
    3. Senão, $C\leftarrow$ interpolante de $\big(A\equiv R_n\land(X_n=Y_m),\;B\equiv U_m\big)$; tem-se $R_n\to C(X_n)$ e $U_m\to\neg C(Y_m)$.
    4. Se $C(X_n)\land T(X_n,X_{n+1})\land\neg C(X_{n+1})$ é `unsat`, $C$ é invariante: **safe**.
    5. Senão procura-se um majorante $S\supseteq C$ invariante e disjunto de $U_m$ (rotina abaixo); se existir: **safe**.
    6. Senão incrementa-se **um** dos índices ($R_{n+1}\equiv R_n\land T(X_n,X_{n+1})$ ou
       $U_{m+1}\equiv U_m\land B(Y_m,Y_{m+1})$) e volta-se a 2.

    **Rotina do majorante (passo 5).**
    (a) $S\leftarrow C$;
    (b) $A\equiv S(X_n)\land T(X_n,Y_m)$; se $A\land U_m$ é `sat`, a rotina falha;
    (c) $C^*(Y_m)\leftarrow$ interpolante de $(A,U_m)$;
    (d) se $C^*\land\neg S$ é `unsat`, $S$ é invariante — sucesso;
    (e) senão $S\leftarrow S\lor C^*$ e volta-se a (b). Como pode não terminar, impõe-se um limite de iterações.
    """)
    return


@app.cell
def _():
    INTERPOLANTES = interpolantes()     # inclui "MathSAT (refutação)" se a máquina tiver o MathSAT
    mo.md("**MathSAT:** executável encontrado nesta máquina; a opção *MathSAT (refutação)* foi acrescentada aos métodos." if mathsat_disponivel() else
          "**MathSAT:** não foi encontrado nesta máquina, por isso a opção não aparece. Basta pôr o executável `mathsat` (de mathsat.fbk.eu) na PATH ou indicar o caminho na variável de ambiente `MATHSAT`.")
    return (INTERPOLANTES,)


@app.cell
def _():
    SISTEMAS = sistemas()
    return (SISTEMAS,)


@app.cell
def _(INTERPOLANTES, SISTEMAS):
    sis_ui = mo.ui.dropdown(options=list(SISTEMAS), value=list(SISTEMAS)[0], label="SFOTS")
    itp_ui = mo.ui.dropdown(options=list(INTERPOLANTES), value=list(INTERPOLANTES)[0], label="interpolante")
    est_ui = mo.ui.radio(options=["alternada", "só n", "só m"], value="alternada", label="índice a incrementar", inline=True)
    it_ui = mo.ui.slider(2, 20, value=16, label="máx. iterações", show_value=True)
    maj_ui = mo.ui.slider(1, 20, value=14, label="máx. iterações do majorante", show_value=True)
    mo.vstack([mo.hstack([sis_ui, itp_ui]), mo.hstack([est_ui, it_ui, maj_ui])])
    return est_ui, it_ui, itp_ui, maj_ui, sis_ui


@app.cell
def _(INTERPOLANTES, SISTEMAS, est_ui, it_ui, itp_ui, maj_ui, sis_ui):
    sf = SISTEMAS[sis_ui.value]()
    try:
        veredicto, certificado, registo = model_check(sf, INTERPOLANTES[itp_ui.value], est_ui.value,
                                                     it_ui.value, maj_ui.value)
    except RuntimeError as _e:
        veredicto, certificado, registo = f"erro: {_e}", None, []

    def _curto(t, lim=220):
        t = " ".join(t.split())
        return t if len(t) <= lim else t[:lim] + " …"

    mo.md(f"## Resultado: **{veredicto}**\n\n| $n$ | $m$ | passo | |\n|---|---|---|---|\n"
          + "\n".join(f"| {n} | {m} | {p} | `{_curto(t)}` |" for n, m, p, t in registo))
    return certificado, sf, veredicto


@app.cell
def _(certificado, sf, veredicto):
    if veredicto == "safe":
        _S, _n, _m = certificado
        _Xn, _Ym = sf.clone("X", _n), sf.clone("Y", _m)
        _R = z3.And([sf.I(sf.clone("X", 0))] + [sf.T(sf.clone("X", i), sf.clone("X", i + 1)) for i in range(_n)])
        _U = z3.And([sf.E(sf.clone("Y", 0))] + [sf.T(sf.clone("Y", j + 1), sf.clone("Y", j)) for j in range(_m)])
        _p, _q = sf.clone("P", 0), sf.clone("P", 1)
        _curtos = all(unsat(z3.And([sf.I(sf.clone("X", 0))] + [sf.T(sf.clone("X", i), sf.clone("X", i + 1))
                                                               for i in range(k)]), sf.E(sf.clone("X", k)))
                      for k in range(_n + _m))
        _ok = {
            "S invariante: S ∧ T ∧ ¬S' unsat": unsat(sf.em(_S, _p), sf.T(_p, _q), z3.Not(sf.em(_S, _q))),
            f"R_{_n} → S(X_{_n})": unsat(_R, z3.Not(sf.em(_S, _Xn))),
            f"U_{_m} ∧ S(Y_{_m}) unsat": unsat(_U, sf.em(_S, _Ym)),
            f"sem traços de I a E com menos de {_n + _m} transições": _curtos,
        }
        _out = mo.md(f"""
    ### Verificação independente do certificado

    $S$ = `{_S}`

    | condição | |
    |---|---|
    """ + "\n".join(f"    | {k} | {'✅' if v else '❌'} |" for k, v in _ok.items()) + """

    As três primeiras linhas são as hipóteses do resultado (com $C\\leftarrow S$), que cobre todos os $Q_{n',m'}$ com
    $n'\\ge n$ e $m'\\ge m$. A última cobre os comprimentos menores. Como $\\mathsf{SAT}(Q_{n',m'})$ só depende de
    $n'+m'$ (notebook `cap4_1_acessibilidade_frontend.py`), isto prova $\\forall n',m'\\cdot\\mathsf{SAT}(Q_{n',m'})=\\emptyset$.
    """)
    elif veredicto == "unsafe":
        _out = mo.md("O par $(n,m)$ encontrado dá um contra-exemplo concreto: ver a tabela de $Q_{n,m}$ em "
                     "`cap4_1_acessibilidade_frontend.py`.")
    else:
        _out = mo.md("""
    ### Sem conclusão

    O algoritmo esgotou as iterações. No *contador par* o sistema é seguro, mas o invariante necessário
    ($x$ par) precisa do operador `mod`. Os interpolantes obtidos a partir de cada $Q_{n,m}$ descrevem um conjunto finito
    de pontos (o mais forte, e aqui também o do Spacer) ou excluem um conjunto finito (o mais fraco), e cada iteração
    só acrescenta mais um ponto. (O Spacer, aplicado diretamente às CHCs do sistema, encontra um invariante sem `mod`,
    $x\\ge0\\land x\\notin\\{1,3,5,7\\}$, porque o contador nunca desce:
    ver a 3ª parte.) É o fenómeno referido na *Nota* do texto: o
    processo pode não terminar.
    """)
    _out
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Comparação dos métodos

    A escolha do interpolante muda muito o comportamento:

    * o **mais forte** é $\exists\overline X_{n}\cdot R_n$ projetado no topo — o conjunto exato dos estados
      acessíveis em $n$ passos. A rotina do majorante torna-se então uma iteração para a frente do conjunto dos
      estados acessíveis; termina quando este estabiliza;
    * o **mais fraco** é a negação dos estados que atingem $E$ em exatamente $m$ passos; com $m=0$ é $\neg E$, que
      é invariante sempre que $E$ é "fechado para trás" (por exemplo no relógio com $E\equiv h>11\lor h<0$);
    * o **Spacer** devolve um interpolante intermédio, normalmente mais compacto;
    * o **MathSAT**, quando está instalado, extrai o interpolante da prova por refutação de $A\land B$, sem passar
      por CHCs. É também um interpolante intermédio, em geral diferente do do Spacer.

    A tabela seguinte corre todos os sistemas com todos os métodos disponíveis (estratégia alternada, 16 iterações,
    14 no majorante).
    """)
    return


@app.cell
def _():
    tudo_ui = mo.ui.run_button(label="Correr todos os sistemas")
    tudo_ui
    return (tudo_ui,)


@app.cell
def _(INTERPOLANTES, SISTEMAS, tudo_ui):
    mo.stop(not tudo_ui.value, mo.md("_Carregue no botão para correr a comparação._"))
    _lin = []
    for _nome, _mk in SISTEMAS.items():
        _cel = []
        for _f in INTERPOLANTES.values():
            try:
                _v, _c, _r = model_check(_mk(), _f, "alternada", 16, 14)
                _cel.append(f"{_v} ({len(_r)} passos)")
            except Exception as _e:
                _cel.append(f"erro: {_e}")
        _lin.append(f"| {_nome} | " + " | ".join(_cel) + " |")
    mo.md("| SFOTS | " + " | ".join(INTERPOLANTES) + " |\n|---" + "|---" * len(INTERPOLANTES) + "|\n"
          + "\n".join(_lin))
    return


if __name__ == "__main__":
    app.run()
