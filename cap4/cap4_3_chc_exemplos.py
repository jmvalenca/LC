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
    # Capítulo 4 (3ª parte) — Cláusulas de Horn com Restrições (CHCs): exemplos A, B e C

    Uma **CHC** de ordem $n\ge0$ é

    $$
    \forall\upsilon\cdot\big(\varphi(\upsilon)\land p_{n-1}[t_{n-1}(\upsilon)]\land\cdots\land p_0[t_0(\upsilon)]\to h\big)
    $$

    com $h\equiv\bot$ ou $h\equiv q[s(\upsilon)]$, $\varphi$ um predicado não quantificado da teoria base $\mathcal T$ e
    $p_i,q$ **variáveis de predicado**. Classificação:

    | | condição |
    |---|---|
    | **regra** | $h\neq\bot$ |
    | **objetivo** (*goal*) | $h=\bot$ |
    | **facto** | $n=0$ e $h\neq\bot$ |
    | **linear** | $n\le1$ |

    O problema SAT em CHCs: dado um conjunto finito $\Gamma$ de cláusulas, existe uma interpretação das variáveis de
    predicado que torna todas as $f\in\Gamma$ válidas em $\mathcal T$? No Z3 resolve-se com o *solver* **Spacer**,
    `SolverFor('HORN')`.

    A função seguinte classifica cláusulas escritas em Z3 (contando as aplicações de funções não interpretadas com
    contradomínio `Bool`, que são as variáveis de predicado).
    """)
    return


@app.cell
def _(z3):
    def aplicacoes(f):
        """Aplicações de variáveis de predicado (funções não interpretadas → Bool com argumentos) em f."""
        out, vistos = [], set()

        def go(g):
            if g in vistos:
                return
            vistos.add(g)
            if z3.is_app(g):
                d = g.decl()
                if d.kind() == z3.Z3_OP_UNINTERPRETED and d.arity() > 0 and z3.is_bool(g):
                    out.append(g)
                for c in g.children():
                    go(c)
            elif z3.is_quantifier(g):
                go(g.body())

        go(f)
        return out

    def classifica(chc):
        """Devolve (n, tipo, linear) para ∀υ·(corpo → cabeça)."""
        corpo_cabeca = chc.body() if z3.is_quantifier(chc) else chc
        if not z3.is_implies(corpo_cabeca):
            return None
        corpo, cabeca = corpo_cabeca.arg(0), corpo_cabeca.arg(1)
        n = len(aplicacoes(corpo))
        objetivo = z3.is_false(cabeca)
        tipo = "objetivo" if objetivo else ("facto" if n == 0 else "regra")
        return n, tipo, n <= 1

    def tabela_chcs(chcs, nomes):
        linhas = []
        for nome, c in zip(nomes, chcs):
            r = classifica(c)
            linhas.append(f"| `{nome}` | {r[0]} | {r[1]} | {'sim' if r[2] else 'não'} |" if r else f"| `{nome}` | ? | | |")
        return "| cláusula | $n$ | tipo | linear |\n|---|---|---|---|\n" + "\n".join(linhas)

    def valida(f, timeout=10_000):
        s = z3.Solver()
        s.set("timeout", timeout)
        s.add(z3.Not(f))
        return s.check() == z3.unsat

    return tabela_chcs, valida


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Exemplo A — correção parcial

    ```
    assume x > 0
    on  : while x > 0
            x = x - 1
    ~on : stop
    ```

    Pretende-se: ao longo do programa $x$ é sempre não-negativo e no fim $x$ é nulo. O SFOTS tem
    $\mathsf{init}\equiv 0<x\land on$, duas transições e $\mathsf{error}\equiv x\neq0\land\neg on$; a incógnita é o
    invariante $\mathit{Inv}(x,on)$.
    """)
    return


