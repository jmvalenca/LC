import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import heapq
    import itertools

    import marimo as mo
    import matplotlib.pyplot as plt
    import numpy as np
    return heapq, itertools, mo, np, plt,


@app.cell(hide_code=True)
def _(mo):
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
def _(mo):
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


@app.cell
def _(np):
    def ipm_standard(c, A, b, tol=1e-9, maxit=200, path=None):
        """Pontos interiores (Mehrotra) para min c.z, A z = b, z >= 0.

        Supõe A com linhas linearmente independentes e o problema viável e limitado.
        Se `path` for uma lista, guarda nela os iterados z.
        Devolve (estado, z, y, s, iterações)."""
        m, n = A.shape
        if m == 0:
            z = np.zeros(n)
            return ("optimal", z, np.zeros(0), c.copy(), 0)
        reg = 1e-12
        AAt = A @ A.T + reg * np.eye(m)
        # ponto inicial de Mehrotra
        z = A.T @ np.linalg.solve(AAt, b)
        y = np.linalg.solve(AAt, A @ c)
        s = c - A.T @ y
        z += max(-1.5 * z.min(), 0.0)
        s += max(-1.5 * s.min(), 0.0)
        zs = z @ s
        z += 0.5 * zs / max(s.sum(), 1e-300) + 1e-8
        s += 0.5 * zs / max(z.sum(), 1e-300) + 1e-8

        nb, nc = 1 + np.linalg.norm(b), 1 + np.linalg.norm(c)

        def max_step(v, dv):
            neg = dv < 0
            return min(1.0, (-v[neg] / dv[neg]).min()) if neg.any() else 1.0

        for it in range(1, maxit + 1):
            if path is not None:
                path.append(z.copy())
            rp = b - A @ z
            rd = c - A.T @ y - s
            mu = z @ s / n
            if (np.linalg.norm(rp) / nb < tol and np.linalg.norm(rd) / nc < tol
                    and mu < tol * (1 + abs(c @ z))):
                return ("optimal", z, y, s, it)
            D = np.clip(z / s, 1e-14, 1e14)
            M = (A * D) @ A.T + reg * np.eye(m)
            if not np.all(np.isfinite(M)):
                return ("numerical", z, y, s, it)
            try:
                L = np.linalg.cholesky(M)
                solveM = lambda r: np.linalg.solve(L.T, np.linalg.solve(L, r))  # noqa: E731
            except np.linalg.LinAlgError:
                solveM = lambda r: np.linalg.lstsq(M, r, rcond=None)[0]  # noqa: E731

            def direction(rxs):
                # A dz = rp ; A^T dy + ds = rd ; S dz + Z ds = rxs
                t = (rxs - z * rd) / s
                dy = solveM(rp - A @ t)
                dz = t + D * (A.T @ dy)
                ds = rd - A.T @ dy
                return dz, dy, ds

            try:
                # preditor (afim)
                dz_a, dy_a, ds_a = direction(-z * s)
                ap, ad = max_step(z, dz_a), max_step(s, ds_a)
                mu_aff = (z + ap * dz_a) @ (s + ad * ds_a) / n
                sigma = (mu_aff / mu) ** 3
                # corretor
                dz, dy, ds = direction(-z * s - dz_a * ds_a + sigma * mu)
            except np.linalg.LinAlgError:
                return ("numerical", z, y, s, it)
            ap = min(1.0, 0.99 * max_step(z, dz))
            ad = min(1.0, 0.99 * max_step(s, ds))
            z, y, s = z + ap * dz, y + ad * dy, s + ad * ds
            if not (np.all(np.isfinite(z)) and np.all(np.isfinite(s))):
                return ("numerical", z, y, s, it)
            if max(ap, ad) < 1e-10:                 # estagnação
                break
        # sem convergência à tolerância pedida: aceita se os resíduos forem pequenos
        # (acontece quando o conjunto viável não tem interior)
        rp, rd = b - A @ z, c - A.T @ y - s
        if (np.linalg.norm(rp) / nb < 1e-7 and np.linalg.norm(rd) / nc < 1e-7
                and z @ s / n < 1e-7 * (1 + abs(c @ z))):
            return ("optimal", z, y, s, it)
        return ("maxit", z, y, s, it)
    return (ipm_standard,)


@app.cell(hide_code=True)
def _(mo):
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


