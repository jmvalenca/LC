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
    # Capítulo 4 (3ª parte) — CHCs e transformadores de predicados

    Este notebook acompanha as secções *"CHCs e Transformadores de Predicados"* e *"O PDR visto pelos
    transformadores de predicados"*. Na 2ª parte o comportamento de um SFOTS $\Sigma\equiv\langle X,I,T,E\rangle$ foi
    descrito por quatro transformadores; com $Z$ variáveis auxiliares,

    $$
    \begin{array}{ll}
    wp_\Sigma(Q)\equiv\forall X'\cdot T(X,X')\to Q(X') & \quad pre_\Sigma(Q)\equiv\exists X'\cdot T(X,X')\land Q(X')\\[2pt]
    sp_\Sigma(P)\equiv\exists Z\cdot T(Z,X)\land P(Z) & \quad post_\Sigma(P)\equiv\forall Z\cdot T(Z,X)\to P(Z)
    \end{array}
    $$

    (todos escritos como predicados nas variáveis $X$). Uma **CHC linear** é uma desigualdade entre transformadores
    em que o quantificador escondido no transformador passou para o prefixo da cláusula.

    Usa-se o SFOTS do **Exemplo A**: $I\equiv x>0\land on$, $\;E\equiv x\neq0\land\neg on$ e
    $T\equiv(on\land x>0\land x'=x-1\land on'=on)\lor(on\land x=0\land x'=x\land on'=\neg on)$.
    """)
    return


@app.cell
def _(z3):
    x, x_ = z3.Ints("x x_")
    on, on_ = z3.Bools("on on_")
    z, zon = z3.Int("z"), z3.Bool("zon")
    X, X_, Z = [x, on], [x_, on_], [z, zon]
    I = z3.And(x > 0, on)
    T = z3.Or(z3.And(on, x > 0, x_ == x - 1, on_ == on),
              z3.And(on, x == 0, x_ == x, on_ == z3.Not(on)))
    E = z3.And(x != 0, z3.Not(on))

    def ren(f, de, para):
        return z3.substitute(f, *zip(de, para))

    def wp(Q):
        return z3.ForAll(X_, z3.Implies(T, ren(Q, X, X_)))

    def pre(Q):
        return z3.Exists(X_, z3.And(T, ren(Q, X, X_)))

    def sp(P):
        # ∃Z · T(Z, X) ∧ P(Z)
        return z3.Exists(Z, z3.And(ren(ren(T, X, Z), X_, X), ren(P, X, Z)))

    def post(P):
        return z3.ForAll(Z, z3.Implies(ren(ren(T, X, Z), X_, X), ren(P, X, Z)))

    def valida(f, timeout=10_000):
        s = z3.Solver()
        s.set("timeout", timeout)
        s.add(z3.Not(f))
        r = s.check()
        if r == z3.unknown:
            raise RuntimeError("unknown")
        return r == z3.unsat

    def tem_quantificadores(f):
        if z3.is_quantifier(f):
            return True
        return z3.is_app(f) and any(tem_quantificadores(c) for c in f.children())

    def sem_q(f, timeout=10_000):
        """Elimina quantificadores; a tática qe2 não pode receber fórmulas sem quantificadores (devolve True)."""
        if not tem_quantificadores(f):
            return z3.simplify(f)
        g = z3.Goal()
        g.add(f)
        t = z3.TryFor(z3.OrElse(z3.Then("qe2", "ctx-solver-simplify"), z3.Then("qe", "ctx-solver-simplify")), timeout)
        return z3.simplify(z3.Or([z3.And(*sg) for sg in t(g)]))

    return E, I, T, X, X_, on, post, pre, ren, sem_q, sp, valida, wp, x


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## A cláusula de transição

    Para todos os $P,Q$ são equivalentes:

    1. $P\to wp_\Sigma(Q)$ é tautologia; $\quad$ 2. $sp_\Sigma(P)\to Q$ é tautologia;
    $\quad$ 3. $\forall X,X'\cdot(T(X,X')\land P(X)\to Q(X'))$ é válida.

    e, dualmente, $\;pre_\Sigma(Q)\to P$, $\;Q\to post_\Sigma(P)$ e $\forall X,X'\cdot(T(X,X')\land Q(X')\to P(X))$.
    Substituindo $P,Q$ por variáveis de predicado, só a forma 3 é uma CHC (nas outras a incógnita está dentro de
    um quantificador). Escolha $P$ e $Q$ (sobre `x`, `on`):
    """)
    return