@app.cell
def _(z3):
    # variáveis e constante de ordem zero
    x, x_ = z3.Ints("x x_")
    on, on_ = z3.Bools("on on_")
    xs, xs_ = [x, on], [x_, on_]
    absurd = z3.BoolVal(False)

    # SFOTS
    init_A = z3.And(0 < x, on)
    t0 = z3.And(on, x > 0, x_ == x - 1, on_ == on)
    t1 = z3.And(on, x == 0, x_ == x, on_ == z3.Not(on))
    trans_A = z3.Or(t0, t1)
    error_A = z3.And(x != 0, z3.Not(on))

    # variável de predicado e as instâncias 'antes' e 'depois' das transições
    Inv_A = z3.Function("inv", z3.IntSort(), z3.BoolSort(), z3.BoolSort())
    pre_A, pos_A = Inv_A(*xs), Inv_A(*xs_)

    # CHCs
    chcs_A = [
        z3.ForAll(xs, z3.Implies(init_A, pre_A)),
        z3.ForAll(xs + xs_, z3.Implies(z3.And(pre_A, trans_A), pos_A)),
        z3.ForAll(xs, z3.Implies(z3.And(pre_A, error_A), absurd)),
    ]

    s_A = z3.SolverFor("HORN")          # solver que usa o algoritmo Spacer
    s_A.add(chcs_A)
    r_A = s_A.check()
    inv_A = s_A.model().eval(pre_A) if r_A == z3.sat else None
    return error_A, init_A, inv_A, on, r_A, trans_A, x, x_, chcs_A, on_


@app.cell
def _(chcs_A, error_A, init_A, inv_A, mo, on, on_, r_A, tabela_chcs, trans_A, valida, x, x_, z3):
    _inv_ = z3.substitute(inv_A, (x, x_), (on, on_))
    mo.md(f"""
    {tabela_chcs(chcs_A, ['chc0', 'chc1', 'chc2'])}

    Resultado do Spacer: **{r_A}**, com

    $\\mathit{{Inv}}$ = `{inv_A}`

    isto é, $x\\ge0\\land(on\\lor x\\le 0)$. Verificação direta (cada CHC, já sem incógnitas, tem de ser válida):

    | | |
    |---|---|
    | $\\mathsf{{init}}\\to\\mathit{{Inv}}$ | {'✅' if valida(z3.Implies(init_A, inv_A)) else '❌'} |
    | $\\mathit{{Inv}}\\land\\mathsf{{trans}}\\to\\mathit{{Inv}}'$ | {'✅' if valida(z3.Implies(z3.And(inv_A, trans_A), _inv_)) else '❌'} |
    | $\\mathit{{Inv}}\\land\\mathsf{{error}}\\to\\bot$ | {'✅' if valida(z3.Not(z3.And(inv_A, error_A))) else '❌'} |
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Exemplo B — invariantes de ciclos *while*

    $$
    W\equiv\mathsf{assume}\;\phi\,;\;\mathsf{while}\;b\;\mathsf{do}\;S\;\mathsf{od}\,;\;\mathsf{assert}\;\varphi
    $$

    é parcialmente correto se existir um **invariante do ciclo** $\theta$ com

    1. **Inicialização** $\phi\to\theta$ — o invariante vale à entrada, quer o ciclo execute ou não;
    2. **Preservação** $\theta\land b\land T_S\to\theta'$ ($T_S$ é a transição do corpo);
    3. **Utilidade** $\theta\land\neg b\to\varphi$.

    Com $\theta$ como variável de predicado, é um sistema linear de CHCs:
    $\forall x\cdot\phi\to\theta$, $\;\forall x,x'\cdot\theta\land b\land T_S\to\theta'$, $\;\forall x\cdot\theta\land\neg b\land\neg\varphi\to\bot$.

    **A inicialização errada.** Escrever $\phi\land b\to\theta$ parece natural, mas se $\phi\land\neg b$ é satisfazível o
    ciclo pode não executar e nada garante $\varphi$. O caso 3 abaixo mostra um programa errado que essa versão aceita.

    ### O exemplo concreto

    ```
    assume n ≥ 0 ∧ i = 0 ∧ s = 0
    while i < n do  s := s + 2 ; i := i + 1  od
    assert s = 2·n
    ```
    """)
    return


@app.cell
def _(z3):
    def invariante(phi, b, T, post, xs, xs_, init_errada=False):
        """Procura um invariante para: assume phi; while b do S od; assert post."""
        Inv = z3.Function("inv", *[v.sort() for v in xs], z3.BoolSort())
        pre, pos = Inv(*xs), Inv(*xs_)
        ini = z3.And(phi, b) if init_errada else phi
        chcs = [
            z3.ForAll(xs, z3.Implies(ini, pre)),                                     # inicialização
            z3.ForAll(xs + xs_, z3.Implies(z3.And(pre, b, T), pos)),                 # preservação
            z3.ForAll(xs, z3.Implies(z3.And(pre, z3.Not(b), z3.Not(post)), z3.BoolVal(False))),  # utilidade
        ]
        s = z3.SolverFor("HORN")
        s.add(chcs)
        r = s.check()
        return r, (s.model().eval(pre) if r == z3.sat else None), chcs

    n, i, s = z3.Ints("n i s")
    n_, i_, s_ = z3.Ints("n_ i_ s_")
    xs_B, xs_B_ = [n, i, s], [n_, i_, s_]
    return i, i_, invariante, n, n_, s, s_, xs_B, xs_B_


