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
def _(z3):
    class SFOTS:
        """Σ ≡ ⟨X, I, T, E⟩. X = {nome: sort}; I, E: estado -> fórmula; T: (s, t) -> fórmula."""

        def __init__(self, X, I, T, E, nome="Σ", prefixo="x"):
            self.X, self.I, self.T, self.E, self.nome, self.prefixo = X, I, T, E, nome, prefixo
            self._cache = {}

        def clone(self, i, prefixo=None):
            """next determinístico: o clone i é criado uma única vez."""
            p = self.prefixo if prefixo is None else prefixo
            if (p, i) not in self._cache:
                self._cache[(p, i)] = {v: z3.Const(f"{p.upper()}{i}.{v}", s) for v, s in self.X.items()}
            return self._cache[(p, i)]

        def B(self, s, t):
            """Transição inversa: B(s, t) ≡ T(t, s)."""
            return self.T(t, s)

        def dual(self):
            """Σ^⊤ ≡ ⟨Y, E, B, I⟩ (as variáveis Y são clones de X com outro prefixo)."""
            d = SFOTS(self.X, self.E, self.B, self.I, nome=self.nome + "^⊤", prefixo="y")
            d._cache = self._cache
            return d

        def traco(self, n, prefixo=None):
            """R_n ≡ I(X_0) ∧ T(X_0,X_1) ∧ … ∧ T(X_{n-1},X_n)  (traço de exatamente n transições)."""
            S = [self.clone(i, prefixo) for i in range(n + 1)]
            return z3.And([self.I(S[0])] + [self.T(S[i], S[i + 1]) for i in range(n)]), S

    def iguais(s, t):
        return z3.And([s[v] == t[v] for v in s])

    return SFOTS, iguais


@app.cell
def _(SFOTS, z3):
    def exemplos():
        INT, BOOL = z3.IntSort(), z3.BoolSort()

        def ex_1():
            # atribuição x ← x − 1:  T ≡ (x = x' + 1)
            return SFOTS({"x": INT}, lambda s: s["x"] == 5,
                         lambda s, t: s["x"] == t["x"] + 1,
                         lambda s: s["x"] < 0)

        def ex_A():
            def T(s, t):
                x, on, x_, on_ = s["x"], s["on"], t["x"], t["on"]
                return z3.Or(z3.And(on, x > 0, x_ == x - 1, on_ == on),
                             z3.And(on, x == 0, x_ == x, on_ == z3.Not(on)))
            return SFOTS({"x": INT, "on": BOOL}, lambda s: z3.And(s["x"] > 0, s["on"]), T,
                         lambda s: z3.And(s["x"] != 0, z3.Not(s["on"])))

        def euclides(E):
            def T(s, t):
                a, b, c, a_, b_, c_ = s["a"], s["b"], s["c"], t["a"], t["b"], t["c"]
                return z3.Or(z3.And(a == b, c == 0, a_ == a, b_ == b, c_ == 1),
                             z3.And(a > b, c == 0, a_ + b == a, b_ == b, c_ == 0),
                             z3.And(a < b, c == 0, b_ + a == b, a_ == a, c_ == 0),
                             z3.And(c == 1, c_ == 1, a_ == a, b_ == b))
            return lambda: SFOTS({"a": INT, "b": INT, "c": INT},
                                 lambda s: z3.And(s["a"] > 0, s["b"] > 0, s["c"] == 0), T, E)

        def saltos():
            return SFOTS({"x": INT}, lambda s: s["x"] == 0,
                         lambda s, t: z3.Or(t["x"] == s["x"] + 3, t["x"] == s["x"] - 2),
                         lambda s: s["x"] == 7)

        return {
            "Exemplo 1: x ← x − 1, I: x = 5, E: x < 0 (inseguro)": ex_1,
            "Exemplo A (3ª parte): contador com on/off (seguro)": ex_A,
            "Euclides, E: a ≤ 0 ∨ b ≤ 0 (seguro)": euclides(lambda s: z3.Or(s["a"] <= 0, s["b"] <= 0)),
            "Euclides, E: c = 1 ∧ a > 2 (inseguro)": euclides(lambda s: z3.And(s["c"] == 1, s["a"] > 2)),
            "Saltos +3/−2, I: x = 0, E: x = 7 (inseguro)": saltos,
        }

    EXEMPLOS = exemplos()
    return (EXEMPLOS,)


@app.cell(hide_code=True)
def _(mo):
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
def _(EXEMPLOS, mo):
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
def _(dual, iguais, sf, z3):
    def Q(n, m):
        """Q_{n,m} ≡ R_n ∧ (X_n = Y_m) ∧ U_m  e as listas de clones usadas."""
        Rn, Xs = sf.traco(n)
        Um, Ys = dual.traco(m)
        return z3.And(Rn, iguais(Xs[n], Ys[m]), Um), Xs, Ys

    def contra_exemplo(n, m):
        """Se Q_{n,m} é sat: o traço X_0 … X_n = Y_m … Y_0 (de I até E)."""
        f, Xs, Ys = Q(n, m)
        s = z3.Solver()
        s.add(f)
        if s.check() != z3.sat:
            return None
        md = s.model()
        val = lambda st: {v: md.eval(c, model_completion=True) for v, c in st.items()}
        return [val(st) for st in Xs] + [val(st) for st in reversed(Ys[:-1])]

    return Q, contra_exemplo