@app.cell
def _(ipm_standard, np):
    def independent_rows(A, b, tol=1e-9):
        """Remove linhas dependentes de [A | b]. Devolve (A', b', consistente)."""
        keep = []
        for i in range(A.shape[0]):
            if np.linalg.matrix_rank(A[keep + [i]], tol=tol) > len(keep):
                keep.append(i)
            else:
                # linha i é combinação das anteriores: o lado direito tem de bater certo
                K = A[keep]
                lam = np.linalg.lstsq(K.T, A[i], rcond=None)[0]
                if abs(lam @ b[keep] - b[i]) > 1e-7 * (1 + abs(b[i])):
                    return A[keep], b[keep], False
        return A[keep], b[keep], True

    def ipm_two_phase(c, A, b, tol=1e-9):
        """Fase I (artificiais) para detetar inviabilidade; fase II com o objetivo."""
        A, b, ok = independent_rows(A, b)
        if not ok:
            return dict(status="infeasible", iters=0)
        m, n = A.shape
        sgn = np.where(b < 0, -1.0, 1.0)
        A1, b1 = A * sgn[:, None], b * sgn
        c1 = np.concatenate([np.zeros(n), np.ones(m)])
        st, z1, _, _, it1 = ipm_standard(c1, np.hstack([A1, np.eye(m)]), b1, tol)
        if z1[n:].sum() > 1e-6 * (1 + np.abs(b1).sum()):
            return dict(status="infeasible", iters=it1)
        if not np.any(c):                       # problema de viabilidade: basta a fase I
            return dict(status="optimal", z=np.maximum(z1[:n], 0.0), iters=it1, A=A, b=b)
        st, z, _, _, it2 = ipm_standard(c, A, b, tol)
        if st != "optimal":
            # salvaguarda: formulação "big-M" com artificiais (tem sempre interior)
            M = 1e4 * (1 + np.abs(c).max())
            cM = np.concatenate([c, M * np.ones(m)])
            st, zM, _, _, it3 = ipm_standard(cM, np.hstack([A1, np.eye(m)]), b1, tol)
            it2 += it3
            if st == "optimal" and zM[n:].sum() < 1e-6 * (1 + np.abs(b1).sum()):
                z = np.maximum(zM[:n], 0.0)
            else:
                st = "numerical"
        return dict(status=st, z=z, iters=it1 + it2, A=A, b=b)
    return independent_rows, ipm_two_phase,


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Exemplo: o caminho dos pontos interiores

    $\max\ x_1 + 2x_2$ s.a. $x_1 + x_2 \le 1.5$, $-x_1 + x_2 \le 0.5$, $0 \le x_1, x_2 \le 1$.
    Na forma padrão: $z = (x_1, x_2, s_1, s_2, w_1, w_2)$, com folgas $s$ das desigualdades e
    $w_i = 1 - x_i$. O gráfico mostra os iterados $(x_1, x_2)$: atravessam o interior e convergem
    para o vértice ótimo $(0.5, 1)$.
    """)
    return


@app.cell
def _(ipm_standard, np, plt):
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
    _ax.set_xlabel("$x_1$"); _ax.set_ylabel("$x_2$")
    _ax.set_title(f"{_st}: {_it} iterações, x = {np.round(_z[:2], 6)}")
    _fig
    return


@app.cell(hide_code=True)
def _(mo):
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


@app.cell
def _(np):
    def make_problem(c, A_ub=None, b_ub=None, A_eq=None, b_eq=None, integer=None):
        c = np.asarray(c, float)
        n = len(c)
        A_ub = np.zeros((0, n)) if A_ub is None else np.asarray(A_ub, float).reshape(-1, n)
        b_ub = np.zeros(0) if b_ub is None else np.asarray(b_ub, float)
        A_eq = np.zeros((0, n)) if A_eq is None else np.asarray(A_eq, float).reshape(-1, n)
        b_eq = np.zeros(0) if b_eq is None else np.asarray(b_eq, float)
        integer = np.zeros(n, bool) if integer is None else np.asarray(integer, bool)
        return dict(c=c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, integer=integer,
                    cut_rows=np.zeros(len(b_ub), bool))

    def add_cuts(P, cuts):
        """Devolve uma cópia de P com os cortes (g, h): g.x <= h acrescentados a A_ub."""
        if not cuts:
            return P
        Q = dict(P)
        Q["A_ub"] = np.vstack([P["A_ub"]] + [g[None, :] for g, _ in cuts])
        Q["b_ub"] = np.concatenate([P["b_ub"], [h for _, h in cuts]])
        Q["cut_rows"] = np.concatenate([P["cut_rows"], np.ones(len(cuts), bool)])
        return Q

    def frac(a):
        return a - np.floor(a)

    def is_integral(x, integer, tol=1e-6):
        return bool(np.all(np.abs(x[integer] - np.round(x[integer])) <= tol))
    return add_cuts, frac, is_integral, make_problem,


@app.cell
def _(np):
    def purify(c, A, b, z, tol=1e-9):
        """Move z (ótimo, interior) ao longo de direções do núcleo de A sem piorar o
        objetivo até chegar a um vértice; devolve (vértice, índices básicos)."""
        m, N = A.shape
        z = np.where(z < tol, 0.0, z)
        for _ in range(N + 1):
            F = np.where(z > tol)[0]
            if len(F) == 0:
                break
            _, S, Vt = np.linalg.svd(A[:, F])
            rank = int((S > 1e-9 * max(S.max(), 1)).sum()) if len(S) else 0
            if rank == len(F):
                break
            d = np.zeros(N)
            d[F] = Vt[-1]
            if c @ d > 0:
                d = -d
            neg = d < -1e-14
            if not neg.any():
                d, neg = -d, d > 1e-14
            ratios = -z[neg] / d[neg]
            k = np.where(neg)[0][np.argmin(ratios)]
            z = z + ratios.min() * d
            z[k] = 0.0
            z = np.where(z < tol, 0.0, z)
        # completar a base com colunas que aumentem a característica
        basis = list(np.where(z > tol)[0])
        for j in np.argsort(-z):
            if len(basis) == m:
                break
            if j not in basis and np.linalg.matrix_rank(A[:, basis + [j]]) > len(basis):
                basis.append(j)
        basis = np.array(sorted(basis))
        if len(basis) == m:
            zb = np.linalg.solve(A[:, basis], b)
            if zb.min() > -1e-7:
                z = np.zeros(N)
                z[basis] = np.maximum(zb, 0.0)
                return z, basis
        return z, None
    return (purify,)


@app.cell
def _(ipm_two_phase, np, purify):
    def solve_lp(P, lb=None, ub=None):
        """Relaxação linear de P com limites lb <= x <= ub.

        Constrói a forma padrão  z = [x', s, w]  com  x = lb + x',  A_ub x + s = b_ub,
        x' + w = ub - lb;  resolve por pontos interiores e purifica a solução até um
        vértice (solução básica), cuja base é usada pelos cortes de Gomory."""
        c, A_ub, b_ub, A_eq, b_eq = P["c"], P["A_ub"], P["b_ub"], P["A_eq"], P["b_eq"]
        n = len(c)
        lb = np.zeros(n) if lb is None else np.asarray(lb, float)
        ub = np.ones(n) if ub is None else np.asarray(ub, float)
        if np.any(ub < lb - 1e-12):
            return dict(status="infeasible")
        F = np.where(ub - lb > 1e-12)[0]          # variáveis não fixadas
        nf, m1, m2 = len(F), len(b_ub), len(b_eq)
        A = np.zeros((m1 + m2 + nf, nf + m1 + nf))
        b = np.zeros(m1 + m2 + nf)
        A[:m1, :nf], A[:m1, nf:nf + m1] = A_ub[:, F], np.eye(m1)
        b[:m1] = b_ub - A_ub @ lb
        A[m1:m1 + m2, :nf] = A_eq[:, F]
        b[m1:m1 + m2] = b_eq - A_eq @ lb
        A[m1 + m2:, :nf], A[m1 + m2:, nf + m1:] = np.eye(nf), np.eye(nf)
        b[m1 + m2:] = (ub - lb)[F]
        cs = np.concatenate([c[F], np.zeros(m1 + nf)])
        res = ipm_two_phase(cs, A, b)
        if res["status"] != "optimal":
            return dict(status=res["status"])
        z, iters, A, b = res["z"], res["iters"], res["A"], res["b"]
        z, basis = purify(cs, A, b, z)
        x = lb.copy()
        x[F] += z[:nf]
        # tipo (inteiro?) e expressão afim  z_k = alpha_k + beta_k . x  de cada variável padrão
        integ = P["integer"]
        alpha = np.zeros(len(z))
        beta = np.zeros((len(z), n))
        is_int = np.zeros(len(z), bool)
        for k, j in enumerate(F):                 # x'_j = x_j - lb_j
            alpha[k], beta[k, j], is_int[k] = -lb[j], 1.0, integ[j]
        for i in range(m1):                       # s_i = b_i - A_i x
            k = nf + i
            alpha[k], beta[k] = b_ub[i], -A_ub[i]
            row = A_ub[i]
            is_int[k] = (not P["cut_rows"][i] and np.all(row[~integ] == 0)
                         and np.allclose(row, np.round(row)) and float(b_ub[i]).is_integer())
        for k2, j in enumerate(F):                # w_j = ub_j - x_j
            k = nf + m1 + k2
            alpha[k], beta[k, j], is_int[k] = ub[j], -1.0, integ[j]
        return dict(status="optimal", x=x, obj=float(c @ x), iters=iters,
                    std=dict(A=A, b=b, z=z, basis=basis, alpha=alpha, beta=beta,
                             is_int=is_int, nf=nf, F=F))
    return (solve_lp,)


@app.cell(hide_code=True)
def _(mo):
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


@app.cell
def _(heapq, itertools, np, solve_lp):
    def branch_and_bound(P, node_limit=20000, tol=1e-6, P0=None):
        """Branch-and-bound (melhor limite primeiro) sobre as variáveis inteiras.

        P0 (opcional) é o problema sem cortes, usado se um LP com cortes falhar
        numericamente."""
        n = len(P["c"])
        integ = P["integer"]
        stats = dict(nodes=0, lp_calls=0, numerical=0)

        def node_lp(lb, ub):
            stats["nodes"] += 1
            stats["lp_calls"] += 1
            lp = solve_lp(P, lb, ub)
            if lp["status"] not in ("optimal", "infeasible") and P0 is not None:
                stats["lp_calls"] += 1
                lp = solve_lp(P0, lb, ub)
            if lp["status"] not in ("optimal", "infeasible"):
                stats["numerical"] += 1
            return lp

        best_x, best = None, np.inf
        root = node_lp(np.zeros(n), np.ones(n))
        if root["status"] != "optimal":
            return dict(status=root["status"], **stats)
        heap = [(root["obj"], 0, np.zeros(n), np.ones(n), root["x"])]
        counter = itertools.count(1)
        while heap and stats["nodes"] < node_limit:
            bound, _, lb, ub, x = heapq.heappop(heap)
            if bound >= best - tol:
                continue
            fr = np.abs(x - np.round(x))
            fr[~integ] = 0
            if fr.max() <= tol:
                best, best_x = bound, x
                continue
            j = int(np.argmax(fr))                     # variável mais fracionária
            for val in (0.0, 1.0):
                lb2, ub2 = lb.copy(), ub.copy()
                lb2[j] = ub2[j] = val
                lp = node_lp(lb2, ub2)
                if lp["status"] == "optimal" and lp["obj"] < best - tol:
                    heapq.heappush(heap, (lp["obj"], next(counter), lb2, ub2, lp["x"]))
        status = "optimal" if best_x is not None else "infeasible"
        if heap and stats["nodes"] >= node_limit:
            status = "node_limit"
        elif stats["numerical"]:
            status += " (com nós numéricos: resultado não garantido)"
        return dict(status=status, x=best_x, obj=best if best_x is not None else None, **stats)
    return (branch_and_bound,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Exemplo: mochila binária

    Itens com valor $v$ e peso $p$, capacidade $W$: $\max \sum v_i x_i$ s.a. $\sum p_i x_i \le W$,
    $x \in \{0,1\}^n$ (minimizamos $-v^\top x$).
    """)
    return


