import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import marimo as mo
    import time
    from pdr_bv_backend import PDR, compara, concretiza, e_modelo, exemplos, spacer


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Um PDR didático sobre CHC's com booleanos e *bit-vectors*

    Este notebook é o irmão de `pdr_lia_frontend.py`: o mesmo algoritmo **PDR/IC3** com os *frames* à vista,
    agora sobre CFA's cujas variáveis são booleanas ou *bit-vectors*. É o caso tratado na secção
    *"Property Directed Reachability (PDR)"* do Capítulo 4 (2ª parte), onde o PDR é apresentado para
    lógica proposicional; a ligação às CHC's está na 3ª parte, secção *"CHCs e o algoritmo PDR"*.

    **Sistema de CHC's** (abordagem orientada às pré-condições), exatamente como na versão LIA. Para cada ramo
    $(\ell,\ell')$ do CFA há uma relação $\tau_{\ell,\ell'}(\mathsf{X},\mathsf{X}')$:

    $$\mathtt{True}\to P_{\mathsf{system}}(\mathsf{X})\qquad
    P_\ell(\mathsf{X})\land\tau_{\ell,\ell'}(\mathsf{X},\mathsf{X}')\to P_{\ell'}(\mathsf{X}')\qquad
    P_{\mathsf{error}}(\mathsf{X})\to\mathtt{False}$$

    **Estados ao nível do *bit*.** Um *bit-vector* de $n$ bits é tratado como $n$ variáveis proposicionais.
    Os **átomos** são as variáveis booleanas e os bits `x[i]` de cada *bit-vector*; um **literal** é um átomo
    ou a sua negação; um **cubo** é uma conjunção de literais (por exemplo `x[3] ∧ ¬x[0] ∧ p`) e representa
    $2^k$ estados, em que $k$ é o número de átomos que não aparecem. Cada **lema** é a negação de um cubo, ou
    seja, uma cláusula. As relações $\tau$ continuam escritas com as operações de *bit-vectors* (`+`, comparações
    sem sinal, …); é o Z3 que as traduz para bits.

    **Frames e ciclo.** Iguais aos da versão LIA: $F_i(\ell)$ é a conjunção dos lemas de nível $\ge i$ e
    sobre-aproxima os estados que chegam a $\ell$ em $\le i$ passos; cada obrigação de prova $(s,\ell',i)$ ou é
    bloqueada com um lema, ou gera uma obrigação de nível $i-1$ num predecessor; a propagação empurra os lemas e
    pára quando $F_i = F_{i+1}$ em todos os locais.

    **As mesmas otimizações, adaptadas ao bit.**

    | versão LIA | esta versão | o que faz |
    |---|---|---|
    | predecessor por **MBP** (elimina $\mathsf{X}'$ guiado pelo modelo) | **levantamento** (*lifting*) do predecessor | do modelo $(x, x')$ de $F_{i-1}(\ell)\land\tau\land s'$ fica só a parte $c\subseteq x$ que garante a transição para $x'$: $c\land(\mathsf{X}'=x')\land\neg\tau$ é `unsat`. O cubo $c$ é obtido de um **núcleo de insatisfazibilidade** e depois minimizado |
    | generalização: igualdades partidas em $\le$ e $\ge$, retiram-se literais | generalização: **núcleo** das consultas de bloqueio, depois retiram-se literais | o cubo bloqueado encolhe enquanto continuar sem predecessores em $F_{i-1}$; o lema exclui mais estados |
    | empurrar o lema para o frame mais alto possível | igual | evita reaprender o mesmo lema em cada frame |
    | propagação e teste $F_i = F_{i+1}$ | igual | deteta o invariante indutivo |

    **O que muda em relação aos inteiros.** O espaço de estados é **finito**: o algoritmo termina sempre, desde
    que os limites de frames e de obrigações sejam suficientes, e responde `sat` ou `unsat`. As otimizações
    deixam de ser condição para convergir (na versão LIA, sem MBP nada converge) e passam a ser uma questão de
    **custo**: quantas obrigações e quantos lemas são precisos.
    """)
    return


@app.cell
def _():
    EX = exemplos()
    ex_ui = mo.ui.dropdown(list(EX), value=list(EX)[0], label="Exemplo")
    lev_ui = mo.ui.checkbox(value=True, label="levantar os predecessores (desligado: um estado concreto)")
    gen_ui = mo.ui.checkbox(value=True, label="generalizar os lemas (núcleo + retirar literais)")
    n_ui = mo.ui.slider(2, 30, value=16, label="número máximo de frames N", show_value=True)
    mo.vstack([mo.md("### Parâmetros"), ex_ui, lev_ui, gen_ui, n_ui])
    return EX, ex_ui, gen_ui, lev_ui, n_ui


@app.cell(hide_code=True)
def _(EX, ex_ui):
    S = EX[ex_ui.value]
    _tipos = ", ".join(f"{n}: {'bool' if t is bool else f'{t} bits'}" for n, t in S.variaveis.items())
    mo.md(
        f"**Programa:** `{S.programa}`\n\n**Variáveis:** {_tipos} "
        f"({2 ** len(S.atomos)} estados por local)\n\n"
        "**Ramos e relações $\\tau_{\\ell,\\ell'}$:**\n\n```\n"
        + "\n".join(f"{a:>6} → {b:<6} {' '.join(str(t).split())}" for (a, b), t in S.ramos.items())
        + "\n```"
    )
    return (S,)


@app.cell
def _(S, gen_ui, lev_ui, n_ui):
    pdr = PDR(S, generalizar=gen_ui.value, levantar=lev_ui.value, max_N=n_ui.value)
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
        _txt.append("```\n" + "\n".join(f"P_{l}(X) ≡ {' '.join(str(testemunha[l]).split())}" for l in S.locais)
                    + "\n```")
        _txt.append(f"Verificação independente de que é um modelo das CHC's: **{e_modelo(S, testemunha)}**.")
    elif resultado == "unsat":
        _txt.append("Não existe modelo: `error` é alcançável. Caminho: `" + " → ".join(testemunha) + "`")
        _est = concretiza(S, testemunha)
        if _est:
            _txt.append("_Cada linha dá os valores das variáveis à entrada do local "
                        "(os bit-vectors como inteiros sem sinal)._")
            _extra.append(mo.ui.table(_est, selection=None))
    else:
        _txt.append("O algoritmo **não terminou** dentro dos limites. Como o espaço de estados é finito, "
                    "basta aumentar o número máximo de frames.")
    if inv_spacer and resultado != "sat":
        _txt.append("Modelo encontrado pelo Spacer:\n```\n"
                    + "\n".join(f"P_{l}(X) ≡ {inv_spacer[l]}" for l in S.locais) + "\n```")
    mo.vstack([mo.md("\n\n".join(_txt))] + _extra)
    return


@app.cell(hide_code=True)
def _(S, pdr):
    _frames = [{"local": l, "nível": k, "lema": f"¬({S.texto(c)})"}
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
    ## Custo das otimizações

    A tabela seguinte corre o PDR em todos os exemplos com as quatro combinações de otimizações e regista o
    resultado, o número de frames, de obrigações tratadas e de lemas. Os números são calculados quando se
    carrega no botão; dependem dos modelos e dos núcleos que o Z3 devolve, por isso podem variar com a versão.
    """)
    return


@app.cell
def _():
    comparar_ui = mo.ui.run_button(label="Comparar as quatro combinações em todos os exemplos")
    comparar_ui
    return (comparar_ui,)


@app.cell
def _(EX, comparar_ui):
    mo.stop(not comparar_ui.value, mo.md("_Carregue no botão para calcular a tabela._"))
    _linhas = []
    for _nome, _S in EX.items():
        for _l in compara(_S):
            _linhas.append({
                "exemplo": _nome.split(" (")[0],
                "levantar": "sim" if _l["levantar"] else "não",
                "generalizar": "sim" if _l["generalizar"] else "não",
                "resultado": _l["resultado"],
                "N": _l["N"],
                "obrigações": _l["obrigações"],
                "lemas": _l["lemas"],
            })
    mo.ui.table(_linhas, selection=None, page_size=28)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## O que observar

    1. **A resposta não depende das otimizações.** Nas quatro combinações o resultado de cada exemplo é o mesmo;
       mudam o número de frames, de obrigações e de lemas. É a diferença essencial para a versão LIA.
    2. **Levantamento (exemplo 7).** O ramo `do → error` só olha para `j`. Sem levantamento, cada obrigação é
       um estado concreto `(j, d)` e, se também não se generalizar, aprende-se um lema por cada valor dos dados
       `d`. Com levantamento a obrigação é logo `j[0] ∧ j[1]`, que cobre os 8 valores de `d`. O levantamento
       só retira literais quando a transição ignora variáveis: num ramo determinista como `k' = k + 1` o
       predecessor de um estado é único e nada se pode retirar (exemplos 3 e 6).
    3. **Generalização ao bit (exemplos 1 e 6).** No exemplo 6 os estados maus são os 8 com `p ≠ k[0]`. Um lema
       generalizado como `¬(p ∧ ¬k[0])` exclui 4 deles de uma vez, e relaciona um booleano com **um bit** do
       contador, coisa que um lema sobre o valor inteiro de `k` não consegue dizer. No exemplo 1 o invariante
       `x ≤ 10` tem de ser dito com cláusulas sobre bits; por exemplo, `¬(x[3] ∧ x[2])` diz `x < 12`.
    4. **Generalizar demais.** A generalização é feita em relação a $F_{i-1}$. Nos frames baixos $F_{i-1}$ é
       muito forte, e o cubo pode encolher até um lema que só é verdade para poucos passos (no exemplo 1, um lema
       como `¬x[3]` deixa de valer quando o contador chega a 8). Um lema assim não é empurrado e o algoritmo
       precisa de mais frames até aprender os lemas indutivos. Sem generalização os lemas são mais fracos mas
       podem estabilizar mais cedo: compare a coluna N nas linhas com e sem generalização. O IC3 original
       evita isto com **generalização indutiva** (usa o próprio lema como hipótese no frame anterior), que
       este notebook, tal como o da versão LIA, não implementa.
    5. **Contra-exemplos (exemplos 2, 3 e 5).** O caminho devolvido é o mais curto: o PDR encontra o
       contra-exemplo no primeiro frame $N$ que o comporta. No exemplo 2 o erro é aritmético e só existe porque
       a soma dá a volta em 3 bits (`5 + 3 = 0`); na versão LIA o mesmo programa seria seguro.
    6. **Aritmética que dá a volta.** As comparações são sem sinal e a soma é modular. Um invariante como
       `x ≤ y` deixa de ser indutivo para `y := y + 2` assim que `y` pode dar a volta, mesmo que o seja nos
       inteiros.

    ## Diferenças em relação à versão LIA

    | | `pdr_lia` | `pdr_bv` |
    |---|---|---|
    | espaço de estados | infinito | finito ($2^n$ por local) |
    | terminação | não garantida (`unknown`) | garantida, com limites suficientes |
    | literais | (des)igualdades lineares | bits e booleanos |
    | predecessor | MBP | levantamento por núcleo de insatisfazibilidade |
    | generalização | retirar desigualdades | núcleo, depois retirar bits |
    | aritmética não linear | fora do alcance do MBP | sem restrições: o Z3 traduz tudo para bits |

    ## Simplificações em relação ao IC3/PDR de um *model checker*

    * Usa-se um solver novo em cada consulta, em vez de um solver incremental por frame.
    * Não há generalização indutiva nem contra-exemplos à generalização (CTG).
    * As obrigações são tratadas por uma pilha, sem fila de prioridade nem reutilização.
    * O levantamento fixa o sucessor concreto; a simulação ternária dos *model checkers* de *hardware* faz o
      mesmo trabalho sem chamar o solver.
    """)
    return


if __name__ == "__main__":
    app.run()