@app.cell
def _(K_ui, Q, contra_exemplo, mo, z3):
    _K = K_ui.value
    _res = {}
    for _n in range(_K + 1):
        for _m in range(_K + 1):
            _s = z3.Solver()
            _s.set("timeout", 5000)
            _s.add(Q(_n, _m)[0])
            _res[_n, _m] = str(_s.check())
    _simb = {"sat": "🔴 sat", "unsat": "✅", "unknown": "❔"}
    _cab = "| n \\ m | " + " | ".join(str(m) for m in range(_K + 1)) + " |\n|" + "---|" * (_K + 2)
    _lin = [f"| **{n}** | " + " | ".join(_simb[_res[n, m]] for m in range(_K + 1)) + " |" for n in range(_K + 1)]
    _sats = sorted((k for k, r in _res.items() if r == "sat"), key=lambda p: (p[0] + p[1], p))
    if _sats:
        _n, _m = _sats[0]
        _tr = contra_exemplo(_n, _m)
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
def _(mo):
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
def _(mo):
    mo.md(r"""
    ## O dual $\Sigma^\top$ e o Facto

    $U_m$ **é** o traço de $m$ transições de $\Sigma^\top$: no código, `dual.traco(m)` usa o mesmo método que
    `sf.traco(n)`, apenas com $E$ como condição inicial e $B$ como transição. A tabela seguinte enumera, com
    $\mathsf{SAT}^+$ sobre a variável do topo, alguns estados acessíveis de $\Sigma$ (modelos de $R_n$) e alguns
    estados acessíveis de $\Sigma^\top$ (modelos de $U_m$), que são os estados **inseguros** de $\Sigma$.
    """)
    return


@app.cell
def _(K_ui, dual, mo, sf, z3):
    def topos(sist, n, limite=6):
        """SAT⁺ restrito ao topo X_n: estados distintos que terminam um traço de n transições."""
        f, S = sist.traco(n)
        s = z3.Solver()
        s.set("timeout", 3000)
        s.add(f)
        vs = list(S[n].values())
        out = []
        while len(out) < limite and s.check() == z3.sat:
            md = s.model()
            vals = [md.eval(v, model_completion=True) for v in vs]
            out.append("(" + ", ".join(f"{k}={a}" for k, a in zip(sf.X, vals)) + ")")
            s.add(z3.Or([v != a for v, a in zip(vs, vals)]))
        return out

    _lin = [f"| {k} | {' '.join(topos(sf, k)) or '—'} | {' '.join(topos(dual, k)) or '—'} |"
            for k in range(min(K_ui.value, 4) + 1)]
    mo.md("| $k$ | acessíveis em $\\Sigma$ ($\\mathsf{top}(R_k)$) | acessíveis em $\\Sigma^\\top$ = inseguros em $\\Sigma$ ($\\mathsf{top}(U_k)$) |\n"
          "|---|---|---|\n" + "\n".join(_lin)
          + "\n\n(no máximo 6 estados por célula; em domínios infinitos a enumeração é parcial)")
    return


@app.cell(hide_code=True)
def _(mo):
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
def _(EXEMPLOS, ex_ui, mo):
    _sug = ["x >= 0", "And(x >= 0, Or(on, x == 0))", "And(a > 0, b > 0)", "And(a > 0, b > 0)", "x != 7"]
    P_ui = mo.ui.text(value=_sug[list(EXEMPLOS).index(ex_ui.value)], label="P", full_width=True)
    P_ui
    return (P_ui,)


@app.cell
def _(P_ui, mo, sf, z3):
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
def _(mo):
    mo.md(r"""
    ## Aproximações

    Para domínios infinitos, $R$ e $U$ são limites de sequências infinitas e em geral não têm descrição finita
    computável. Há duas alternativas:

    * **aproximações inferiores** $R_n\subseteq R$, $U_m\subseteq U$ — uma interseção prova que $\Sigma$ é
      **inseguro** (é o que a tabela de $Q_{n,m}$ faz);
    * **aproximações superiores** invariantes $\overline R\supseteq R$, $\overline U\supseteq U$ — se
      $\overline R\land\overline U$ é `unsat`, $\Sigma$ é **seguro** (ver também `cap3/cap3_sfots.py`).

    Os interpolantes de Craig, no notebook seguinte, são a forma de construir aproximações superiores a partir
    de provas de que um $Q_{n,m}$ é `unsat`.
    """)
    return


if __name__ == "__main__":
    app.run()
