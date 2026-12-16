"""Backend de `cap1a_mip`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap1a_mip_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import pytest
    import heapq
    import itertools
    import numpy as np


@app.function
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


@app.function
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


@app.function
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


@app.function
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


@app.function
def add_cuts(P, cuts):
    """Devolve uma cópia de P com os cortes (g, h): g.x <= h acrescentados a A_ub."""
    if not cuts:
        return P
    Q = dict(P)
    Q["A_ub"] = np.vstack([P["A_ub"]] + [g[None, :] for g, _ in cuts])
    Q["b_ub"] = np.concatenate([P["b_ub"], [h for _, h in cuts]])
    Q["cut_rows"] = np.concatenate([P["cut_rows"], np.ones(len(cuts), bool)])
    return Q


@app.function
def frac(a):
    return a - np.floor(a)


@app.function
def is_integral(x, integer, tol=1e-6):
    return bool(np.all(np.abs(x[integer] - np.round(x[integer])) <= tol))


@app.function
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


@app.function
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


@app.function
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


@app.function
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


@app.function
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


@app.function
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


@app.function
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


@app.function
def mip_solve(P, root_rounds=5, cuts_per_round=10):
    """MIP: rondas de cortes de Gomory na raiz, depois branch-and-bound."""
    cp = cutting_plane(P, root_rounds, cuts_per_round)
    if cp["status"] in ("optimal", "infeasible"):
        return dict(status=cp["status"], x=cp.get("x"), obj=cp.get("obj"),
                    cuts=len(cp["cuts"]), nodes=0, root=cp["history"])
    bb = branch_and_bound(cp["P"], P0=P)
    return dict(status=bb["status"], x=bb.get("x"), obj=bb.get("obj"),
                cuts=len(cp["cuts"]), nodes=bb["nodes"], root=cp["history"])


@app.function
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


@app.class_definition
class TestMIP:
    """Testes pytest do solver MIP: `pytest cap1a_mip_backend.py`."""

    @staticmethod
    def mochila():
        # max 10x0 + 13x1 + 7x2 + 8x3  s.a.  3x0 + 4x1 + 2x2 + 3x3 <= 7,  x binário (ótimo: 23)
        return make_problem([-10, -13, -7, -8], [[3, 4, 2, 3]], [7], integer=np.ones(4, bool))

    def test_frac_e_is_integral(self):
        assert frac(2.25) == pytest.approx(0.25)
        assert frac(-0.25) == pytest.approx(0.75)
        inteiras = np.array([True, False])
        assert is_integral(np.array([1.0, 0.5]), inteiras)
        assert not is_integral(np.array([0.5, 1.0]), inteiras)

    def test_add_cuts(self):
        P = self.mochila()
        assert add_cuts(P, []) is P
        Q = add_cuts(P, [(np.array([1.0, 1.0, 0.0, 0.0]), 1.0)])
        assert Q["A_ub"].shape == (2, 4) and len(Q["b_ub"]) == 2
        assert Q["cut_rows"].tolist() == [False, True]
        assert P["A_ub"].shape == (1, 4)          # P não é alterado

    def test_relaxacao_linear_e_limite_inferior(self):
        lp = solve_lp(self.mochila())
        assert lp["status"] == "optimal"
        assert lp["obj"] <= -23 + 1e-6
        assert np.all(lp["x"] >= -1e-6) and np.all(lp["x"] <= 1 + 1e-6)

    def test_mip_coincide_com_forca_bruta(self):
        P = self.mochila()
        ref = brute_force(P)
        assert ref["status"] == "optimal" and ref["obj"] == pytest.approx(-23, abs=1e-5)
        sol = mip_solve(P)
        assert sol["status"].startswith("optimal")
        assert sol["obj"] == pytest.approx(ref["obj"], abs=1e-5)
        assert is_integral(sol["x"], P["integer"])

    def test_branch_and_bound(self):
        P = self.mochila()
        bb = branch_and_bound(P)
        assert bb["status"].startswith("optimal")
        assert bb["obj"] == pytest.approx(-23, abs=1e-5)
        assert P["A_ub"] @ np.round(bb["x"]) <= P["b_ub"] + 1e-6

    def test_problema_inviavel(self):
        # x0 + x1 >= 3 não tem solução em [0, 1]^2
        P = make_problem([1, 1], [[-1, -1]], [-3], integer=np.ones(2, bool))
        assert solve_lp(P)["status"] == "infeasible"
        assert mip_solve(P)["status"] == "infeasible"
        assert brute_force(P)["status"] == "infeasible"

    def test_variaveis_mistas(self):
        # só x0 é inteira: min -x0 - x1  s.a.  2x0 + x1 <= 2.5
        P = make_problem([-1, -1], [[2, 1]], [2.5], integer=[True, False])
        sol, ref = mip_solve(P), brute_force(P)
        assert sol["obj"] == pytest.approx(ref["obj"], abs=1e-5)
        assert sol["obj"] == pytest.approx(-1.5, abs=1e-5)


if __name__ == "__main__":
    app.run()
