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
    # Capítulo 3 (2ª parte) — *Safety* FOTS: estados acessíveis, estados proibidos e limites superiores indutivos

    Este notebook acompanha as secções *"Safety First Order Transition Systems (SFOTS)"* e
    *"Limites superiores indutivos"*.

    Um SFOTS é $\Sigma_{T,X}\equiv\langle I, T, E\rangle$: estados iniciais $I$, transição $T$ e
    estados de erro $E$. As sequências

    $$
    \left\{\begin{array}{l}R_0(x)\equiv I(x)\\ R_k(x)\equiv\exists y\cdot R_{k-1}(y)\land T(y,x)\end{array}\right.
    \qquad
    \left\{\begin{array}{l}U_0(x)\equiv E(x)\\ U_m(x)\equiv\exists y\cdot U_{m-1}(y)\land T^{-1}(y,x)\end{array}\right.
    $$

    descrevem os estados acessíveis em exatamente $k$ passos e os estados proibidos em exatamente $m$
    passos; $R\leftrightarrow\bigvee_k R_k$ e $U\leftrightarrow\bigvee_m U_m$.
    O sistema é **seguro** sse $R_k\land U_m$ é `unsat` para todos os $k,m\ge 0$.

    Os quantificadores existenciais são eliminados com as táticas `qe2`/`qe` do Z3 (em LIA a eliminação de
    quantificadores é sempre possível, mas a fórmula pode crescer muito).
    """)
    return


@app.cell
def _(z3):
    class SFOTS:
        """⟨I, T, E⟩ sobre as variáveis X = {nome: sort}. I, E: estado -> fórmula; T: (s, t) -> fórmula."""

        def __init__(self, X, I, T, E):
            self.X, self.I, self.T, self.E = X, I, T, E
            self.x = self.estado("")          # as variáveis "livres" x

        def estado(self, tag):
            return {v: z3.Const(f"{v}{tag}", s) for v, s in self.X.items()}

        def subst(self, f, de, para):
            return z3.substitute(f, *[(de[v], para[v]) for v in self.X])

    def elimina(vs, f):
        """∃ vs · f  sem quantificadores (qe + simplificação)."""
        g = z3.Goal()
        g.add(z3.Exists(vs, f))
        # qe2 (eliminação guiada por modelos) produz fórmulas bastante mais compactas do que qe
        r = z3.OrElse(z3.Then("qe2", "ctx-solver-simplify"),
                      z3.Then("qe", "ctx-solver-simplify"))(g)
        return z3.simplify(z3.Or([z3.And(*sg) for sg in r]))

    def valida(f):
        s = z3.Solver()
        s.add(z3.Not(f))
        return s.check() == z3.unsat

    def unsat(*fs):
        s = z3.Solver()
        s.add(*fs)
        return s.check() == z3.unsat

    return SFOTS, elimina, unsat, valida


@app.cell
def _(elimina, valida, z3):
    def imagem(sf, P, inversa=False):
        """∃y · P(y) ∧ T(y,x)  (ou T⁻¹(y,x) ≡ T(x,y)), como fórmula nas variáveis x."""
        y = sf.estado("_y")
        Py = sf.subst(P, sf.x, y)
        Tyx = sf.T(sf.x, y) if inversa else sf.T(y, sf.x)
        return elimina(list(y.values()), z3.And(Py, Tyx))

    def sequencia(sf, base, K, inversa=False):
        """Devolve [S_0,...] e o índice em que a união estabiliza (ou None)."""
        S = [z3.simplify(base)]
        for k in range(1, K + 1):
            S.append(imagem(sf, S[-1], inversa))
            if valida(z3.Implies(S[-1], z3.Or(S[:-1]))):     # S_k ⊆ S_0 ∪ … ∪ S_{k-1}
                return S, k
        return S, None

    return (sequencia,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Exemplo (E) como SFOTS

    ```
    assert (a > 0) and (b > 0)
    0: while (a != b):
          if a > b then a = a - b
          elif a < b then b = b - a
    1: stop
    ```

    $I\equiv(a>0)\land(b>0)\land(c=0)$ e

    $$
    T\equiv\left\{\begin{array}{l}
    (a=b)\land(c=0)\land(a'=a)\land(b'=b)\land(c'=1)\;\lor\\
    (a>b)\land(c=0)\land(a'+b=a)\land(b'=b)\land(c'=0)\;\lor\\
    (a<b)\land(c=0)\land(b'+a=b)\land(a'=a)\land(c'=0)\;\lor\\
    (c=1)\land(c'=1)\land(a'=a)\land(b'=b)
    \end{array}\right.
    $$

    Escolha o predicado de erro:

    * $E_1\equiv(a\le 0)\lor(b\le 0)$ — a negação de $\tau\equiv(a>0)\land(b>0)$ (seguro);
    * $E_2\equiv(c=1)\land(a\neq b)$ — o programa termina com $a\neq b$ (seguro);
    * $E_3\equiv(c=1)\land(a>2)$ — termina com $\mathrm{mdc}>2$ (inseguro: por exemplo $a=b=3$).
    """)
    return


@app.cell
def _(mo):
    erro_ui = mo.ui.radio(options=["E1: a ≤ 0 ∨ b ≤ 0", "E2: c = 1 ∧ a ≠ b", "E3: c = 1 ∧ a > 2"],
                          value="E1: a ≤ 0 ∨ b ≤ 0", label="predicado de erro")
    K_ui = mo.ui.slider(1, 6, value=4, label="K (passos máximos)", show_value=True)
    mo.hstack([erro_ui, K_ui])
    return K_ui, erro_ui


@app.cell
def _(SFOTS, erro_ui, z3):
    def I_E(s):
        return z3.And(s["a"] > 0, s["b"] > 0, s["c"] == 0)

    def T_E(s, t):
        a, b, c, a_, b_, c_ = s["a"], s["b"], s["c"], t["a"], t["b"], t["c"]
        return z3.Or(
            z3.And(a == b, c == 0, a_ == a, b_ == b, c_ == 1),
            z3.And(a > b, c == 0, a_ + b == a, b_ == b, c_ == 0),
            z3.And(a < b, c == 0, b_ + a == b, a_ == a, c_ == 0),
            z3.And(c == 1, c_ == 1, a_ == a, b_ == b),
        )

    erros = {
        "E1: a ≤ 0 ∨ b ≤ 0": lambda s: z3.Or(s["a"] <= 0, s["b"] <= 0),
        "E2: c = 1 ∧ a ≠ b": lambda s: z3.And(s["c"] == 1, s["a"] != s["b"]),
        "E3: c = 1 ∧ a > 2": lambda s: z3.And(s["c"] == 1, s["a"] > 2),
    }
    X = {"a": z3.IntSort(), "b": z3.IntSort(), "c": z3.IntSort()}
    sf = SFOTS(X, I_E, T_E, erros[erro_ui.value])
    return (sf,)


@app.cell
def _(K_ui, mo, sequencia, sf):
    R, kR = sequencia(sf, sf.I(sf.x), K_ui.value)
    U, kU = sequencia(sf, sf.E(sf.x), K_ui.value, inversa=True)

    def curto(f, lim=300):
        t = " ".join(str(f).split())
        return t if len(t) <= lim else t[:lim] + " …"

    def tabela(S, nome):
        return (f"| {nome} | fórmula |\n|---|---|\n"
                + "\n".join(f"| ${nome}_{{{i}}}$ | `{curto(f)}` |" for i, f in enumerate(S)))

    mo.md(f"""
    ### Estados acessíveis

    {tabela(R, 'R')}

    {'União estabiliza em k = ' + str(kR) + ': $R \\leftrightarrow R_0\\lor\\dots\\lor R_{' + str(kR - 1) + '}$ (calculado exatamente).' if kR else 'A união não estabilizou até K.'}

    ### Estados proibidos

    {tabela(U, 'U')}

    {'União estabiliza em m = ' + str(kU) + '.' if kU else 'A união não estabilizou até K.'}
    """)
    return R, U, kR, kU


@app.cell
def _(R, U, kR, kU, mo, unsat):
    _K = min(len(R), len(U))
    _cab = "| k \\ m | " + " | ".join(str(m) for m in range(len(U))) + " |\n|" + "---|" * (len(U) + 1)
    _lin = [f"| {k} | " + " | ".join("✅" if unsat(R[k], U[m]) else "❌" for m in range(len(U))) + " |"
            for k in range(len(R))]
    _todos = all(unsat(r, u) for r in R for u in U)
    if not _todos:
        _concl = "Como cada $R_k$ e $U_m$ é calculado exatamente, este é um contra-exemplo **definitivo**."
    elif kR:
        _concl = "Como $R$ foi calculado exatamente e é fechado para $T$, basta $R\\land U_0$ ser `unsat`: a segurança está **provada**."
    elif kU:
        _concl = "Como $U$ foi calculado exatamente, basta $R_0\\land U$ ser `unsat`: a segurança está **provada**."
    else:
        _concl = "Nenhuma das uniões estabilizou: o resultado só vale para os $k, m$ testados."
    mo.md(f"""
    ### $R_k\\land U_m$ é `unsat`?  (✅ = unsat)

    {_cab}
    {chr(10).join(_lin)}

    **{'Nenhum estado acessível é proibido (até aos limites)' if _todos else 'Existe um estado acessível e proibido: o sistema é inseguro'}.** {_concl}
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Quando uma das uniões estabiliza (por exemplo $R \leftrightarrow R_0\lor R_1$), o conjunto $R$ fica
    calculado **exatamente**. Como $R$ é fechado para $T$, um estado acessível e proibido levaria a um
    estado acessível em $E$; logo basta verificar que $R\land E$ é `unsat`. O caso de $U$ é dual
    ($I\land U$ `unsat`).

    ## Limites superiores indutivos

    Em geral $R$ e $U$ não são computáveis. Procuram-se predicados $\overline R$ e $\overline U$ tais que

    1. $I\to\overline R$ e $\;\overline R(x)\land T(x,y)\to\overline R(y)$ ($\overline R$ indutivo para $T$);
    2. $E\to\overline U$ e $\;\overline U(x)\land T^{-1}(x,y)\to\overline U(y)$ ($\overline U$ indutivo para $T^{-1}$);
    3. $\overline R\land\overline U$ é `unsat`.

    Então $R_k\subseteq\overline R$ e $U_m\subseteq\overline U$ para todos os $k,m$, e o SFOTS é seguro.
    Experimente candidatos (sintaxe Python/Z3 sobre `a`, `b`, `c`):
    """)
    return


@app.cell
def _(mo):
    Rbar_ui = mo.ui.text(value="And(a > 0, b > 0)", label="R̄", full_width=True)
    Ubar_ui = mo.ui.text(value="Or(a <= 0, b <= 0)", label="Ū", full_width=True)
    mo.vstack([Rbar_ui, Ubar_ui])
    return Rbar_ui, Ubar_ui


@app.cell
def _(Rbar_ui, Ubar_ui, mo, sf, unsat, z3):
    def pred(texto):
        amb = {n: getattr(z3, n) for n in ("And", "Or", "Not", "Implies", "If")}
        return lambda s: eval(texto, amb, dict(s))

    try:
        _Rb, _Ub = pred(Rbar_ui.value), pred(Ubar_ui.value)
        _x, _y = sf.estado("_0"), sf.estado("_1")
        _cond = {
            "I → R̄": unsat(sf.I(_x), z3.Not(_Rb(_x))),
            "R̄ indutivo para T": unsat(_Rb(_x), sf.T(_x, _y), z3.Not(_Rb(_y))),
            "E → Ū": unsat(sf.E(_x), z3.Not(_Ub(_x))),
            "Ū indutivo para T⁻¹": unsat(_Ub(_x), sf.T(_y, _x), z3.Not(_Ub(_y))),
            "R̄ ∧ Ū unsat": unsat(_Rb(_x), _Ub(_x)),
        }
        _txt = ("| condição | verifica-se? |\n|---|---|\n"
                + "\n".join(f"| {k} | {'✅' if v else '❌'} |" for k, v in _cond.items())
                + ("\n\n**Os limites provam que o SFOTS é seguro.**" if all(_cond.values())
                   else "\n\n**Os limites não provam a segurança** (o que não significa que o sistema seja inseguro)."))
    except Exception as _e:
        _txt = f"Erro a interpretar os predicados: `{_e}`"
    mo.md(_txt)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Sugestões para experimentar:

    * com $E_1$: $\overline R\equiv(a>0)\land(b>0)$ e $\overline U\equiv(a\le0)\lor(b\le0)$ funcionam;
    * com $E_2$: $\overline R\equiv(a>0)\land(b>0)\land((c=1)\to(a=b))$ e $\overline U\equiv E_2$… é $\overline U$ indutivo para $T^{-1}$?
      Experimente também $\overline U \equiv \neg\overline R$;
    * com $E_3$ nenhum par de limites pode funcionar, porque o sistema é inseguro.
    """)
    return


if __name__ == "__main__":
    app.run()