@app.cell
def _(mo):
    P_ui = mo.ui.text(value="And(x >= 0, on)", label="P", full_width=True)
    Q_ui = mo.ui.text(value="Or(on, x == 0)", label="Q", full_width=True)
    mo.vstack([P_ui, Q_ui])
    return P_ui, Q_ui


@app.cell
def _(P_ui, Q_ui, T, X, X_, mo, on, post, pre, ren, sp, valida, wp, x, z3):
    _amb = {k: getattr(z3, k) for k in ("And", "Or", "Not", "Implies", "If")}
    _amb.update(x=x, on=on)
    try:
        _P, _Q = eval(P_ui.value, _amb), eval(Q_ui.value, _amb)
        _frente = [valida(z3.Implies(_P, wp(_Q))), valida(z3.Implies(sp(_P), _Q)),
                   valida(z3.Implies(z3.And(T, _P), ren(_Q, X, X_)))]
        _tras = [valida(z3.Implies(pre(_Q), _P)), valida(z3.Implies(_Q, post(_P))),
                 valida(z3.Implies(z3.And(T, ren(_Q, X, X_)), _P))]
        _s = lambda b: "✅" if b else "❌"
        _out = mo.md(f"""
    | forma | $P\\to wp(Q)$ | $sp(P)\\to Q$ | CHC $T\\land P[X]\\to Q[X']$ |
    |---|---|---|---|
    | "para a frente" | {_s(_frente[0])} | {_s(_frente[1])} | {_s(_frente[2])} |

    | forma | $pre(Q)\\to P$ | $Q\\to post(P)$ | CHC $T\\land Q[X']\\to P[X]$ |
    |---|---|---|---|
    | "para trás" | {_s(_tras[0])} | {_s(_tras[1])} | {_s(_tras[2])} |

    Em cada linha as três colunas coincidem: são as **conexões de Galois** da 2ª parte. A mesma CHC lê-se
    "para a frente" (com $sp$) ou "para trás" (com $wp$).
    """)
    except Exception as _e:
        _out = mo.md(f"Erro: `{_e}`")
    _out
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Formas fechadas

    Quando o transformador tem forma fechada a cláusula simplifica-se e aparece a aplicação de predicados a termos,
    $q[t(\upsilon)]$. As células seguintes verificam cada caso num estado com dois inteiros $u,v$ e um predicado de
    teste $Q\equiv u+v\ge 3$:

    | comando | transformador | cláusula |
    |---|---|---|
    | atribuição $u\leftarrow e(u,v)$ | $wp(Q)\equiv Q[u/e]$ | $\forall X\cdot p[X]\to q[e(X)]$ |
    | guarda $G\land S$ | $wp_{G\land S}(Q)\equiv G\to wp_S(Q)$ | $G(X)\land S(X,X')\land p[X]\to q[X']$ |
    | escolha $T_0\parallel T_1$ | $sp_T\equiv sp_{T_0}\lor sp_{T_1}$ | uma cláusula por $T_i$, mesma cabeça |
    | *havoc* $u$ | $wp(Q)\equiv\forall a\cdot Q[u/a]$ | $\forall X,a\cdot p[X]\to q[a]$ |
    """)
    return


@app.cell
def _(mo, z3):
    u, v, u_, v_, a = z3.Ints("u v u_ v_ a")
    _V, _V_ = [u, v], [u_, v_]
    _Q = u + v >= 3
    _P = z3.And(u >= 0, v == 1)

    def _ren(f, de, para):
        return z3.substitute(f, *zip(de, para))

    def _wp(Tr, Q):
        return z3.ForAll(_V_, z3.Implies(Tr, _ren(Q, _V, _V_)))

    def _sp(Tr, P):
        _w = z3.Ints("w0 w1")
        return z3.Exists(_w, z3.And(_ren(_ren(Tr, _V, _w), _V_, _V), _ren(P, _V, _w)))

    def _equiv(f, g):
        s = z3.Solver()
        s.add(f != g)
        return s.check() == z3.unsat

    _e = u + 2 * v
    _atr = z3.And(u_ == _e, v_ == v)
    _G = u > v
    _S = z3.And(u_ == u - v, v_ == v)
    _T0 = z3.And(u_ == u + 1, v_ == v)
    _T1 = z3.And(u_ == u, v_ == v + 1)
    _hav = v_ == v                                    # u' é livre: havoc u
    _testes = [
        ("atribuição: wp(Q) ≡ Q[u/e]", _equiv(_wp(_atr, _Q), z3.substitute(_Q, (u, _e)))),
        ("guarda: wp_{G∧S}(Q) ≡ G → wp_S(Q)", _equiv(_wp(z3.And(_G, _S), _Q), z3.Implies(_G, _wp(_S, _Q)))),
        ("escolha: sp_{T0∥T1}(P) ≡ sp_T0(P) ∨ sp_T1(P)", _equiv(_sp(z3.Or(_T0, _T1), _P), z3.Or(_sp(_T0, _P), _sp(_T1, _P)))),
        ("havoc: wp(Q) ≡ ∀a·Q[u/a]", _equiv(_wp(_hav, _Q), z3.ForAll([a], z3.substitute(_Q, (u, a))))),
    ]
    mo.md("| identidade | verificada |\n|---|---|\n" + "\n".join(f"| {t} | {'✅' if r else '❌'} |" for t, r in _testes))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Segurança: os dois sistemas de CHCs

    | condição da 2ª parte | CHC (incógnita $R$) | | condição da 2ª parte | CHC (incógnita $U$) |
    |---|---|---|---|---|
    | $I\to R$ | $\forall X\cdot I(X)\to R[X]$ | | $E\to U$ | $\forall X\cdot E(X)\to U[X]$ |
    | $sp_\Sigma(R)\to R$ | $\forall X,X'\cdot T\land R[X]\to R[X']$ | | $pre_\Sigma(U)\to U$ | $\forall X,X'\cdot T\land U[X']\to U[X]$ |
    | $R\land E$ unsat | $\forall X\cdot R[X]\land E(X)\to\bot$ | | $U\land I$ unsat | $\forall X\cdot U[X]\land I(X)\to\bot$ |

    O segundo sistema é o primeiro escrito para o dual $\Sigma^\top$: **$U$ é modelo do segundo sse $\neg U$ é modelo
    do primeiro** (contrarrecíproco de cada cláusula; o facto de um é o objetivo do outro).

    O código resolve os dois sistemas e confirma (3) que $\neg U$ é modelo do primeiro e (4) que o modelo $R$ satisfaz
    as duas leituras da regra, $R\to wp_\Sigma(R)$ e $sp_\Sigma(R)\to R$, com os quantificadores explícitos.
    """)
    return


