import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")

with app.setup:
    import marimo as mo
    import z3
    import time
    from pdr_lia_backend import PDR, concretiza, conj, e_modelo, exemplos, spacer


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Um PDR didático sobre CHC's com aritmética linear de inteiros (LIA)

    Este notebook acompanha o Capítulo 4 (3ª parte), secção *"CHCs e o algoritmo PDR"*; o PDR proposicional
    está na secção *"Property Directed Reachability (PDR)"* da 2ª parte.
    Mostra como um sistema de CHC's **lineares** (um predicado no corpo de cada cláusula) é resolvido
    por um algoritmo do tipo **PDR/IC3**, com os *frames* à vista. É uma versão muito simplificada do
    que o **Spacer** (z3) faz.

    **Sistema de CHC's** (abordagem orientada às pré-condições). Para cada ramo $(\ell,\ell')$ do CFA
    junta-se a transição e a guarda numa relação
    $\tau_{\ell,\ell'}(\mathsf{X},\mathsf{X}') \equiv \mathsf{T}_\ell(\mathsf{X},\mathsf{X}')\land\mathsf{sw}_{\ell,\ell'}(\mathsf{X}')$:

    $$\mathtt{True}\to P_{\mathsf{system}}(\mathsf{X})\qquad
    P_\ell(\mathsf{X})\land\tau_{\ell,\ell'}(\mathsf{X},\mathsf{X}')\to P_{\ell'}(\mathsf{X}')\qquad
    P_{\mathsf{error}}(\mathsf{X})\to\mathtt{False}$$

    A pós-condição $\varphi$ de `stop` é tratada com um ramo `stop → error` de guarda $\neg\varphi$.

    **Frames.** Para cada local $\ell$ mantém-se $F_0(\ell)\subseteq F_1(\ell)\subseteq\dots\subseteq F_N(\ell)$.
    Cada $F_i(\ell)$ é uma conjunção de **lemas** e sobre-aproxima os estados que chegam a $\ell$ em
    $\le i$ passos. $F_i(\mathsf{system}) = \mathtt{True}$ e $F_0(\ell)=\mathtt{False}$ para $\ell\neq\mathsf{system}$.

    **Ciclo.**

    1. **Obrigação de prova** $(s,\ell',i)$: o cubo $s$ em $\ell'$ tem de ser excluído de $F_i(\ell')$.
       Começa-se com $(\mathtt{True},\mathsf{error},N)$.
    2. **Bloqueio.** Para cada ramo $(\ell,\ell')$ pergunta-se ao SMT se
       $F_{i-1}(\ell)\land\tau_{\ell,\ell'}\land s'$ é satisfazível.
       * **SAT** — do modelo tira-se um **predecessor**: um cubo em $\ell$, nova obrigação de nível $i-1$.
         Uma obrigação em `system` é um **contra-exemplo** (o sistema de CHC's não tem modelo).
       * **UNSAT** em todos os ramos — aprende-se o lema $\neg g$ em $F_i(\ell')$, com $g\supseteq s$ **generalizado**.
    3. **Propagação.** Um lema de $F_i(\ell')$ passa para $F_{i+1}(\ell')$ se continuar a valer depois de um passo.
       Se $F_i = F_{i+1}$ em todos os locais, esse frame é um **modelo** das CHC's (um invariante indutivo).

    **O que muda com inteiros.** O espaço de estados é infinito, por isso:

    * o predecessor não pode ser um estado concreto. Usa-se **MBP** (*model-based projection*):
      elimina-se $\mathsf{X}'$ de $\tau\land s'$ guiado pelo modelo, o que dá um cubo de (des)igualdades
      lineares que cobre infinitos estados;
    * a generalização trabalha sobre desigualdades: cada $e_1 = e_2$ é partida em $e_1\le e_2$ e $e_1\ge e_2$,
      e retiram-se os literais desnecessários. (O Spacer usa também interpolação via lemas de Farkas.)
    * a **terminação não é garantida**: o resultado pode ser `sat`, `unsat` ou `unknown`.
    """)
    return


@app.cell
def _():
    EX = exemplos()
    ex_ui = mo.ui.dropdown(list(EX), value=list(EX)[0], label="Exemplo")
    mbp_ui = mo.ui.checkbox(value=True, label="predecessores por MBP (desligado: um estado concreto)")
    gen_ui = mo.ui.checkbox(value=True, label="generalizar os lemas (retirar literais)")
    n_ui = mo.ui.slider(2, 14, value=10, label="número máximo de frames N", show_value=True)
    mo.vstack([mo.md("### Parâmetros"), ex_ui, mbp_ui, gen_ui, n_ui])
    return EX, ex_ui, gen_ui, mbp_ui, n_ui


@app.cell(hide_code=True)
def _(EX, ex_ui):
    S = EX[ex_ui.value]
    mo.md(
        f"**Programa:** `{S.programa}`\n\n**Ramos e relações $\\tau_{{\\ell,\\ell'}}$:**\n\n```\n"
        + "\n".join(f"{a:>6} → {b:<6} {t}" for (a, b), t in S.ramos.items())
        + "\n```"
    )
    return (S,)


@app.cell
def _(S, gen_ui, mbp_ui, n_ui):
    pdr = PDR(S, generalizar=gen_ui.value, usar_mbp=mbp_ui.value, max_N=n_ui.value)
    _t0 = time.time()
    resultado, testemunha = pdr.resolve()
    tempo = time.time() - _t0
    res_spacer, inv_spacer = spacer(S)
    return inv_spacer, pdr, res_spacer, resultado, tempo, testemunha


@app.cell(hide_code=True)
def _(S, inv_spacer, pdr, res_spacer, resultado, tempo, testemunha):
    _txt = [f"## Resultado: **{resultado}**",
            f"N = {pdr.N}, {pdr.passos} obrigações tratadas, {tempo:.2f} s. "
            f"O Spacer dá **{res_spacer}** para o mesmo sistema."]
    _extra = []
    if resultado == "sat":
        _txt.append("Existe modelo: o CFA é **seguro**. Interpretação dos predicados (o último frame):")
        _txt.append("```\n" + "\n".join(f"P_{l}(X) ≡ {testemunha[l]}" for l in S.locais) + "\n```")
        _txt.append(f"Verificação independente de que é um modelo das CHC's: **{e_modelo(S, testemunha)}**.")
    elif resultado == "unsat":
        _txt.append("Não existe modelo: `error` é alcançável. Caminho: `" + " → ".join(testemunha) + "`")
        _est = concretiza(S, testemunha)
        if _est:
            _txt.append("_Cada linha dá os valores das variáveis à entrada do local._")
            _extra.append(mo.ui.table(_est, selection=None))
    else:
        _txt.append("O algoritmo **não convergiu** dentro dos limites. Veja no registo a sequência "
                    "de lemas: cada um exclui só uma parte de um conjunto infinito de estados.")
    if inv_spacer and resultado != "sat":
        _txt.append("Modelo encontrado pelo Spacer:\n```\n"
                    + "\n".join(f"P_{l}(X) ≡ {inv_spacer[l]}" for l in S.locais) + "\n```")
    mo.vstack([mo.md("\n\n".join(_txt))] + _extra)
    return


@app.cell(hide_code=True)
def _(S, pdr):
    _frames = [{"local": l, "nível": k, "lema": str(z3.simplify(z3.Not(conj(c))))}
               for l in S.locais for c, k in sorted(pdr.lemas[l], key=lambda p: p[1])]
    mo.accordion({
        f"Registo do algoritmo ({len(pdr.log)} linhas)":
            mo.ui.table(pdr.log, selection=None, page_size=25),
        f"Lemas no fim ({len(_frames)}). F_i(ℓ) é a conjunção dos lemas de ℓ com nível ≥ i":
            mo.ui.table(_frames, selection=None, page_size=25) if _frames else mo.md("_sem lemas_"),
    })
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## O que observar

    | exemplo | MBP + generalização | sem MBP | sem generalização |
    |---|---|---|---|
    | 1. contador | **sat** (N = 3) | unknown | sat |
    | 2. contador sem `n ≥ 0` | **unsat**: `n < 0` chega a `stop` com `x = 0 ≠ n` | unknown | unsat |
    | 3. passo 2 | **unsat** (N = 6): `x = 0, 2, 4, 6` | unknown | unsat |
    | 4. duas velocidades | **sat**: `P_do ≡ x ≤ y` | unknown | unknown |
    | 5. transferência | **unknown** (o Spacer dá sat) | unknown | unknown |

    1. **Sem MBP nada converge**, nem os exemplos inseguros. Cada obrigação é um único estado
       (`x = 2 ∧ n = 3`), e em cada frame `stop` tem infinitos estados maus a um passo de `error`.
       O algoritmo bloqueia-os um a um até esgotar o orçamento de obrigações.
    2. **Generalização (exemplo 4).** O cubo a bloquear em `do` é `x > y ∧ x ≥ 100`. Retirando
       `x ≥ 100` fica o lema `x ≤ y`, que é indutivo. Sem generalização, o algoritmo aprende
       `¬(x > y ∧ x ≥ 100)`, depois `¬(x > y + 1 ∧ x = 99)`, … e recua uma iteração do ciclo
       por frame: teria de percorrer as 100 iterações.
    3. **Divergência (exemplo 5).** O invariante é `x + y = n ∧ y ≥ 0`. Este PDR aprende
       `¬(y = 0 ∧ x ≠ n)`, `¬(y = 1 ∧ x ≠ n − 1)`, `¬(y = 2 ∧ x ≠ n − 2)`, … sem nunca chegar à
       igualdade. Retirar literais não chega para *inventar* `x + y = n`. O Spacer consegue
       porque generaliza com interpolação (lemas de Farkas) e com heurísticas globais sobre
       conjuntos de lemas.
    4. **Não-linearidade.** O MBP só existe para aritmética linear. É por isso que o exemplo da
       multiplicação, com o invariante `z + x·y = a·b`, só foi resolvido com *bit-vectors*
       (ver `chc_multiplicacao.py`).

    ## Simplificações em relação ao Spacer

    * Só CHC's lineares (um predicado no corpo). O Spacer trata as não-lineares (chamadas de
      procedimentos) com sub- e sobre-aproximações em simultâneo.
    * Não se usa indução relativa ($\neg s$ como hipótese no frame anterior), nem interpolação.
    * As obrigações são tratadas por uma pilha, sem fila de prioridade nem reutilização.
    """)
    return


if __name__ == "__main__":
    app.run()
