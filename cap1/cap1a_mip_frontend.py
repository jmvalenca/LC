import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import marimo as mo
    import matplotlib.pyplot as plt
    import numpy as np
    from cap1a_mip_backend import (
        branch_and_bound, brute_force, cutting_plane, ipm_standard, make_problem, mip_solve,
        regra_antiga, solve_lp,
    )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Cap. 1a · Um *solver* MIP a partir do zero

    Este notebook acompanha as secções «Problemas de Programação», «Algoritmos para a Programação
    Inteira Binária», «Algoritmo *branch-and-bound*» e «Algoritmo do plano de corte» do
    *Capítulo 1a: Terminologia, Decidibilidade, Satisfabilidade e Realização*.

    O objetivo final é um *solver* MIP (*mixed integer programming*) para problemas

    $$
    \min_{x}\; c^\top x \quad\text{s.a.}\quad A_{ub}\,x \le b_{ub},\quad A_{eq}\,x = b_{eq},\quad
    0 \le x_i \le 1,\quad x_i \in \{0,1\}\ \text{para}\ i \in I,
    $$

    em que as variáveis em $I$ são inteiras (logo binárias) e as restantes são reais em $[0,1]$.
    Construímos, por esta ordem:

    1. um *solver* LP pelo **método dos pontos interiores** (primal-dual, preditor-corretor de Mehrotra);
    2. a passagem da solução interior a um **vértice** (purificação), necessária para obter a base do Simplex;
    3. o algoritmo **branch-and-bound** (o *split-and-bound* do texto);
    4. o algoritmo do **plano de corte**, com cortes de Gomory;
    5. o **MIP**: rondas de cortes na raiz seguidas de branch-and-bound (*cut-and-branch*).

    Só usamos `numpy`. No fim, se o `scipy` estiver instalado, os resultados são comparados com o
    `scipy.optimize.milp` (HiGHS); caso contrário, com uma enumeração exaustiva das variáveis inteiras.
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 1. Programação linear pelo método dos pontos interiores

    Escrevemos o LP na **forma padrão** $\min c^\top z$ s.a. $A z = b$, $z \ge 0$. As condições de
    otimalidade (KKT) são, com multiplicadores $y$ e folgas duais $s$:

    $$
    A z = b, \qquad A^\top y + s = c, \qquad z_i\, s_i = 0, \qquad z, s \ge 0 .
    $$

    O método primal-dual segue o **caminho central** $z_i s_i = \mu$, com $\mu \to 0$, mantendo
    $z, s > 0$. Em cada iteração resolve-se o sistema de Newton

    $$
    A\,\Delta z = r_p,\qquad A^\top \Delta y + \Delta s = r_d,\qquad
    S\,\Delta z + Z\,\Delta s = r_{zs},
    $$

    com $r_p = b - Az$, $r_d = c - A^\top y - s$, que se reduz às **equações normais**
    $A D A^\top \Delta y = \cdots$, com $D = Z S^{-1}$ (fatorização de Cholesky).

    O passo **preditor** usa $r_{zs} = -ZSe$ (direção afim). Daí sai o parâmetro de centragem
    $\sigma = (\mu_{\text{aff}}/\mu)^3$, e o passo **corretor** usa
    $r_{zs} = -ZSe - \Delta Z_{\text{aff}}\Delta S_{\text{aff}} e + \sigma\mu e$.
    Ao contrário do Simplex, o número de iterações quase não depende da dimensão, e o método é
    polinomial.
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    O método supõe que o LP é viável. Para **detetar inviabilidade** (indispensável no branch-and-bound)
    usa-se uma **fase I**: minimizar a soma de variáveis artificiais $t$ em $Az + t = b$ (com $b \ge 0$).
    O LP é viável sse esse mínimo é $0$. Antes disso removem-se linhas dependentes de $A$
    (e verifica-se que são consistentes).

    Duas salvaguardas tratam os casos em que o conjunto viável não tem interior (por exemplo, quando o
    branch-and-bound fixa variáveis): o método aceita a solução quando estagna com resíduos muito
    pequenos e, se a fase II falhar, resolve uma formulação *big-M* com as artificiais.
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Exemplo: o caminho dos pontos interiores

    $\max\ x_1 + 2x_2$ s.a. $x_1 + x_2 \le 1.5$, $-x_1 + x_2 \le 0.5$, $0 \le x_1, x_2 \le 1$.
    Na forma padrão: $z = (x_1, x_2, s_1, s_2, w_1, w_2)$, com folgas $s$ das desigualdades e
    $w_i = 1 - x_i$. O gráfico mostra os iterados $(x_1, x_2)$: atravessam o interior e convergem
    para o vértice ótimo $(0.5, 1)$.
    """)
    return


@app.cell
def _():
    _c = np.array([-1.0, -2.0, 0, 0, 0, 0])
    _A = np.array([[1, 1, 1, 0, 0, 0], [-1, 1, 0, 1, 0, 0],
                   [1, 0, 0, 0, 1, 0], [0, 1, 0, 0, 0, 1]], float)
    _b = np.array([1.5, 0.5, 1, 1])
    _path = []
    _st, _z, _y, _s, _it = ipm_standard(_c, _A, _b, path=_path)
    _P = np.array(_path)[:, :2]

    _fig, _ax = plt.subplots(figsize=(4.5, 4.5))
    _poly = np.array([[0, 0], [1, 0], [1, 0.5], [0.5, 1], [0, 0.5], [0, 0]])
    _ax.fill(_poly[:, 0], _poly[:, 1], alpha=0.15)
    _ax.plot(_poly[:, 0], _poly[:, 1], lw=1)
    _ax.plot(_P[:, 0], _P[:, 1], "o-", ms=4)
    _ax.plot([0.5], [1], "r*", ms=14)
    _ax.set_xlim(-0.05, 1.1); _ax.set_ylim(-0.05, 1.1); _ax.set_aspect("equal")
    _ax.set_xlim(-0.05, 1.1); _ax.set_ylim(-0.05, 1.1); _ax.set_aspect("equal")
    _ax.set_xlim(-0.05, 1.1); _ax.set_ylim(-0.05, 1.1); _ax.set_aspect("equal")
    _ax.set_xlabel("$x_1$"); _ax.set_ylabel("$x_2$")
    _ax.set_xlabel("$x_1$"); _ax.set_ylabel("$x_2$")
    _ax.set_title(f"{_st}: {_it} iterações, x = {np.round(_z[:2], 6)}")
    _fig
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 2. O problema MIP e a sua relaxação linear

    Um problema é um dicionário com $c$, $A_{ub}$, $b_{ub}$, $A_{eq}$, $b_{eq}$ e a máscara `integer`
    das variáveis inteiras. A **relaxação linear** com limites $lb \le x \le ub$ (o branch-and-bound
    altera-os) passa à forma padrão com

    $$
    z = (x', s, w),\qquad x = lb + x',\qquad A_{ub}x + s = b_{ub},\qquad x' + w = ub - lb .
    $$

    As variáveis com $lb = ub$ (fixadas por ramificação) saem do problema.

    **Do ponto interior ao vértice.** O método dos pontos interiores converge para o *centro* da face
    ótima, que pode não ser um vértice. Os cortes de Gomory precisam de uma **base** (o quadro do
    Simplex). Por isso a solução é **purificada**: enquanto as colunas das variáveis positivas forem
    linearmente dependentes, desloca-se $z$ ao longo de uma direção $d$ do núcleo ($Ad = 0$), com
    $c^\top d \le 0$, até uma variável se anular. O resultado é um vértice ótimo, e as variáveis
    positivas (completadas até à característica de $A$) formam a base.

    Para cada variável da forma padrão guarda-se ainda a expressão afim $z_k = \alpha_k + \beta_k^\top x$
    e se é inteira, para exprimir os cortes nas variáveis originais. Uma folga $s_i$ é inteira quando
    a linha $i$ tem coeficientes inteiros só nas variáveis inteiras e $b_i$ é inteiro.
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 3. Branch-and-bound

    É o *split-and-bound* do texto aplicado à relaxação linear:

    1. resolve-se o LP do nó; se for inviável, ou se o seu valor não for melhor do que a melhor
       solução inteira já encontrada (o **incumbente**), o nó é podado (*bound*);
    2. se a solução satisfaz a integralidade, atualiza-se o incumbente;
    3. senão escolhe-se a variável inteira mais fracionária $x_j$ e criam-se dois nós, com $x_j = 0$
       e $x_j = 1$ (*split*).

    Os nós são explorados pelo **melhor limite primeiro** (uma fila de prioridade ordenada pelo valor
    do LP). Como cada ramificação fixa uma variável binária, a árvore é finita e o algoritmo termina.
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Exemplo: mochila binária

    Itens com valor $v$ e peso $p$, capacidade $W$: $\max \sum v_i x_i$ s.a. $\sum p_i x_i \le W$,
    $x \in \{0,1\}^n$ (minimizamos $-v^\top x$).
    """)
    return


