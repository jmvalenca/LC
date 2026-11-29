import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import z3

    return mo, z3


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Capítulo 3 (2ª parte) — verificação por indução: 0-, 1- e $k$-indução

    Este notebook acompanha as secções *"Verificação FOTS em traços não-limitados"*,
    *"Indução Simples"*, **Exemplo (E)** e *"$k$-Indução"*.

    Dado um FOTS $\Sigma\equiv\langle X,\mathsf{init},\mathsf{trans}\rangle$ e um predicado $P$, quer-se
    provar a propriedade de segurança $\Sigma\models G\,P$. As aproximações à $\infty$-indução são

    $$
    0\text{-indução}\;\Rightarrow\;1\text{-indução}\;\Rightarrow\;\cdots\;\Rightarrow\;k\text{-indução}\;\Rightarrow\;\infty\text{-indução}\;\Leftrightarrow\;\Sigma\models G\,P
    $$

    Todas são codificadas como problemas SMT por contradição: cada condição é uma fórmula que tem de
    ser `unsat`. Uma resposta `sat` dá um modelo (um contra-exemplo **à prova**, que pode não ser
    um contra-exemplo **à propriedade**).
    """)
    return


@app.cell
def _(z3):
    class FOTS:
        def __init__(self, X, init, trans):
            self.X, self.init, self.trans = X, init, trans

        def estado(self, tag):
            return {v: z3.Const(f"{v}_{tag}", s) for v, s in self.X.items()}

    def verifica(*fs):
        """Devolve (True, None) se a conjunção é unsat; (False, modelo) caso contrário."""
        s = z3.Solver()
        s.add(*fs)
        r = s.check()
        if r == z3.unsat:
            return True, None
        if r == z3.sat:
            return False, s.model()
        return None, None

    def val(m, S):
        return [{v: m.eval(x, model_completion=True) for v, x in s.items()} for s in S]

    return FOTS, val, verifica


@app.cell
def _(val, verifica, z3):
    def inducao_0(fots, P):
        x = fots.estado(0)
        ok, m = verifica(z3.Not(P(x)))
        return [("¬P(x) unsat", ok, val(m, [x]) if m else None)]

    def k_inducao(fots, P, k):
        """Condições da k-indução (k ≥ 1). Devolve lista (nome, ok, contra-exemplo)."""
        X = [fots.estado(i) for i in range(k + 1)]
        res = []
        # (a) para j = 0..k-1:  init(X0) ∧ trans(X0,X1) ∧ … ∧ trans(X_{j-1},X_j) ∧ ¬P(X_j)
        for j in range(k):
            f = [fots.init(X[0])] + [fots.trans(X[i], X[i + 1]) for i in range(j)] + [z3.Not(P(X[j]))]
            ok, m = verifica(*f)
            res.append((f"(a) j={j}", ok, val(m, X[:j + 1]) if m else None))
        # (b)  ⋀_{i<k} P(X_i) ∧ trans(X_i,X_{i+1})  ∧ ¬P(X_k)
        f = [z3.And(P(X[i]), fots.trans(X[i], X[i + 1])) for i in range(k)] + [z3.Not(P(X[k]))]
        ok, m = verifica(*f)
        res.append(("(b) passo", ok, val(m, X) if m else None))
        return res

    def inducao_1(fots, P):
        return k_inducao(fots, P, 1)

    def menor_k(fots, P, K):
        """Procura o menor k ≤ K para o qual a k-indução prova G P.
        Pára se alguma condição (a) falhar: então há um contra-exemplo real."""
        for k in range(1, K + 1):
            r = k_inducao(fots, P, k)
            if any(ok is False for (n, ok, _) in r if n.startswith("(a)")):
                return k, "contra-exemplo", r
            if all(ok for (_, ok, _) in r):
                return k, "provado", r
        return K, "inconclusivo", r

    return inducao_0, inducao_1, k_inducao, menor_k


@app.cell
def _():
    def mostra(res):
        linhas = ["| condição | unsat? | modelo (contra-exemplo à prova) |", "|---|---|---|"]
        for nome, ok, cex in res:
            c = "" if cex is None else " → ".join(
                "(" + ", ".join(f"{v}={x}" for v, x in s.items()) + ")" for s in cex)
            linhas.append(f"| {nome} | {'✅' if ok else '❌'} | {c} |")
        return "\n".join(linhas)

    return (mostra,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Exemplo (E)

    ```
    assert (a > 0) and (b > 0)
    0: while (a != b):
          if a > b then a = a - b
          elif a < b then b = b - a
    1: stop
    ```

    $\mathsf{init}(a,b,c)\equiv(a>0)\land(b>0)\land(c=0)$ e

    $$
    \mathsf{trans}\equiv\left\{\begin{array}{l}
    (a=b)\land(c=0)\land(a'=a)\land(b'=b)\land(c'=1)\;\lor\\
    (a>b)\land(c=0)\land(a'+b=a)\land(b'=b)\land(c'=0)\;\lor\\
    (a<b)\land(c=0)\land(b'+a=b)\land(a'=a)\land(c'=0)\;\lor\\
    (c=1)\land(c'=1)\land(a'=a)\land(b'=b)
    \end{array}\right.
    $$

    Propriedade de segurança: $\tau\equiv(a>0)\land(b>0)$. A 1-indução consiste em provar a
    inconsistência de

    * $\mathsf{init}(a,b,c)\land((a\le0)\lor(b\le0))$
    * $\mathsf{trans}(a,b,c,a',b',c')\land(a>0)\land(b>0)\land((a'\le0)\lor(b'\le0))$
    """)
    return


