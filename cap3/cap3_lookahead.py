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
    # Capítulo 3 (2ª parte) — *look aheads*: propriedades de animação (*liveness*)

    Este notebook acompanha a secção *"Look aheads: propriedades de animação (liveness)"* e o resumo final.

    ```
    assert type(z) == int and z > 0
    0 : while z > 0
            z = z - 1
    1 : assert z == 0
    ```

    Quer-se provar $\Sigma\models F\,P$ com $P\equiv(c=1)\land(z=0)$ (o programa termina corretamente).
    A indução só se aplica a propriedades da forma $G\,\varphi$; por isso procura-se um *look ahead*
    $P^\ast$ tal que $\Sigma\models G\,P^\ast$ implique $\Sigma\models F\,P$.

    **Metodologia.**

    1. $P$ é um conjunto de **estados de paragem**: $P\land T\land\neg P'$ é `unsat`.
    2. Escolhe-se $P^\ast(X_0,\dots,X_k)$ que "olha" $k$ transições à frente e tal que
       $G\,P^\ast\Rightarrow F\,P$ — esta implicação usa propriedades da teoria (aqui: a ordem
       $<$ em $\mathbb{N}$ é bem fundada) e **não** é verificada pelo SMT.
    3. Prova-se $G\,P^\ast$ por indução:
       * base: $I(X_0)\land\bigwedge_{i<k}T(X_i,X_{i+1})\land\neg P^\ast(X_0,\dots,X_k)$ é `unsat`;
       * passo: $P^\ast(X_0,\dots,X_k)\land\bigwedge_{i\le k}T(X_i,X_{i+1})\land\neg P^\ast(X_1,\dots,X_{k+1})$ é `unsat`.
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
        s = z3.Solver()
        s.add(*fs)
        r = s.check()
        return (r == z3.unsat), (s.model() if r == z3.sat else None)

    def mostra_modelo(m, S):
        if m is None:
            return ""
        return " → ".join("(" + ", ".join(f"{v}={m.eval(x, model_completion=True)}" for v, x in s.items()) + ")"
                          for s in S)

    def paragem(fots, P):
        """P é indutivo: P(X) ∧ T(X,Y) ∧ ¬P(Y) unsat."""
        X, Y = fots.estado(0), fots.estado(1)
        ok, m = verifica(P(X), fots.trans(X, Y), z3.Not(P(Y)))
        return ok, mostra_modelo(m, [X, Y])

    def look_ahead(fots, Pstar, k):
        """Verifica G P* para um predicado P*(X_0..X_k) por indução. Devolve [(nome, ok, modelo)]."""
        X = [fots.estado(i) for i in range(k + 2)]
        base = [fots.init(X[0])] + [fots.trans(X[i], X[i + 1]) for i in range(k)] + [z3.Not(Pstar(*X[:k + 1]))]
        ok_b, m_b = verifica(*base)
        passo = ([Pstar(*X[:k + 1])] + [fots.trans(X[i], X[i + 1]) for i in range(k + 1)]
                 + [z3.Not(Pstar(*X[1:k + 2]))])
        ok_p, m_p = verifica(*passo)
        return [("base  I ∧ Tᵏ ∧ ¬P∗", ok_b, mostra_modelo(m_b, X[:k + 1])),
                ("passo P∗ ∧ Tᵏ⁺¹ ∧ ¬P∗'", ok_p, mostra_modelo(m_p, X))]

    def tabela(linhas):
        return ("| condição | unsat? | modelo |\n|---|---|---|\n"
                + "\n".join(f"| {n} | {'✅' if ok else '❌'} | {m} |" for n, ok, m in linhas))

    return FOTS, look_ahead, paragem, tabela


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## O FOTS

    Estado $(c,z)$ com $c\in\{0,1\}$, $z\in\mathbb{Z}$ (lógica `QF_LIA`); $I\equiv(c=0)\land(z>0)$ e

    $$
    T\equiv\left\{\begin{array}{l}
    (c=0)\land(z>0)\land(c'=0)\land(z'=z-1)\;\lor\\
    (c=0)\land(z=0)\land(c'=1)\land(z'=z)\;\lor\\
    (c=1)\land(c'=c)\land(z'=z)
    \end{array}\right.
    $$

    O *look ahead* com $k=1$ é

    $$P^\ast(c,z,c',z')\equiv(z>0)\land(z'<z)\;\lor\;(z=0)\land(z'=z)$$

    Como os inteiros positivos são bem fundados, $G\,P^\ast\to F(z=0)$.
    """)
    return


@app.cell
def _(FOTS, z3):
    def I(s):
        return z3.And(s["c"] == 0, s["z"] > 0)

    def T(s, t):
        c, z, c_, z_ = s["c"], s["z"], t["c"], t["z"]
        return z3.Or(
            z3.And(c == 0, z > 0, c_ == 0, z_ == z - 1),
            z3.And(c == 0, z == 0, c_ == 1, z_ == z),
            z3.And(c == 1, c_ == c, z_ == z),
        )

    fots = FOTS({"c": z3.IntSort(), "z": z3.IntSort()}, I, T)

    def P(s):
        return z3.And(s["c"] == 1, s["z"] == 0)

    def Pstar(s, t):
        return z3.Or(z3.And(s["z"] > 0, t["z"] < s["z"]),
                     z3.And(s["z"] == 0, t["z"] == s["z"]))

    return P, Pstar, fots


@app.cell
def _(P, Pstar, fots, look_ahead, mo, paragem, tabela):
    _ok, _m = paragem(fots, P)
    mo.md(f"""
    ### 1. $P$ é um conjunto de estados de paragem?

    $P\\land T\\land\\neg P'$ é `unsat`: {'✅' if _ok else '❌ ' + _m}

    ### 2. Indução para $G\\,P^\\ast$ (predicado binário, $k=1$)

    {tabela(look_ahead(fots, Pstar, 1))}

    Ambas as condições são `unsat`; logo $\\Sigma\\models G\\,P^\\ast$ e, pela boa fundação,
    $\\Sigma\\models F(z=0)$. Juntando o passo 1 (quando $z=0$ o programa transita para
    $c=1$ e fica em $P$), conclui-se $\\Sigma\\models F\\,P$.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Outros candidatos a *look ahead*

    O predicado $P^\ast$ tem de ser escolhido com cuidado. Experimente outros candidatos para o
    mesmo FOTS e veja que condição falha (sintaxe Z3 sobre `c0, z0, c1, z1, …`).

    * `z1 < z0` — falha no passo: no estado final $z$ deixa de decrescer;
    * `z1 <= z0` — a indução resulta, mas $G\,P^\ast$ **não** implica $F(z=0)$ ($z$ pode ficar
      parado): o passo 2 da metodologia não é verificado pelo SMT, tem de ser justificado à parte;
    * `Or(z1 < z0, z1 == 0)` — a indução resulta; porque é que aqui $G\,P^\ast$ ainda implica $F(z=0)$?
    * `And(z0 >= 0, Or(And(z0 > 0, z1 < z0), And(z0 == 0, z1 == z0)))` — com o limite inferior explícito.
    """)
    return


@app.cell
def _(mo):
    cand_ui = mo.ui.text(value="Or(And(z0 > 0, z1 < z0), And(z0 == 0, z1 == z0))",
                         label="P*(c0,z0,c1,z1)", full_width=True)
    cand_ui
    return (cand_ui,)


@app.cell
def _(cand_ui, fots, look_ahead, mo, tabela, z3):
    def _pstar(s, t):
        amb = {n: getattr(z3, n) for n in ("And", "Or", "Not", "Implies", "If")}
        return eval(cand_ui.value, amb, {"c0": s["c"], "z0": s["z"], "c1": t["c"], "z1": t["z"]})

    try:
        _txt = tabela(look_ahead(fots, _pstar, 1))
    except Exception as _e:
        _txt = f"Erro: `{_e}`"
    mo.md(_txt)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## *Look ahead* com $k=2$: o programa do Exemplo (C)

    No Exemplo (C) o ciclo usa dois locais (`0: while`, `1: z = z - 1`), por isso $z$ só decresce de
    **dois em dois** passos. O predicado binário anterior falha (na transição $0\to1$ o $z$ não
    muda), mas um *look ahead* de dois passos resulta:

    $$
    P^\ast(X_0,X_1,X_2)\equiv(z_0>0)\land(z_2<z_0)\;\lor\;(z_0=0)\land(z_2=z_0)
    $$

    com $I\equiv(c=0)\land(z\ge0)$ e a transição do Exemplo (C). A conclusão é $F(c=2)$.
    """)
    return