@app.cell
def _(mo):
    pre_ui = mo.ui.text(value="And(n >= 0, i == 0, s == 0)", label="φ (assume)", full_width=True)
    guarda_ui = mo.ui.text(value="i < n", label="b (guarda)", full_width=True)
    corpo_ui = mo.ui.text(value="And(s_ == s + 2, i_ == i + 1, n_ == n)", label="T_S (corpo, com x_ = x')", full_width=True)
    post_ui = mo.ui.text(value="s == 2*n", label="φ (assert)", full_width=True)
    errada_ui = mo.ui.checkbox(value=False, label="usar a inicialização errada  φ ∧ b → θ")
    mo.vstack([pre_ui, guarda_ui, corpo_ui, post_ui, errada_ui,
               mo.md("Sugestões: pós-condição `s == 2*n + 1` (falsa); pré-condição `And(n <= 0, i == 0, s == 0)` "
                     "com e sem a inicialização errada.")])
    return corpo_ui, errada_ui, guarda_ui, post_ui, pre_ui


@app.cell
def _(corpo_ui, errada_ui, guarda_ui, i, i_, invariante, mo, n, n_, post_ui, pre_ui, s, s_, valida, xs_B, xs_B_, z3):
    _amb = {k: getattr(z3, k) for k in ("And", "Or", "Not", "Implies", "If")}
    _amb.update(n=n, i=i, s=s, n_=n_, i_=i_, s_=s_)
    try:
        _phi, _b, _T, _post = (eval(u.value, _amb) for u in (pre_ui, guarda_ui, corpo_ui, post_ui))
        _r, _inv, _ = invariante(_phi, _b, _T, _post, xs_B, xs_B_, errada_ui.value)
        if _r == z3.sat:
            _inv_ = z3.substitute(_inv, *zip(xs_B, xs_B_))
            # verificação com a formulação CORRETA, qualquer que tenha sido a usada na pesquisa
            _ok = [valida(z3.Implies(_phi, _inv)),
                   valida(z3.Implies(z3.And(_inv, _b, _T), _inv_)),
                   valida(z3.Implies(z3.And(_inv, z3.Not(_b)), _post))]
            _txt = f"""
    **sat** — invariante encontrado:

    $\\theta$ = `{_inv}`

    | condição (formulação correta) | |
    |---|---|
    | inicialização $\\phi\\to\\theta$ | {'✅' if _ok[0] else '❌'} |
    | preservação | {'✅' if _ok[1] else '❌'} |
    | utilidade | {'✅' if _ok[2] else '❌'} |

    {'' if all(_ok) else '**O invariante encontrado com a inicialização errada não serve:** falha a inicialização correta.'}
    """
        else:
            _txt = f"**{_r}** — não existe invariante (o programa não é parcialmente correto)."
        _out = mo.md(_txt)
    except Exception as _e:
        _out = mo.md(f"Erro: `{_e}`")
    _out
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Os três testes do texto:

    | caso | resultado esperado |
    |---|---|
    | 1. programa correto | `sat`, invariante equivalente a $s=2i\land i\le n$ |
    | 2. pós-condição $s=2n+1$ | `unsat` |
    | 3. pré-condição $n\le0$ | `unsat` (com $n<0$ o ciclo não executa e $s=0\neq2n$); com a inicialização errada seria `sat` |
    """)
    return


@app.cell
def _(i, invariante, mo, n, s, xs_B, xs_B_, z3):
    _phi = z3.And(n >= 0, i == 0, s == 0)
    _phi2 = z3.And(n <= 0, i == 0, s == 0)
    _b = i < n
    _T = z3.And(xs_B_[2] == s + 2, xs_B_[1] == i + 1, xs_B_[0] == n)
    _casos = [
        ("1. correto", _phi, s == 2 * n, False),
        ("2. pós-condição falsa", _phi, s == 2 * n + 1, False),
        ("3. pré-condição n ≤ 0", _phi2, s == 2 * n, False),
        ("3'. idem, inicialização errada", _phi2, s == 2 * n, True),
    ]
    _lin = []
    for _nome, _p, _q, _err in _casos:
        _r, _inv, _ = invariante(_p, _b, _T, _q, xs_B, xs_B_, _err)
        _lin.append(f"| {_nome} | {_r} | `{_inv}` |")
    mo.md("| caso | Spacer | invariante |\n|---|---|---|\n" + "\n".join(_lin))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Exemplo C — interpolante de Craig

    Para $A(x,w)$ e $B(y,w)$ com $\forall x,w,y\cdot A\land B\to\bot$, o interpolante $C(w)$ é definido por duas CHCs:

    $$
    \forall x,w\cdot A(x,w)\to C(w)\qquad\qquad \forall y,w\cdot C(w)\land B(y,w)\to\bot .
    $$

    A função auxiliar `free_vars` extrai as variáveis livres (constantes não interpretadas) de um termo Z3.
    """)
    return


