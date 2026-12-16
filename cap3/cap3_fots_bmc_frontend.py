import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import marimo as mo
    import z3
    from cap3_fots_bmc_backend import FOTS, Phi, bmc, initC, simula, transC


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Capítulo 3 (2ª parte) — FOTS, BTL e *Bounded Model Checking*

    Este notebook acompanha as secções *"Sistemas de Transição de 1ª Ordem"*, *"BTL (de novo)"*,
    *"Bounded Model Checking"* e os **Exemplos (C)** e **(D)**.

    Um FOTS é um tuplo $\langle T, X, \mathsf{init}, \mathsf{trans}\rangle$: $T$ é a teoria SMT de base,
    $X$ o vetor de variáveis de estado, $\mathsf{init}(X)$ o predicado dos estados iniciais e
    $\mathsf{trans}(X,X')$ a relação de transição.

    Na implementação um estado é um dicionário `{nome: variável z3}`; cada cópia
    $\alpha_i$ das variáveis $X$ é criada por `fots.estado(i)`. Os predicados
    `init`, `trans` e as proposições atómicas da BTL são funções Python sobre esses dicionários.
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Exemplo (C)

    ```
    assert (z >= 0)
    0: while z > 0:
    1:     z = z - 1
    2: stop
    ```

    Teoria LIA; variáveis $z$ e o *program counter* $c$, ambas `Int`.

    $$\mathsf{init}(z,c)\equiv(c=0)\land(z\ge 0)$$

    $$
    \mathsf{trans}(z,c,z',c')\equiv
    \left\{\begin{array}{l}
    (c=0)\land(z=0)\land(c'=2)\land(z'=z)\;\lor\\
    (c=0)\land(z>0)\land(c'=1)\land(z'=z)\;\lor\\
    (c=1)\land(z>0)\land(c'=0)\land(z'=z-1)\;\lor\\
    (c=2)\land(c'=2)\land(z'=z)
    \end{array}\right.
    $$
    """)
    return


@app.cell
def _():
    fotsC = FOTS({"z": z3.IntSort(), "c": z3.IntSort()}, initC, transC, "Exemplo (C)")
    return (fotsC,)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Simulação simbólica

    Um traço de $n$ estados é uma solução de
    $\mathsf{init}(\alpha_0)\land\bigwedge_{i<n-1}\mathsf{trans}(\alpha_i,\alpha_{i+1})$.
    Fixando o valor inicial de $z$ o solver "executa" o programa.
    """)
    return


@app.cell
def _():
    z0_ui = mo.ui.slider(0, 6, value=3, label="z inicial", show_value=True)
    n_sim_ui = mo.ui.slider(2, 16, value=10, label="n (estados)", show_value=True)
    mo.hstack([z0_ui, n_sim_ui])
    return n_sim_ui, z0_ui


@app.cell
def _(fotsC, n_sim_ui, z0_ui):
    _tr = simula(fotsC, n_sim_ui.value, lambda S: S[0]["z"] == z0_ui.value)
    mo.md("| i | z | c |\n|---|---|---|\n"
          + "\n".join(f"| {i} | {e['z']} | {e['c']} |" for i, e in enumerate(_tr)))
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## BTL sobre FOTS e codificação em SMT

    As proposições atómicas são predicados da teoria $T$. Um traço limitado da classe $(n,k)$ é
    $\alpha\equiv(\alpha_0,\dots,\alpha_{n-1})$ com a transição de fecho $\alpha_{n-1}\to\alpha_k$.
    Os estados visitados a partir da posição $i$ são $i, i+1,\dots,n-1$ e depois
    $k,\dots,i-1$ (se $i>k$): no máximo $n$ posições distintas. A codificação $[\![\phi]\!]_i$ de
    "$\alpha^{(i)}\models\phi$" segue diretamente a semântica do texto:

    * $[\![p]\!]_i \equiv p(\alpha_i)$, $\;[\![X\phi]\!]_i\equiv[\![\phi]\!]_{\mathsf{next}(i)}$;
    * $[\![\phi\,U\,\varphi]\!]_i \equiv \bigvee_{j}\big([\![\varphi]\!]_{p_j}\land\bigwedge_{l<j}[\![\phi]\!]_{p_l}\big)$,
      em que $p_0=i,p_1,\dots$ são as posições visitadas a partir de $i$;
    * $[\![F\phi]\!]_i\equiv\bigvee_j[\![\phi]\!]_{p_j}$, $\;[\![G\phi]\!]_i\equiv\bigwedge_j[\![\phi]\!]_{p_j}$.

    As fórmulas são tuplos: `("p", f)` com `f` uma função do estado, `("not",φ)`, `("imp",φ,ψ)`,
    `("and",φ,ψ)`, `("or",φ,ψ)`, `("X",φ)`, `("U",φ,ψ)`, `("F",φ)`, `("G",φ)`.
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## *Bounded Model Checking*

    $$
    \alpha\in\Sigma_{(n,k)}\equiv \mathsf{init}(\alpha_0)\land\bigwedge_{i=1}^{n-1}\mathsf{trans}(\alpha_{i-1},\alpha_i)\land\mathsf{trans}(\alpha_{n-1},\alpha_k)
    \qquad
    \Phi\equiv(\alpha\in\Sigma_{(n,k)})\land\neg(\alpha\models\phi)
    $$

    * `unsat` — $\Sigma_{(n,k)}\models\phi$: nenhum traço da classe $(n,k)$ viola $\phi$;
    * `sat` — o modelo é um **contra-exemplo**, e então $\Sigma\not\models\phi$.

    O algoritmo testa valores crescentes de $n$ e, para cada $n$, todos os $k<n$.
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Exemplo (D)

    A propriedade de terminação é $\phi\equiv F(c=2)$. Como $c\in\{0,1,2\}$,
    $\neg\phi\equiv G((c=0)\lor(c=1))$.

    Escolha também outras propriedades para ver contra-exemplos.
    """)
    return


@app.cell
def _():
    propriedades = {
        "F (c = 2)": ("F", ("p", lambda s: s["c"] == 2)),
        "G (z ≥ 0)": ("G", ("p", lambda s: s["z"] >= 0)),
        "G (c = 2 → z = 0)": ("G", ("imp", ("p", lambda s: s["c"] == 2), ("p", lambda s: s["z"] == 0))),
        "G (z > 0)  (falsa)": ("G", ("p", lambda s: s["z"] > 0)),
        "(c ≠ 2) U (z = 0)": ("U", ("not", ("p", lambda s: s["c"] == 2)), ("p", lambda s: s["z"] == 0)),
        "G (c = 1 → X (c = 0))": ("G", ("imp", ("p", lambda s: s["c"] == 1), ("X", ("p", lambda s: s["c"] == 0)))),
        "F (z = 5)  (falsa)": ("F", ("p", lambda s: s["z"] == 5)),
    }
    prop_ui = mo.ui.dropdown(options=list(propriedades), value="F (c = 2)", label="φ")
    N_ui = mo.ui.slider(1, 12, value=8, label="n máximo", show_value=True)
    mo.hstack([prop_ui, N_ui])
    return N_ui, prop_ui, propriedades


@app.cell
def _(N_ui, fotsC, prop_ui, propriedades):
    cex, registo = bmc(fotsC, propriedades[prop_ui.value], N_ui.value)
    if cex is None:
        _txt = (f"Todas as {len(registo)} instâncias $(n,k)$ com $n\\le{N_ui.value}$ são `unsat`: "
                f"$\\Sigma_{{(n,k)}}\\models$ **{prop_ui.value}**.")
    else:
        _n, _k, _tr = cex
        _txt = (f"**Contra-exemplo** na classe $(n,k)=({_n},{_k})$:\n\n| i | z | c |\n|---|---|---|\n"
                + "\n".join(f"| {i}{' ↺' if i == _k else ''} | {e['z']} | {e['c']} |"
                            for i, e in enumerate(_tr))
                + f"\n\n(o último estado transita para a posição {_k}, marcada com ↺)")
    mo.md(_txt)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### A fórmula $\Phi(n)$ do texto

    No texto supõe-se que o traço tem um laço no último estado
    ($\alpha_{n+1}=\alpha_n$, classe $(n)$):

    $$
    \Phi(n)\equiv \mathsf{init}(z_0,c_0)\land\bigwedge_{i=0}^{n}\mathsf{trans}(z_i,c_i,z_{i+1},c_{i+1})
    \land(z_{n+1}=z_n)\land(c_{n+1}=c_n)\land\bigwedge_{i=0}^{n}\big((c_i=0)\lor(c_i=1)\big)
    $$

    Comparamos com a versão **sem** o fecho do laço (só um prefixo finito do traço): aí o *solver*
    encontra sempre um prefixo que ainda não terminou (basta $z_0$ grande), o que **não** é um
    contra-exemplo de $F(c=2)$. É por isso que o BMC exige traços limitados (com o *loop*).
    """)
    return


@app.cell
def _(fotsC):
    _linhas = []
    for _n in range(1, 9):
        _r1, _ = Phi(fotsC, _n, True)
        _r2, _z = Phi(fotsC, _n, False)
        _linhas.append(f"| {_n} | `{_r1}` | `{_r2}` (z₀ = {_z[0] if _z else '-'}) |")
    mo.md("| n | Φ(n) com laço | só prefixo |\n|---|---|---|\n" + "\n".join(_linhas))
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    **Conclusão.** $\Phi(n)$ é `unsat` para todos os $n$ testados: em nenhum traço limitado
    o programa deixa de terminar. Mas, como se discute no texto, isso só garante
    $\Sigma_{(n,k)}\models\phi$ para os $n$ testados — não garante $\Sigma\models\phi$.
    Pelo contrário, um único `sat` (contra-exemplo) refuta a propriedade em todo o $\Sigma$.
    """)
    return


if __name__ == "__main__":
    app.run()
