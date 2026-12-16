import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import marimo as mo
    import matplotlib.pyplot as plt
    from z3 import And, Not, Or, Solver, Xor
    from cap5_composicao_backend import (
        I, T_OFF, T_ON, bmc, compoe, contador, max_c, mixed_possivel, simula_composto,
        termostato, trans_manual,
    )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Capítulo 5 — Composição de autómatos híbridos: *Termostato* ⊗ *Contador*

    Um sistema híbrido $\mathcal H\equiv\mathcal A_0\otimes\mathcal A_1$ é formado por dois autómatos que
    partilham o conjunto de eventos $E$. Tudo o resto (modos, variáveis, relógios) é local.
    O estado do FOTS de $\mathcal H$ é o par $(\mathsf X_0,\mathsf X_1)$ e as transições são **sincronismos**:

    * duas transições só sincronizam se tiverem a **mesma duração**: $\mathsf{eqd}\equiv(\tau_0=\tau_1)$,
      ou, numericamente, $-\varepsilon\le\tau_0-\tau_1\le\varepsilon$;
    * duas transições discretas só sincronizam se tiverem o **mesmo evento**.

    $$
    \begin{array}{l}
    \mathsf{untimed}\equiv\bigvee_{e\in E}\mathsf{untimed}_{0,e}\land\mathsf{untimed}_{1,e}\\
    \mathsf{timed}\equiv\bigvee_{m\in Q_0}\bigvee_{n\in Q_1}\mathsf{timed}_{0,m}\land\mathsf{timed}_{1,n}\\
    \mathsf{mixed}\equiv\bigvee_{e,n}\mathsf{untimed}_{0,e}\land\mathsf{timed}_{1,n}\ \lor\ \bigvee_{e,m}\mathsf{timed}_{0,m}\land\mathsf{untimed}_{1,e}\\[4pt]
    \mathbf{trans}\equiv\mathsf{eqd}\land(\mathsf{untimed}\lor\mathsf{timed}\lor\mathsf{mixed})
    \end{array}
    $$

    Este notebook implementa esta construção de forma **genérica** (para quaisquer dois autómatos dados
    pelas suas transições específicas) e aplica-a ao termostato e ao contador.
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 1. Os dois autómatos

    Cada autómato é um objeto com: `estado(k)`, `init(X)`, `untimed(X, Y)` (dicionário evento → fórmula),
    `timed(X, Y)` (dicionário modo → fórmula) e o nome da sua variável de tempo.

    A **duração** das transições é um parâmetro, para se poderem comparar as hipóteses do capítulo:

    * `"livre"` — *untimed* com $t'-t\ge 0$ e *timed* com $t'-t>0$ (sem hipóteses);
    * `"zero"` — *untimed* com $t'=t$ e *timed* com $t'>t$ (a simplificação mais extrema);
    * `"latencia"` — *untimed* com $\lambda\le t'-t<\varepsilon$ e *timed* com $t'-t>2\varepsilon$.

    No termostato há ainda a opção `bilateral`, que usa a discretização de dois lados
    (válida porque $18\le x\le 22$ em todos os estados acessíveis):
    `OFF`: $-22(t'-t)\le 5(x'-x)\le-18(t'-t)$; `ON`: $3(t'-t)\le 5(x'-x)\le 7(t'-t)$.
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 2. A composição genérica

    `compoe(A0, A1, eps)` devolve as famílias de sincronismos `untimed`, `timed` e `mixed`
    (cada uma um dicionário nome → fórmula) e a relação $\mathbf{trans}$.
    Com `eps = 0` usa-se $\mathsf{eqd}\equiv(\tau_0=\tau_1)$; com `eps > 0` usa-se a versão com tolerância.
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 3. Quando é que os sincronismos `mixed` podem ocorrer?

    Para cada hipótese sobre as durações pergunta-se ao Z3 se **algum** sincronismo `mixed`
    (uma transição discreta de um autómato com uma contínua do outro) é satisfazível juntamente com $\mathsf{eqd}$.
    """)
    return


@app.cell
def _():
    mo.md(
        "| durações | eqd | mixed satisfazível? |\n|---|---|---|\n"
        f"| livre (untimed ≥ 0, timed > 0) | τ₀ = τ₁ | `{mixed_possivel('livre', 0)}` |\n"
        f"| zero (untimed = 0, timed > 0) | τ₀ = τ₁ | `{mixed_possivel('zero', 0)}` |\n"
        f"| latência (λ ≤ untimed < ε, timed > 2ε), ε = 0,1, λ = 0,01 | \\|τ₀ − τ₁\\| ≤ ε | "
        f"`{mixed_possivel('latencia', 0.1, lam=0.01, eps=0.1)}` |\n\n"
        "Nas duas últimas hipóteses nenhum `untimed` sincroniza com um `timed`, e "
        "$\\mathbf{trans}\\equiv\\mathsf{untimed}\\lor\\mathsf{timed}$."
    )
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 4. O FOTS do exemplo, escrito à mão, coincide com o gerado

    O capítulo escreve explicitamente os sete sincronismos com a hipótese `"zero"`
    ($\mathsf{untimed}_{init}$, $\mathsf{untimed}_{on}$, $\mathsf{untimed}_{off}$ e os quatro $\mathsf{timed}_{m,n}$),
    com $\mathsf Y\equiv\langle m,t,x,n,\tau,c\rangle$. Verifica-se com o Z3 que essa fórmula é equivalente à
    $\mathbf{trans}$ produzida por `compoe` (a disjunção exclusiva das duas é `unsat`).
    """)
    return