@app.cell
def _(FOTS, z3):
    def initE(s):
        return z3.And(s["a"] > 0, s["b"] > 0, s["c"] == 0)

    def transE(s, t):
        a, b, c, a_, b_, c_ = s["a"], s["b"], s["c"], t["a"], t["b"], t["c"]
        return z3.Or(
            z3.And(a == b, c == 0, a_ == a, b_ == b, c_ == 1),
            z3.And(a > b, c == 0, a_ + b == a, b_ == b, c_ == 0),
            z3.And(a < b, c == 0, b_ + a == b, a_ == a, c_ == 0),
            z3.And(c == 1, c_ == 1, a_ == a, b_ == b),
        )

    fotsE = FOTS({"a": z3.IntSort(), "b": z3.IntSort(), "c": z3.IntSort()}, initE, transE)

    def tau(s):
        return z3.And(s["a"] > 0, s["b"] > 0)

    return fotsE, tau


@app.cell
def _(fotsE, inducao_0, inducao_1, mo, mostra, tau):
    mo.md(f"""
    ### 0-indução de $\\tau$

    {mostra(inducao_0(fotsE, tau))}

    A 0-indução falha (é demasiado forte: exige $\\tau$ em **todos** os estados).

    ### 1-indução de $\\tau$

    {mostra(inducao_1(fotsE, tau))}

    As duas condições são `unsat`: **$\\Sigma\\models G\\,\\tau$**.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Outras propriedades do mesmo programa (escolha uma). Repare que uma propriedade verdadeira pode
    não ser provada por 1-indução, porque o passo indutivo considera **todos** os pares de estados,
    incluindo estados inalcançáveis.
    """)
    return


@app.cell
def _(mo, z3):
    props_E = {
        "(a > 0) ∧ (b > 0)": lambda s: z3.And(s["a"] > 0, s["b"] > 0),
        "c = 1 → a = b": lambda s: z3.Implies(s["c"] == 1, s["a"] == s["b"]),
        "c = 1 → a > 0": lambda s: z3.Implies(s["c"] == 1, s["a"] > 0),
        "(c = 0) ∨ (c = 1)": lambda s: z3.Or(s["c"] == 0, s["c"] == 1),
        "a > 1  (falsa)": lambda s: s["a"] > 1,
    }
    pE_ui = mo.ui.dropdown(options=list(props_E), value="c = 1 → a > 0", label="P")
    kE_ui = mo.ui.slider(1, 6, value=1, label="k", show_value=True)
    mo.hstack([pE_ui, kE_ui])
    return kE_ui, pE_ui, props_E