@app.cell
def _(FOTS, look_ahead, mo, tabela, z3):
    def _initC(s):
        return z3.And(s["c"] == 0, s["z"] >= 0)

    def _transC(s, t):
        z, c, z_, c_ = s["z"], s["c"], t["z"], t["c"]
        return z3.Or(
            z3.And(c == 0, z == 0, c_ == 2, z_ == z),
            z3.And(c == 0, z > 0, c_ == 1, z_ == z),
            z3.And(c == 1, z > 0, c_ == 0, z_ == z - 1),
            z3.And(c == 2, c_ == 2, z_ == z),
        )

    fotsC = FOTS({"z": z3.IntSort(), "c": z3.IntSort()}, _initC, _transC)

    def _P1(s, t):
        return z3.Or(z3.And(s["z"] > 0, t["z"] < s["z"]), z3.And(s["z"] == 0, t["z"] == s["z"]))

    def _P2(s, t, u):
        return z3.Or(z3.And(s["z"] > 0, u["z"] < s["z"]), z3.And(s["z"] == 0, u["z"] == s["z"]))

    mo.md(f"""
    **$k=1$** (predicado binário):

    {tabela(look_ahead(fotsC, _P1, 1))}

    **$k=2$** (predicado ternário):

    {tabela(look_ahead(fotsC, _P2, 2))}
    """)
    return


if __name__ == "__main__":
    app.run()