@app.cell
def _():
    _v = np.array([10, 13, 7, 8, 9, 4, 11, 6], float)
    _p = np.array([5, 7, 4, 4, 5, 2, 6, 3], float)
    _W = 17
    _P = make_problem(-_v, [_p], [_W], integer=np.ones(len(_v), bool))
    _lp = solve_lp(_P)
    _bb = branch_and_bound(_P)
    mo.md(f'''
    - relaxação linear: valor ${-_lp["obj"]:.4f}$, $x = {np.round(_lp["x"], 3).tolist()}$
    - branch-and-bound: **{_bb["status"]}**, valor ${-_bb["obj"]:.0f}$,
      $x = {np.round(_bb["x"]).astype(int).tolist()}$, {_bb["nodes"]} nós
    ''')
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 4. Plano de corte com cortes de Gomory

    Seja $x^\ast$ o vértice ótimo da relaxação e $x_k$ uma variável inteira **básica** com valor
    fracionário. A linha do quadro do Simplex é

    $$
    x_k + \sum_{j \in N} \bar a_j\, z_j = \bar b, \qquad \bar b = x_k^\ast,
    $$

    com $N$ as variáveis não básicas (todas nulas em $x^\ast$). Seja $f(a) = a - \lfloor a\rfloor$ e
    $f_0 = f(\bar b) \in (0,1)$.

    **Problemas inteiros puros** (todas as $z_j$ inteiras): o corte fracionário de Gomory, que é o do
    texto, é $\sum_{j\in N} f(\bar a_j)\, z_j \ge f_0$.

    **Problemas mistos**: usa-se o corte de Gomory inteiro-misto (GMI),

    $$
    \sum_{\substack{j\ \text{inteira}\\ f_j \le f_0}} \frac{f_j}{f_0}\, z_j
    + \sum_{\substack{j\ \text{inteira}\\ f_j > f_0}} \frac{1-f_j}{1-f_0}\, z_j
    + \sum_{\substack{j\ \text{real}\\ \bar a_j > 0}} \frac{\bar a_j}{f_0}\, z_j
    + \sum_{\substack{j\ \text{real}\\ \bar a_j < 0}} \frac{-\bar a_j}{1-f_0}\, z_j \;\ge\; 1,
    \qquad f_j = f(\bar a_j).
    $$

    Ambos são **válidos** (nenhuma solução inteira é eliminada) e **separam** $x^\ast$: em $x^\ast$ o
    lado esquerdo vale $0$. Substituindo $z_j = \alpha_j + \beta_j^\top x$, o corte passa a uma
    desigualdade $g^\top x \le h$ nas variáveis originais, que se **acrescenta** ao problema.

    Na prática filtram-se os cortes: exige-se uma violação normalizada mínima (eficácia) e rejeitam-se
    cortes quase paralelos aos existentes, porque estes deixam o LP mal condicionado. O plano de corte
    puro pode por isso **estagnar** (`stalled`) antes de chegar a uma solução inteira; é o que motiva o
    MIP da secção 5.
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Exemplo: a regra antiga do texto e os cortes de Gomory

    A versão anterior do texto substituía $c_0$ por $\lfloor c^\ast\rfloor$, com $c^\ast = \sum_i c_i x^\ast_i$
    calculado na solução do LP. Isso **não é um corte válido**: as soluções inteiras só garantem
    $\sum_i c_i w_i \le c_0$. Com o problema binário

    $$
    -2x_1 - 3x_2 \le -3,\qquad 2x_1 + 2x_2 + 2x_3 \le 4,\qquad 3x_1 - 3x_2 - 3x_3 \le -1,
    $$

    que tem a solução $(0,1,0)$, a regra antiga responde `unsat`. Os cortes de Gomory encontram a solução.
    """)
    return


@app.cell
def _():
    _P = make_problem(np.zeros(3), [[-2, -3, 0], [2, 2, 2], [3, -3, -3]], [-3, 4, -1],
                      integer=np.ones(3, bool))
    _st_old, _log = regra_antiga(_P)
    _cp = cutting_plane(_P)
    mo.vstack([
        mo.md(f"**Regra antiga:** `{_st_old}`"),
        mo.ui.table(_log, selection=None),
        mo.md(f"**Cortes de Gomory:** `{_cp['status']}`, $x = {np.round(_cp['x']).astype(int).tolist()}$, "
              f"{len(_cp['cuts'])} corte(s)"),
        mo.ui.table(_cp["history"], selection=None),
    ])
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 5. O *solver* MIP: cortes na raiz + branch-and-bound

    Os dois algoritmos complementam-se. Os cortes apertam a relaxação (o limite inferior sobe), mas
    sozinhos podem estagnar. O branch-and-bound termina sempre, mas a árvore pode ser grande se a
    relaxação for fraca. O *solver* faz algumas rondas de cortes de Gomory na raiz e depois o
    branch-and-bound sobre o problema com os cortes (*cut-and-branch*).

    Os cortes gerados na raiz, com os limites originais $[0,1]$, são **globalmente válidos** e podem
    ficar em todos os nós. Cortes gerados dentro da árvore só seriam válidos na subárvore
    (*branch-and-cut*), e não os usamos aqui.
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Exemplo misto: localização de armazéns com capacidades

    $m$ armazéns candidatos (binárias $y_i$: abrir o armazém $i$, custo fixo $f_i$, capacidade $Q_i$)
    servem $k$ clientes com procura $q_j$. A variável real $x_{ij} \in [0,1]$ é a fração da procura do
    cliente $j$ servida pelo armazém $i$ (custo $d_{ij}$):

    $$
    \min \sum_i f_i y_i + \sum_{ij} d_{ij} x_{ij}\quad\text{s.a.}\quad
    \sum_i x_{ij} = 1,\qquad \sum_j q_j\, x_{ij} \le Q_i\, y_i .
    $$

    A relaxação abre os armazéns "em parte" ($0 < y_i < 1$), por isso o seu limite fica longe do ótimo.
    Os cortes sobem o limite mas estagnam; o branch-and-bound fecha a diferença, e com os cortes da
    raiz precisa de menos nós.
    """)
    return