@app.cell
def _(fotsE, k_inducao, kE_ui, mo, mostra, pE_ui, props_E):
    _r = k_inducao(fotsE, props_E[pE_ui.value], kE_ui.value)
    _ok = all(ok for _, ok, _ in _r)
    mo.md(f"**{kE_ui.value}-indução de `{pE_ui.value}`**\n\n{mostra(_r)}\n\n"
          + ("**Provado.**" if _ok else "**Não provado** com este $k$."))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > Com `c = 1 → a > 0` a 1-indução falha no passo: o estado inalcançável
    > $(a,b,c) = (0,0,0)$ satisfaz $P$ e transita para $(0,0,1)$, que não satisfaz.
    > Mas $\mathsf{init}$ obriga a $a,b>0$ — o remédio é **reforçar** a propriedade
    > (por exemplo para $\tau\land P$), ou usar $k$-indução: com $k=2$ a prova já resulta, porque
    > um estado $(a,a,1)$ com $a\le 0$ só pode ser atingido a partir de si próprio (que viola $P$) ou de $(a,a,0)$, e $(a,a,0)$ com
    > $a\le 0$ não tem antecessores.

    ## $k$-indução

    Para $k+1$ cópias $X^{(0)},\dots,X^{(k)}$ das variáveis, são inconsistentes:

    $$
    \text{(a)}\quad \mathsf{init}(X^{(0)})\land\bigwedge_{i=0}^{j-1}\mathsf{trans}(X^{(i)},X^{(i+1)})\land\neg P(X^{(j)})\qquad j=0,\dots,k-1
    $$

    $$
    \text{(b)}\quad \Big(\bigwedge_{i=0}^{k-1}P(X^{(i)})\land\mathsf{trans}(X^{(i)},X^{(i+1)})\Big)\land\neg P(X^{(k)})
    $$

    * `sat` em alguma condição (a) — **contra-exemplo real** a partir de um estado inicial;
    * (a) `unsat` e (b) `sat` — a prova falhou com este $k$ (o modelo pode começar num estado inalcançável).

    ### Exemplo: troca de variáveis

    Estado $(x,y)$, $\mathsf{init}\equiv(x=0)\land(y=1)$, $\mathsf{trans}\equiv(x'=y)\land(y'=x)$ e
    $P\equiv x\ge 0$. A 1-indução falha ($x\ge0$ não diz nada sobre $y$), mas a 2-indução resulta:
    $P(X^{(0)})\land P(X^{(1)})$ dá $x\ge0$ e $y\ge0$.

    ### Exemplo: contador

    $\mathsf{init}\equiv x=0$, $\mathsf{trans}\equiv x'=x+1$ e $P\equiv x\neq -1$. A propriedade é
    verdadeira, mas a cadeia $-k-1,\dots,-2,-1$ refuta a $k$-indução **para todo o $k$**.
    Reforçando para $P^\ast\equiv x\ge 0$ a 1-indução resulta.
    """)
    return


@app.cell
def _(FOTS, z3):
    def _swap_init(s):
        return z3.And(s["x"] == 0, s["y"] == 1)

    def _swap_trans(s, t):
        return z3.And(t["x"] == s["y"], t["y"] == s["x"])

    fots_swap = FOTS({"x": z3.IntSort(), "y": z3.IntSort()}, _swap_init, _swap_trans)

    def _cont_init(s):
        return s["x"] == 0

    def _cont_trans(s, t):
        return t["x"] == s["x"] + 1

    fots_cont = FOTS({"x": z3.IntSort()}, _cont_init, _cont_trans)

    exemplos_k = {
        "troca: x ≥ 0": (fots_swap, lambda s: s["x"] >= 0),
        "troca: x ≤ 1": (fots_swap, lambda s: s["x"] <= 1),
        "troca: x + y = 1": (fots_swap, lambda s: s["x"] + s["y"] == 1),
        "troca: x = 0  (falsa)": (fots_swap, lambda s: s["x"] == 0),
        "contador: x ≠ -1": (fots_cont, lambda s: s["x"] != -1),
        "contador: x ≥ 0": (fots_cont, lambda s: s["x"] >= 0),
        "contador: x ≠ 5  (falsa)": (fots_cont, lambda s: s["x"] != 5),
    }
    return (exemplos_k,)


@app.cell
def _(exemplos_k, mo):
    ex_ui = mo.ui.dropdown(options=list(exemplos_k), value="troca: x ≥ 0", label="exemplo")
    K_ui = mo.ui.slider(1, 10, value=6, label="k máximo", show_value=True)
    mo.hstack([ex_ui, K_ui])
    return K_ui, ex_ui


@app.cell
def _(K_ui, ex_ui, exemplos_k, menor_k, mo, mostra):
    _fots, _P = exemplos_k[ex_ui.value]
    _k, _estado, _r = menor_k(_fots, _P, K_ui.value)
    _msg = {"provado": f"**Provado por {_k}-indução** (e não por nenhum $k$ menor).",
            "contra-exemplo": f"**Contra-exemplo real** encontrado na condição (a) com $k={_k}$.",
            "inconclusivo": f"**Inconclusivo** até $k={_k}$."}[_estado]
    mo.md(f"{_msg}\n\n{mostra(_r)}")
    return


if __name__ == "__main__":
    app.run()