@app.cell
def _(z3):
    def free_vars(fml):
        """Conjunto das constantes não interpretadas de uma fórmula."""
        seen, vs = set(), set()

        def fv(f):
            if f in seen:
                return
            seen.add(f)
            if z3.is_app(f):
                if f.num_args() == 0 and f.decl().kind() == z3.Z3_OP_UNINTERPRETED:
                    vs.add(f)            # constante não interpretada: x, a, ...
                for ch in f.children():  # desce sempre, mesmo em f(x)
                    fv(ch)
            elif z3.is_quantifier(f):
                fv(f.body())

        fv(fml)
        return vs

    def interpolate(A, B, timeout=10_000):
        """Interpolação de Craig binária por redução a CHC."""
        As, Bs = free_vars(A), free_vars(B)
        shared = sorted(As & Bs, key=str)
        Itp = z3.Function("Itp", *([v.sort() for v in shared] + [z3.BoolSort()]))
        C = Itp(*shared)
        chc0 = z3.ForAll(list(As), z3.Implies(A, C))
        chc1 = z3.ForAll(list(Bs), z3.Implies(z3.And(C, B), z3.BoolVal(False)))
        solver = z3.SolverFor("HORN")
        solver.set("timeout", timeout)
        solver.add(chc0, chc1)
        r = solver.check()
        return r, (solver.model().eval(C) if r == z3.sat else None)

    return (interpolate,)


@app.cell
def _(mo):
    exC_ui = mo.ui.dropdown(
        options={
            "do texto: x < a < y  e  y < b < x": ("And(x < a, a < y)", "And(y < b, b < x)"),
            "linear: a = x + 1 ∧ a < 0  e  y = x ∧ y ≥ 0": ("And(a == x + 1, a < 0)", "And(y == x, y >= 0)"),
            "com função não interpretada f": ("And(f(x) > 0, a == x)", "And(f(a) < 0, b == a)"),
            "A ∧ B satisfazível": ("x > 0", "x < 5"),
        },
        value="do texto: x < a < y  e  y < b < x", label="exemplo",
    )
    exC_ui
    return (exC_ui,)


@app.cell
def _(exC_ui, interpolate, mo, z3):
    _f = z3.Function("f", z3.IntSort(), z3.IntSort())
    _amb = {k: getattr(z3, k) for k in ("And", "Or", "Not", "Implies")}
    _amb.update({v: z3.Int(v) for v in "a b x y w".split()}, f=_f)
    _A, _B = (eval(t, _amb) for t in exC_ui.value)
    _r, _C = interpolate(_A, _B)
    _elim = ""
    if _C is not None and z3.is_quantifier(_C) or (_C is not None and "Exists" in str(_C)):
        _g = z3.Goal()
        _g.add(_C)
        _elim = f"\n\nSem quantificadores (tática `qe`): `{z3.Tactic('qe')(_g).as_expr()}`"
    mo.md(f"""
    $A$ = `{_A}` $\\qquad$ $B$ = `{_B}`

    `interpolate(A, B)` = **({_r}, `{_C}`)**{_elim}
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Observações (do texto):

    * o interpolante construído pode ser uma fórmula **quantificada** — no exemplo do texto obtém-se
      $\exists k\cdot x<k\land k<y$, que em inteiros equivale a $y-x\ge 2$;
    * se algum dos *inputs* contém funções **não interpretadas**, o resultado é quase sempre `unknown`;
    * se $A\land B$ é satisfazível não há interpolante e o Spacer responde `unsat`
      (as duas CHCs são incompatíveis).
    """)
    return


if __name__ == "__main__":
    app.run()