@app.cell
def _(E, I, T, X, X_, mo, on, ren, sp, valida, wp, x, z3):
    def resolve(*chcs):
        s = z3.SolverFor("HORN")
        s.add(*chcs)
        return s.check(), s

    # (1) sistema "para a frente":  I → R ,  sp(R) → R ,  R ∧ E → ⊥
    R = z3.Function("R", z3.IntSort(), z3.BoolSort(), z3.BoolSort())
    r1, s1 = resolve(z3.ForAll(X, z3.Implies(I, R(*X))),
                     z3.ForAll(X + X_, z3.Implies(z3.And(T, R(x, on)), R(*X_))),
                     z3.ForAll(X, z3.Implies(z3.And(R(*X), E), False)))
    mR = s1.model().eval(R(*X))

    # (2) sistema "para trás":  E → U ,  pre(U) → U ,  U ∧ I → ⊥
    U = z3.Function("U", z3.IntSort(), z3.BoolSort(), z3.BoolSort())
    r2, s2 = resolve(z3.ForAll(X, z3.Implies(E, U(*X))),
                     z3.ForAll(X + X_, z3.Implies(z3.And(T, U(*X_)), U(x, on))),
                     z3.ForAll(X, z3.Implies(z3.And(U(*X), I), False)))
    mU = s2.model().eval(U(*X))

    # (3) ¬U é modelo de (1)?
    nU = z3.Not(mU)
    _c3 = [valida(z3.Implies(I, nU)), valida(z3.Implies(z3.And(T, nU), ren(nU, X, X_))),
           valida(z3.Implies(z3.And(nU, E), False))]
    # (4) a mesma regra lida como R → wp(R) e como sp(R) → R
    _c4 = [valida(z3.Implies(mR, wp(mR))), valida(z3.Implies(sp(mR), mR))]

    mo.md(f"""
    ```
    frente: {r1} {mR}
    trás:   {r2} {mU}
    ¬U é modelo de (1): {' '.join(map(str, _c3))}
    R → wp(R): {_c4[0]}   sp(R) → R: {_c4[1]}
    ```

    Os dois modelos são diferentes: $R\\equiv x\\ge0\\land(on\\lor x\\le0)$ e $\\neg U\\equiv on\\lor x=0$.
    """)
    return mR, mU


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Os modelos entre os pontos fixos

    Vendo os predicados como conjuntos de estados:

    * o **menor** conjunto que satisfaz o facto e a regra do primeiro sistema é $sp^*_\Sigma(I)$ (os acessíveis);
    * o **maior** que satisfaz a regra e o objetivo é $\neg pre^*_\Sigma(E)$ (os seguros);
    * todo o modelo $R$ fica entre os dois: $sp^*_\Sigma(I)\to R\to\neg pre^*_\Sigma(E)$.

    Calculam-se aqui os dois pontos fixos por iteração, $S_{k+1}\equiv S_k\lor sp(S_k)$, eliminando os quantificadores
    em cada passo (neste exemplo a iteração estabiliza).
    """)
    return


@app.cell
def _(E, I, mR, mU, mo, pre, sem_q, sp, valida, z3):
    def ponto_fixo(base, passo, max_k=20):
        S = sem_q(base)
        for k in range(max_k):
            novo = sem_q(z3.Or(S, passo(S)))
            if valida(z3.Implies(novo, S)):
                return S, k
            S = novo
        raise RuntimeError("não estabilizou")

    sp_estrela, _k1 = ponto_fixo(I, sp)
    pre_estrela, _k2 = ponto_fixo(E, pre)
    _seg = z3.Not(pre_estrela)
    _lin = []
    for _nome, _M in (("R (modelo do 1º sistema)", mR), ("¬U (do 2º sistema)", z3.Not(mU))):
        _lin.append(f"| {_nome} | {'✅' if valida(z3.Implies(sp_estrela, _M)) else '❌'} | "
                    f"{'✅' if valida(z3.Implies(_M, _seg)) else '❌'} |")
    mo.md(f"""
    $sp^*_\\Sigma(I)$ = `{sp_estrela}` (estabiliza ao fim de {_k1} passos)

    $pre^*_\\Sigma(E)$ = `{pre_estrela}` (estabiliza ao fim de {_k2} passos)

    | modelo | $sp^*(I)\\to M$ | $M\\to\\neg pre^*(E)$ |
    |---|---|---|
    {chr(10).join(_lin)}

    Aqui $\\neg U$ é mesmo o **maior** modelo, porque $E$ não tem predecessores e $pre^*_\\Sigma(E)\\equiv E$:
    $\\neg U\\leftrightarrow\\neg pre^*(E)$ é **{valida(z3.Not(mU) == _seg)}**.

    Existe um modelo das três cláusulas sse $sp^*_\\Sigma(I)\\land pre^*_\\Sigma(E)$ é insatisfazível — o critério de segurança
    da 2ª parte: **{valida(z3.Not(z3.And(sp_estrela, pre_estrela)))}**. Um *solver* de CHCs não calcula nenhum dos dois
    pontos fixos: procura um predicado **definível na teoria** entre eles que seja indutivo — e tal predicado pode não
    existir mesmo quando $\\Sigma$ é seguro (uma das razões para a resposta `unknown`).
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## O que uma CHC não exprime

    Os transformadores existenciais ($sp$, $pre$) aparecem sempre à esquerda da implicação e os universais
    ($wp$, $post$) à direita. As implicações contrárias não são cláusulas de Horn; por exemplo

    $$
    q\to sp_\Sigma(p)\;\equiv\;\forall X'\cdot\big(q[X']\to\exists X\cdot T(X,X')\land p[X]\big)
    $$

    tem um $\exists$ na cabeça. O Spacer recusa-a:
    """)
    return


@app.cell
def _(T, X, X_, mo, z3):
    _p = z3.Function("p", z3.IntSort(), z3.BoolSort(), z3.BoolSort())
    _q = z3.Function("q", z3.IntSort(), z3.BoolSort(), z3.BoolSort())
    _s = z3.SolverFor("HORN")
    _s.set("timeout", 5000)
    _s.add(z3.ForAll(X, z3.Implies(z3.And(X[0] > 0, X[1]), _p(*X))))
    _s.add(z3.ForAll(X_, z3.Implies(_q(*X_), z3.Exists(X, z3.And(T, _p(*X))))))
    _s.add(z3.ForAll(X, z3.Implies(X[0] == 3, _q(*X))))
    try:
        _r = _s.check()
        _txt = f"`{_r}` — {_s.reason_unknown()}" if _r == z3.unknown else f"`{_r}`"
    except z3.Z3Exception as _e:
        _txt = f"erro: `{_e}`"
    mo.md(f"""
    Resposta: {_txt}

    As CHCs exprimem **sobre-aproximações** e servem para propriedades de segurança. Uma igualdade como
    $R\\equiv I\\lor sp_\\Sigma(R)$ fica reduzida à metade $I\\lor sp_\\Sigma(R)\\to R$ — o que basta, porque o objetivo
    $R\\land E\\to\\bot$ só pede um majorante.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## CFAs: os dois sistemas de CHCs

    Num CFA cada local $\ell$ tem uma transição $T_\ell$ e cada ramo $\ell\to\ell'$ uma guarda $sw_{\ell,\ell'}$.

    **Incógnitas $P_\ell$** (equações com $sp$, $P_{\ell'}\equiv\bigvee_{\ell}sw_{\ell,\ell'}\land sp_\ell(P_\ell)$):
    $P_\ell$ é o estado **à entrada** de $\ell$; uma cláusula por ramo, com a guarda avaliada em $X'$:

    $$
    \forall X,X'\cdot T_\ell(X,X')\land sw_{\ell,\ell'}(X')\land P_\ell[X]\to P_{\ell'}[X'] ,
    $$

    mais o facto $P_{system}[X]$ e os objetivos $P_{stop}\land\neg\varphi\to\bot$ e $P_{error}\to\bot$.

    **Incógnitas $Q_\ell$** (equações com $wp$, $Q_\ell\equiv\bigwedge_{\ell'}sw_{\ell,\ell'}\to wp_{\ell'}(Q_{\ell'})$):
    $Q_\ell$ é o estado **à saída** de $\ell$; a guarda é avaliada em $X$ e a transição é a do destino:

    $$
    \forall X,X'\cdot T_{\ell'}(X,X')\land sw_{\ell,\ell'}(X)\land Q_\ell[X]\to Q_{\ell'}[X'] ,
    $$

    mais o facto $T_{system}(X,X')\to Q_{system}[X']$ e os objetivos $Q_{stop}\land\neg\varphi\to\bot$, $Q_{error}\to\bot$.

    Exemplo: o ciclo do *Exemplo B* com uma asserção dentro do corpo.

    ```
    system: assume n ≥ 0 ; i := 0 ; s := 0
    do    : if i < n goto body else goto stop
    body  : s := s + 2 ; i := i + 1 ; if s > 2n goto error else goto do
    stop  : assert s = 2n
    ```
    """)
    return


@app.cell
def _(mo):
    bug_ui = mo.ui.checkbox(value=False, label="introduzir um erro no corpo: s := s + 3")
    bug_ui
    return (bug_ui,)


@app.cell
def _(bug_ui, mo, sem_q, z3):
    _n, _i, _s = z3.Ints("n i s")
    _n_, _i_, _s_ = z3.Ints("n_ i_ s_")
    V, V_ = [_n, _i, _s], [_n_, _i_, _s_]

    def _id():
        return z3.And([b == a for a, b in zip(V, V_)])

    _inc = 3 if bug_ui.value else 2
    LOCAIS = {
        "system": z3.And(_n >= 0, _n_ == _n, _i_ == 0, _s_ == 0),
        "do": _id(),
        "body": z3.And(_n_ == _n, _s_ == _s + _inc, _i_ == _i + 1),
        "stop": _id(),
        "error": _id(),
    }
    RAMOS = [  # (origem, destino, guarda como função do estado)
        ("system", "do", lambda st: z3.BoolVal(True)),
        ("do", "body", lambda st: st[1] < st[0]),
        ("do", "stop", lambda st: st[1] >= st[0]),
        ("body", "error", lambda st: st[2] > 2 * st[0]),
        ("body", "do", lambda st: st[2] <= 2 * st[0]),
    ]

    def POS(st):
        return st[2] == 2 * st[0]

    def sistema(tipo):
        F = {l: z3.Function(f"{tipo}_{l}", *[z3.IntSort()] * 3, z3.BoolSort()) for l in LOCAIS}
        cl = []
        if tipo == "P":
            cl.append(z3.ForAll(V, F["system"](*V)))
            for o, d, sw in RAMOS:
                cl.append(z3.ForAll(V + V_, z3.Implies(z3.And(LOCAIS[o], sw(V_), F[o](*V)), F[d](*V_))))
        else:
            cl.append(z3.ForAll(V + V_, z3.Implies(LOCAIS["system"], F["system"](*V_))))
            for o, d, sw in RAMOS:
                cl.append(z3.ForAll(V + V_, z3.Implies(z3.And(LOCAIS[d], sw(V), F[o](*V)), F[d](*V_))))
        cl.append(z3.ForAll(V, z3.Implies(z3.And(F["stop"](*V), z3.Not(POS(V))), False)))
        cl.append(z3.ForAll(V, z3.Implies(F["error"](*V), False)))
        s = z3.SolverFor("HORN")
        s.set("timeout", 20_000)
        s.add(cl)
        r = s.check()
        # os modelos do Spacer podem trazer quantificadores (∃k!…); elimina-se para os mostrar
        return r, ({l: sem_q(s.model().eval(F[l](*V))) for l in LOCAIS} if r == z3.sat else None)

    _res = {t: sistema(t) for t in ("P", "Q")}
    _out = []
    for _t, (_r, _M) in _res.items():
        _cab = f"**Sistema com incógnitas ${_t}_\\ell$: {_r}**"
        if _M:
            _cab += "\n\n| local | modelo |\n|---|---|\n" + "\n".join(f"| {l} | `{m}` |" for l, m in _M.items())
        _out.append(_cab)
    mo.md("\n\n".join(_out) + "\n\n"
          + ("Os dois sistemas concordam: o CFA é parcialmente correto e seguro (`sat`) ou não é (`unsat`). "
             "Os modelos diferem porque $P_\\ell$ descreve o estado à entrada de $\\ell$ e $Q_\\ell$ à saída."))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## O PDR visto pelos transformadores de predicados

    O PDR constrói por aproximações os dois predicados $R$ e $U$ ao mesmo tempo:

    * os *frames* sobre-aproximam $sp$: $F_i\land T\to F_{i+1}'$ é $sp_\Sigma(F_i)\to F_{i+1}$;
    * as obrigações de prova vêm de $pre$: o predecessor de um cubo $s$ é um cubo **contido** em $pre_\Sigma(s)$;
      com inteiros calcula-o o **MBP** (*model based projection*), sem eliminar o quantificador de $pre$;
    * a pergunta de bloqueio "$F_{i-1}\land T\land s'$ é satisfazível?" é "$sp_\Sigma(F_{i-1})\land s$ é satisfazível?",
      equivalente a "$F_{i-1}\land pre_\Sigma(s)$ é satisfazível?";
    * um lema $\neg s$ em $F_i$ regista que $sp_\Sigma(F_{i-1})\to\neg s$.

    Quando $F_i\leftrightarrow F_{i+1}$, o *frame* satisfaz $sp_\Sigma(F_i)\to F_i$ e é o modelo $R$ do sistema de CHCs.
    (A implementação completa está em `pdr_lia.py`.)

    Ilustração com o SFOTS **saltos** ($x'=x+3\lor x'=x-2$), o cubo $s\equiv x\ge 7\land x\le 8$ e o *frame*
    $F\equiv x\ge 0\land x\le 6$:
    """)
    return