@app.cell
def _(branch_and_bound, make_problem, mo, np, solve_lp):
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
def _(mo):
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


@app.cell
def _(add_cuts, frac, is_integral, np, solve_lp):
    def gomory_cuts(lp, P, max_cuts=10, tol=1e-6):
        """Cortes GMI  sum_j g_j z_j >= 1  das linhas com variável inteira básica
        fracionária, convertidos para a forma  g.x <= h  nas variáveis originais."""
        S = lp["std"]
        if S["basis"] is None:
            return []
        A, z, B = S["A"], S["z"], S["basis"]
        tab = np.linalg.solve(A[:, B], A)          # quadro: z_B + Ā_N z_N = z_B*
        nonbasic = np.setdiff1d(np.arange(A.shape[1]), B)
        cand = []
        for r, k in enumerate(B):
            if S["is_int"][k] and k < S["nf"]:      # variável original inteira
                f0 = frac(z[k])
                if tol < f0 < 1 - tol:
                    cand.append((abs(f0 - 0.5), r, k, f0))
        cand.sort()
        cuts = []
        for _, r, k, f0 in cand[:max_cuts]:
            g = np.zeros(A.shape[1])
            for j in nonbasic:
                a = tab[r, j]
                if abs(a) < 1e-12:
                    continue
                if S["is_int"][j]:
                    fj = frac(a)
                    if fj < 1e-12 or fj > 1 - 1e-12:
                        continue
                    g[j] = fj / f0 if fj <= f0 else (1 - fj) / (1 - f0)
                else:
                    g[j] = a / f0 if a > 0 else -a / (1 - f0)
            # sum g_j (alpha_j + beta_j . x) >= 1   <=>   (-g.beta) . x <= g.alpha - 1
            coef = -(g @ S["beta"])
            rhs = g @ S["alpha"] - 1.0
            scale = max(np.abs(coef).max(), 1e-12)
            if np.abs(coef).max() < 1e-9:
                continue
            cuts.append((coef / scale, rhs / scale))
        return cuts

    def select_cuts(new, old, x, min_efficacy=1e-4, max_parallel=0.999):
        """Filtra cortes: violação normalizada (eficácia) mínima em x e rejeição de
        cortes quase paralelos aos já existentes (evita LP's mal condicionados)."""
        chosen = []
        for g, h in new:
            nrm = np.linalg.norm(g)
            if (g @ x - h) / nrm < min_efficacy:
                continue
            if any(abs(g @ g2) / (nrm * np.linalg.norm(g2)) > max_parallel for g2, _ in old + chosen):
                continue
            chosen.append((g, h))
        return chosen

    def cutting_plane(P, max_rounds=50, cuts_per_round=10):
        """Plano de corte puro: resolve a relaxação, acrescenta cortes, repete."""
        cuts, hist = [], []
        last = None                                  # último LP resolvido com sucesso
        for rnd in range(max_rounds + 1):
            Q = add_cuts(P, cuts)
            lp = solve_lp(Q)
            if lp["status"] == "infeasible":
                return dict(status="infeasible", history=hist, cuts=cuts, P=Q)
            if lp["status"] != "optimal":            # dificuldade numérica: pára na ronda anterior
                cuts = cuts[:last["ncuts"]] if last else []
                st = dict(status="numerical", history=hist, cuts=cuts, P=add_cuts(P, cuts))
                if last:
                    st.update(x=last["x"], obj=last["obj"])
                return st
            last = dict(x=lp["x"], obj=lp["obj"], ncuts=len(cuts))
            hist.append(dict(ronda=rnd, limite=lp["obj"], cortes=len(cuts),
                             fracionarias=int((np.abs(lp["x"] - np.round(lp["x"]))[P["integer"]] > 1e-6).sum())))
            if is_integral(lp["x"], P["integer"]):
                return dict(status="optimal", x=lp["x"], obj=lp["obj"], history=hist, cuts=cuts, P=Q)
            new = select_cuts(gomory_cuts(lp, Q, cuts_per_round), cuts, lp["x"])
            if not new:
                return dict(status="stalled", x=lp["x"], obj=lp["obj"], history=hist, cuts=cuts, P=Q)
            cuts += new
        return dict(status="max_rounds", x=lp["x"], obj=lp["obj"], history=hist, cuts=cuts, P=Q)
    return cutting_plane, gomory_cuts, select_cuts,


