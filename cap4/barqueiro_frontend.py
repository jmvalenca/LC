import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")

with app.setup:
    import marimo as mo
    from itertools import product
    from barqueiro_backend import NOMES, bfs, bmc, chc, descreve, seguro_py, todas_solucoes


@app.cell
def _():
    mo.md(r"""
    ## O problema do barqueiro: lobo, cordeiro e couve

    Um barqueiro está na margem esquerda de um rio com um **lobo**, um
    **cordeiro** e uma **couve**. O barco leva o barqueiro e, no máximo,
    mais um item. Sem o barqueiro presente:

    * o lobo come o cordeiro;
    * o cordeiro come a couve.

    Pretende-se levar tudo para a margem direita.

    ### Modelação como sistema de transição (SFOTS)

    * **Estado:** quatro variáveis booleanas $b, l, c, v$ (barqueiro, lobo,
      cordeiro, couve). `False` é a margem esquerda e `True` a direita.
      São $2^4 = 16$ estados.
    * **Estado inicial:** $\neg b \wedge \neg l \wedge \neg c \wedge \neg v$.
    * **Transição:** o barqueiro muda sempre de margem ($b' = \neg b$). Cada
      item ou fica onde está, ou estava com o barqueiro e acompanha-o.
      Muda no máximo um item.
    * **Estados seguros:**
      $\neg(l = c \wedge c \neq b) \wedge \neg(c = v \wedge c \neq b)$.
    * **Objetivo:** $b \wedge l \wedge c \wedge v$.

    Procurar uma solução é procurar um caminho, só por estados seguros,
    do estado inicial até ao objetivo. Se o objetivo for tratado como
    "estado de erro", a solução é o **contraexemplo** que um verificador
    de modelos encontra.
    """)
    return


@app.cell
def _():
    mo.md(r"""
    ### Bounded Model Checking

    Para $k = 0, 1, 2, \dots$ desenrola-se a transição $k$ vezes e
    pergunta-se ao Z3 se

    $$
    \mathsf{init}(s_0) \wedge \bigwedge_{j<k} \mathsf{trans}(s_j, s_{j+1})
    \wedge \bigwedge_{j \le k} \mathsf{seguro}(s_j)
    \wedge \mathsf{objetivo}(s_k)
    $$

    é satisfazível. O primeiro $k$ com resposta `sat` é o comprimento da
    solução mínima. Cada resposta `unsat` anterior prova que não há
    solução mais curta.
    """)
    return


@app.cell
def _():
    k_min, traco, registo = bmc(15)
    mo.md(
        "| k | resultado |\n|---|---|\n"
        + "\n".join(f"| {k} | `{r}` |" for k, r in registo)
        + f"\n\n**Solução mínima: {k_min} travessias.**"
    )
    return (k_min,)


@app.cell
def _(k_min):
    solucoes = todas_solucoes(k_min)
    mo.md(
        f"Há **{len(solucoes)}** soluções de comprimento {k_min}:\n\n"
        + "\n\n".join(
            f"**Solução {n + 1}**\n\n"
            + "\n".join(f"{j + 1}. {p}" for j, p in enumerate(descreve(tr)))
            for n, tr in enumerate(solucoes))
    )
    return (solucoes,)


@app.cell
def _(solucoes):
    escolha = mo.ui.dropdown(
        options={f"Solução {n + 1}": n for n in range(len(solucoes))},
        value="Solução 1", label="Solução")
    escolha
    return (escolha,)


@app.cell
def _(escolha, k_min):
    passo = mo.ui.slider(0, k_min, value=0, label="Passo", show_value=True)
    mo.vstack([mo.md(f"### Visualização: solução {escolha.value + 1}"), passo])
    return (passo,)


@app.cell
def _(escolha, passo, solucoes):
    _tr = solucoes[escolha.value]
    _s = _tr[passo.value]
    _esq = [n for n, x in zip(NOMES, _s) if not x] or ["—"]
    _dir = [n for n, x in zip(NOMES, _s) if x] or ["—"]
    _acao = "estado inicial" if passo.value == 0 else descreve(_tr)[passo.value - 1]
    mo.md(
        f"*{_acao}*\n\n"
        "| margem esquerda | rio | margem direita |\n"
        "|:---:|:---:|:---:|\n"
        f"| {', '.join(_esq)} | {'barco →' if _s[0] else '← barco'} | {', '.join(_dir)} |"
    )
    return


@app.cell
def _():
    mo.md(r"""
    ### Alcançabilidade com CHC's (Spacer)

    A mesma pergunta pode pôr-se como um sistema de CHC's sobre um
    predicado incógnito $\mathit{Inv}(b,l,c,v)$:

    * $\forall x \cdot \mathsf{init}(x) \to \mathit{Inv}(x)$
    * $\forall x, x' \cdot \mathit{Inv}(x) \wedge \mathsf{trans}(x,x')
      \wedge \mathsf{seguro}(x') \to \mathit{Inv}(x')$
    * $\forall x \cdot \mathit{Inv}(x) \wedge \mathsf{objetivo}(x) \to \bot$

    Se o sistema for **`sat`**, o modelo de $\mathit{Inv}$ é um invariante
    indutivo que exclui o objetivo: o problema **não tem solução**.
    Se for **`unsat`**, o objetivo é alcançável.

    Comparam-se duas versões. Na original, o barqueiro pode trazer itens
    de volta. Na restringida, os itens só podem ir para a margem direita.
    """)
    return


@app.cell
def _():
    _r1, _ = chc(pode_trazer=True)
    _r2, _inv2 = chc(pode_trazer=False)

    def _concl(r):
        return "objetivo alcançável" if str(r) == "unsat" else "sem solução"

    mo.md(
        "| versão | resultado | conclusão |\n|---|---|---|\n"
        f"| pode trazer itens de volta | `{_r1}` | {_concl(_r1)} |\n"
        f"| só leva para a direita | `{_r2}` | {_concl(_r2)} |\n\n"
        f"Invariante obtido para a versão restringida:\n\n```\n{_inv2}\n```"
    )
    return


@app.cell
def _():
    mo.md(r"""
    ## Verificação independente (pesquisa em largura, sem Z3)

    Com apenas 16 estados, uma pesquisa em largura explícita confirma os
    resultados anteriores.
    """)
    return


@app.cell
def _():
    _n_seguros = sum(seguro_py(s) for s in product([False, True], repeat=4))
    mo.md(
        f"* estados seguros: **{_n_seguros}** de 16\n"
        f"* comprimento mínimo (versão original): **{bfs(True)}**\n"
        f"* comprimento mínimo (versão restringida): **{bfs(False)}**"
    )
    return


if __name__ == "__main__":
    app.run()