@app.cell
def _(mo, sem_q, valida, z3):
    _x, _x_ = z3.Ints("x x_")
    _T = z3.Or(_x_ == _x + 3, _x_ == _x - 2)
    _s = z3.And(_x >= 7, _x <= 8)
    _F = z3.And(_x >= 0, _x <= 6)
    _s_ = z3.substitute(_s, (_x, _x_))

    def _mbp(model, elim, fml):
        n = len(elim)
        arr = (z3.z3types.Ast * n)(*[v.as_ast() for v in elim])
        return z3.ExprRef(z3.Z3_qe_model_project(fml.ctx_ref(), model.model, n, arr, fml.as_ast()), fml.ctx)

    _pre_s = sem_q(z3.Exists([_x_], z3.And(_T, _s_)))
    _sp_F = sem_q(z3.Exists([_x], z3.And(_T, _F)))     # predicado em x_
    _sv = z3.Solver()
    _sv.add(_F, _T, _s_)
    _r = _sv.check()
    if _r == z3.sat:
        _m = _sv.model()
        _cubo = z3.simplify(_mbp(_m, [_x_], z3.And(_F, _T, _s_)))
        _txt = f"""
    * $pre_\\Sigma(s)$ (eliminação exata do quantificador) = `{_pre_s}`
    * a pergunta de bloqueio $F\\land T\\land s'$ é **sat**, com o modelo `x = {_m[_x]}, x' = {_m[_x_]}`
    * MBP de $\\exists x'\\cdot F\\land T\\land s'$ guiado por esse modelo = `{_cubo}`
    * o cubo contém o estado do modelo: **{valida(z3.Implies(_x == _m[_x], _cubo))}**;
      está contido em $pre_\\Sigma(s)$: **{valida(z3.Implies(_cubo, _pre_s))}**; e em $F$: **{valida(z3.Implies(_cubo, _F))}**
    * a mesma pergunta pela via de $sp$: $sp_\\Sigma(F)\\land s$ é sat? **{not valida(z3.Not(z3.And(_sp_F, _s_)))}**;
      pela via de $pre$: $F\\land pre_\\Sigma(s)$ é sat? **{not valida(z3.Not(z3.And(_F, _pre_s)))}**

    O cubo devolvido pelo MBP é a nova obrigação de prova (um conjunto de estados, não um estado concreto): é isto que
    permite ao PDR convergir em domínios infinitos.
    """
    else:
        _txt = "a pergunta de bloqueio é unsat: aprende-se o lema ¬s."
    mo.md(_txt)
    return


if __name__ == "__main__":
    app.run()