@app.cell(hide_code=True)
def _(mo):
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
def _(is_integral, np, solve_lp):
    def regra_antiga(P, maxit=50):
        # o algoritmo da versão anterior do texto (só para comparação; está errado)
        A, b, log = P["A_ub"].copy(), P["b_ub"].copy(), []
        for it in range(maxit):
            Q = dict(P, A_ub=A, b_ub=b.copy())
            lp = solve_lp(Q)
            if lp["status"] == "infeasible":
                log.append(dict(iteração=it, passo="LP inviável", b=b.tolist(), x=None))
                return "unsat", log
            x = lp["x"]
            log.append(dict(iteração=it, passo="LP", b=b.tolist(), x=np.round(x, 4).tolist()))
            if is_integral(x, P["integer"]):
                return "sat", log
            cs = A @ x
            j = next((j for j, v in enumerate(cs) if abs(v - round(v)) > 1e-6), None)
            if j is None:
                return "bloqueado", log
            b[j] = np.floor(cs[j])
        return "maxit", log
    return (regra_antiga,)


@app.cell
def _(cutting_plane, make_problem, mo, np, regra_antiga):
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
def _(mo):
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


@app.cell
def _(branch_and_bound, cutting_plane, itertools, np, solve_lp):
    def mip_solve(P, root_rounds=5, cuts_per_round=10):
        """MIP: rondas de cortes de Gomory na raiz, depois branch-and-bound."""
        cp = cutting_plane(P, root_rounds, cuts_per_round)
        if cp["status"] in ("optimal", "infeasible"):
            return dict(status=cp["status"], x=cp.get("x"), obj=cp.get("obj"),
                        cuts=len(cp["cuts"]), nodes=0, root=cp["history"])
        bb = branch_and_bound(cp["P"], P0=P)
        return dict(status=bb["status"], x=bb.get("x"), obj=bb.get("obj"),
                    cuts=len(cp["cuts"]), nodes=bb["nodes"], root=cp["history"])

    def brute_force(P):
        """Referência: enumera as variáveis inteiras e resolve o LP nas restantes."""
        n = len(P["c"])
        I = np.where(P["integer"])[0]
        best, best_x = np.inf, None
        for vals in itertools.product([0.0, 1.0], repeat=len(I)):
            lb, ub = np.zeros(n), np.ones(n)
            lb[I] = ub[I] = vals
            lp = solve_lp(P, lb, ub)
            if lp["status"] == "optimal" and lp["obj"] < best - 1e-9:
                best, best_x = lp["obj"], lp["x"]
        return dict(status="optimal" if best_x is not None else "infeasible", x=best_x,
                    obj=best if best_x is not None else None)
    return brute_force, mip_solve,