@app.cell
def _():
    _rng = np.random.default_rng(1)
    _m, _k = 4, 6
    _f = np.array([12.0, 9.0, 14.0, 8.0])
    _d = np.round(_rng.uniform(1, 10, (_m, _k)), 1)
    _q = _rng.integers(2, 6, _k).astype(float)          # procuras
    _Q = np.array([10.0, 8.0, 12.0, 7.0])               # capacidades
    _n = _m + _m * _k                                   # variáveis: y (m), x (m*k)
    _X = lambda i, j: _m + i * _k + j                   # índice de x_ij
    _c = np.concatenate([_f, _d.ravel()])
    _Aeq = np.zeros((_k, _n)); _beq = np.ones(_k)
    _Aeq = np.zeros((_k, _n)); _beq = np.ones(_k)
    for _j in range(_k):
        for _i in range(_m):
            _Aeq[_j, _X(_i, _j)] = 1
    _Aub = np.zeros((_m, _n)); _bub = np.zeros(_m)
    _Aub = np.zeros((_m, _n)); _bub = np.zeros(_m)
    for _i in range(_m):
        for _j in range(_k):
            _Aub[_i, _X(_i, _j)] = _q[_j]
        _Aub[_i, _i] = -_Q[_i]
    _integ = np.zeros(_n, bool); _integ[:_m] = True
    _integ = np.zeros(_n, bool); _integ[:_m] = True
    _P = make_problem(_c, _Aub, _bub, _Aeq, _beq, _integ)

    _lp = solve_lp(_P)
    _bb = branch_and_bound(_P)
    _cp = cutting_plane(_P, max_rounds=20)
    _mip = mip_solve(_P, root_rounds=3)
    mo.md(f'''
    | método | estado | custo | armazéns abertos | nós | cortes |
    |---|---|---|---|---|---|
    | relaxação LP | {_lp["status"]} | {_lp["obj"]:.3f} | $y = {np.round(_lp["x"][:_m], 3).tolist()}$ | – | – |
    | branch-and-bound | {_bb["status"]} | {_bb["obj"]:.3f} | {np.round(_bb["x"][:_m]).astype(int).tolist()} | {_bb["nodes"]} | – |
    | plano de corte | {_cp["status"]} | {_cp["obj"]:.3f} | {np.round(_cp["x"][:_m], 3).tolist()} | – | {len(_cp["cuts"])} |
    | MIP | {_mip["status"]} | {_mip["obj"]:.3f} | {np.round(_mip["x"][:_m]).astype(int).tolist()} | {_mip["nodes"]} | {_mip["cuts"]} |
    ''')
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 6. Validação em instâncias aleatórias

    Gera instâncias aleatórias com restrições de tipo mochila (coeficientes não negativos) e restrições
    de sinal misto, e compara os três algoritmos com a referência: `scipy.optimize.milp` (HiGHS), se
    estiver instalado, senão a enumeração exaustiva. Para o plano de corte puro, quando estagna, só se
    verifica que o limite obtido não ultrapassa o ótimo.
    """)
    return


@app.cell
def _():
    n_ui = mo.ui.slider(4, 14, value=10, label="variáveis n")
    m_ui = mo.ui.slider(1, 8, value=4, label="restrições")
    p_ui = mo.ui.slider(0.0, 1.0, step=0.1, value=0.7, label="fração de inteiras")
    N_ui = mo.ui.slider(5, 100, step=5, value=30, label="instâncias")
    r_ui = mo.ui.slider(0, 10, value=3, label="rondas de cortes na raiz (MIP)")
    seed_ui = mo.ui.number(value=1, label="semente")
    mo.vstack([mo.hstack([n_ui, m_ui, p_ui]), mo.hstack([N_ui, r_ui, seed_ui])])
    return N_ui, m_ui, n_ui, p_ui, r_ui, seed_ui


@app.cell
def _(N_ui, m_ui, n_ui, p_ui, r_ui, seed_ui):
    try:
        from scipy.optimize import Bounds, LinearConstraint, milp

        def _ref(P):
            _cons = []
            if len(P["b_ub"]):
                _cons.append(LinearConstraint(P["A_ub"], -np.inf, P["b_ub"]))
            if len(P["b_eq"]):
                _cons.append(LinearConstraint(P["A_eq"], P["b_eq"], P["b_eq"]))
            _r = milp(P["c"], constraints=_cons, integrality=P["integer"].astype(int),
                      bounds=Bounds(0, 1))
            return _r.fun if _r.status == 0 else None
        _refname = "scipy.optimize.milp (HiGHS)"
    except ImportError:
        def _ref(P):
            return brute_force(P)["obj"]
        _refname = "enumeração exaustiva"

    _rng = np.random.default_rng(int(seed_ui.value))
    _rows, _ok = [], {"B&B": 0, "plano de corte": 0, "MIP": 0}
    for _t in range(N_ui.value):
        _n, _m = n_ui.value, m_ui.value
        _c = -_rng.integers(1, 20, _n).astype(float)
        _A = _rng.integers(0, 10, (_m, _n)).astype(float)
        _b = np.floor(_A.sum(1) * _rng.uniform(0.3, 0.6, _m))
        _A = np.vstack([_A, _rng.integers(-3, 4, (2, _n))])
        _b = np.concatenate([_b, _rng.integers(0, 4, 2)])
        _P = make_problem(_c, _A, _b, integer=_rng.random(_n) < p_ui.value)
        _R = _ref(_P)
        _bb = branch_and_bound(_P)
        _cp = cutting_plane(_P, max_rounds=30)
        _mip = mip_solve(_P, root_rounds=r_ui.value)

        def _same(r):
            if _R is None:
                return r["status"] == "infeasible"
            return r["status"] == "optimal" and abs(r["obj"] - _R) < 1e-5

        _ok["B&B"] += _same(_bb)
        _ok["MIP"] += _same(_mip)
        _cp_ok = _same(_cp) or (_cp["status"] in ("stalled", "max_rounds", "numerical")
                                and _R is not None and _cp["obj"] <= _R + 1e-6)
        _ok["plano de corte"] += _cp_ok
        _rows.append({"#": _t, "ótimo": None if _R is None else round(_R, 4),
                      "B&B": _bb["status"], "nós B&B": _bb["nodes"],
                      "plano de corte": _cp["status"],
                      "limite PC": None if _cp.get("obj") is None else round(_cp["obj"], 4),
                      "MIP": _mip["status"], "nós MIP": _mip["nodes"], "cortes MIP": _mip["cuts"]})
    mo.vstack([
        mo.md(f"Referência: **{_refname}**. Acertos em {N_ui.value} instâncias: "
              + ", ".join(f"{k}: **{v}**" for k, v in _ok.items())),
        mo.ui.table(_rows, selection=None),
    ])
    return


if __name__ == "__main__":
    app.run()