@app.cell
def _():
    H = compoe(termostato("zero"), contador("zero"))
    _Y, _Z = H.estado(0), H.estado(1)
    _s = Solver()
    _s.add(Xor(H.trans(_Y, _Z), trans_manual(_Y, _Z)))
    mo.md(f"`Xor(trans_gerado, trans_manual)` → **`{_s.check()}`**  (`unsat` = equivalentes)")
    return (H,)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 5. *Bounded model checking* do sistema composto

    Procura-se o menor traço até o termostato desligar pela segunda vez (o contador acompanha).
    """)
    return


@app.cell
def _(H):
    def _desligou_duas_vezes(S):
        trocas = [And(S[j][0]["modo"] == T_ON, S[j + 1][0]["modo"] == T_OFF) for j in range(len(S) - 1)]
        if len(trocas) < 2:
            return False
        return Or([And(trocas[i], trocas[j]) for i in range(len(trocas)) for j in range(i + 1, len(trocas))])

    _k, _tab = bmc(H, _desligou_duas_vezes)
    mo.md(f"Menor $k$ = **{_k}**\n\n{_tab}")
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 6. Invariantes

    Como os eventos são partilhados, os dois autómatos mudam sempre de modo ao mesmo tempo, e os relógios
    avançam juntos. Prova-se por 1-indução que

    $$I \equiv (m \simeq n)\land(\tau=t)\land(0\le c\le t)\land(18\le x\le 22)$$

    é um invariante indutivo, onde $m\simeq n$ significa "mesmo nome de modo". Daí resulta que os
    sincronismos $\mathsf{timed}_{\mathtt{OFF},\mathtt{ON}}$ e $\mathsf{timed}_{\mathtt{ON},\mathtt{OFF}}$ nunca são usados
    (verifica-se também com o Z3).
    """)
    return


@app.cell
def _(H):
    _Y, _Z = H.estado("a"), H.estado("b")
    _s0, _s1 = Solver(), Solver()
    _s0.add(H.init(_Y), Not(I(_Y)))
    _s1.add(I(_Y), H.trans(_Y, _Z), Not(I(_Z)))
    _linhas = [f"| $\\mathbf{{init}}\\land\\neg I$ | `{_s0.check()}` |",
               f"| $I\\land\\mathbf{{trans}}\\land\\neg I'$ | `{_s1.check()}` |"]
    for _nome, _f in H.sincronismos(_Y, _Z)["timed"].items():
        _s = Solver()
        _s.add(I(_Y), _f)
        _linhas.append(f"| $I\\ \\land$ `{_nome}` | `{_s.check()}` |")
    mo.md("| verificação | resultado |\n|---|---|\n" + "\n".join(_linhas))
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 7. Quanta energia pode ser consumida?

    Na trajetória exata (ligar a 19, desligar a 21) a fonte de calor está ligada cerca de 80 % do tempo.
    Mesmo aproveitando a liberdade das guardas (ligar logo abaixo de 19, desligar só em 22) não se passa
    muito além disso.

    No modelo discretizado pergunta-se ao Z3 (com `Optimize`) qual o maior valor de $c$ que se pode
    atingir em $t = 10$ com $K$ transições. A resposta mede a perda de precisão da discretização:
    com a discretização de um só lado o aquecimento pode ser arbitrariamente lento e $c$ aproxima-se
    de $t$; com a discretização bilateral o majorante fica muito mais próximo do valor real — mas continua
    acima dele, como deve acontecer numa sobre-aproximação.
    """)
    return


@app.cell
def _():
    ts_sim, xs_sim, cs_sim = simula_composto()
    c_max_real = simula_composto(desliga=22.0)[2][-1]
    _fig, _ax = plt.subplots(figsize=(9, 3.2))
    _ax.plot(ts_sim, xs_sim, label="x (termostato)")
    _ax2 = _ax.twinx()
    _ax2.plot(ts_sim, cs_sim, color="tab:green", label="c (contador)")
    _ax2.plot(ts_sim, ts_sim, color="gray", ls=":", lw=1, label="c = t")
    _ax.set_xlabel("t = τ")
    _ax.set_ylabel("x")
    _ax2.set_ylabel("c")
    _fig.legend(loc="upper left", bbox_to_anchor=(0.08, 0.95))
    _fig.tight_layout()
    _fig
    return c_max_real, cs_sim


@app.cell
def _():
    sK = mo.ui.slider(4, 16, value=10, label="K (máx. transições)", show_value=True)
    sK
    return (sK,)


@app.cell
def _(c_max_real, cs_sim, sK):
    mo.md(
        f"| modelo | maior $c$ em $t=10$ |\n|---|---|\n"
        f"| trajetória exata, política 19/21 | {cs_sim[-1]:.3f} |\n"
        f"| trajetória exata, política 19/22 (liga logo que pode, desliga só em 22) | {c_max_real:.3f} |\n"
        f"| discretização de um só lado (capítulo) | {max_c(False, sK.value)} |\n"
        f"| discretização bilateral | {max_c(True, sK.value)} |"
    )
    return


if __name__ == "__main__":
    app.run()