@app.cell(hide_code=True)
def _(mo):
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
def _(branch_and_bound, cutting_plane, make_problem, mip_solve, mo, np, solve_lp):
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
    for _j in range(_k):
        for _i in range(_m):
            _Aeq[_j, _X(_i, _j)] = 1
    _Aub = np.zeros((_m, _n)); _bub = np.zeros(_m)
    for _i in range(_m):
        for _j in range(_k):
            _Aub[_i, _X(_i, _j)] = _q[_j]
        _Aub[_i, _i] = -_Q[_i]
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
def _(mo):
    mo.md(r"""
    ## 6. Validação em instâncias aleatórias

    Gera instâncias aleatórias com restrições de tipo mochila (coeficientes não negativos) e restrições
    de sinal misto, e compara os três algoritmos com a referência: `scipy.optimize.milp` (HiGHS), se
    estiver instalado, senão a enumeração exaustiva. Para o plano de corte puro, quando estagna, só se
    verifica que o limite obtido não ultrapassa o ótimo.
    """)
    return


@app.cell
def _(mo):
    n_ui = mo.ui.slider(4, 14, value=10, label="variáveis n")
    m_ui = mo.ui.slider(1, 8, value=4, label="restrições")
    p_ui = mo.ui.slider(0.0, 1.0, step=0.1, value=0.7, label="fração de inteiras")
    N_ui = mo.ui.slider(5, 100, step=5, value=30, label="instâncias")
    r_ui = mo.ui.slider(0, 10, value=3, label="rondas de cortes na raiz (MIP)")
    seed_ui = mo.ui.number(value=1, label="semente")
    mo.vstack([mo.hstack([n_ui, m_ui, p_ui]), mo.hstack([N_ui, r_ui, seed_ui])])
    return N_ui, m_ui, n_ui, p_ui, r_ui, seed_ui,


@app.cell
def _(N_ui, branch_and_bound, brute_force, cutting_plane, m_ui, make_problem, mip_solve, mo, n_ui, np, p_ui, r_ui, seed_ui):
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
