import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import time
    from fractions import Fraction
    import matplotlib.pyplot as plt
    from z3 import (
        And, Const, EnumSort, Int, Or, Q, Real, Solver, is_true, sat, unsat,
    )

    return (
        And,
        Const,
        EnumSort,
        Fraction,
        Int,
        Or,
        Q,
        Real,
        Solver,
        is_true,
        mo,
        plt,
        sat,
        time,
        unsat,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Capítulo 5 — Trajetórias de Zenão: a *bouncing ball*

    Uma bola elástica, de massa $m$, move-se sob a gravidade $g$ sem atrito. As grandezas contínuas
    são o tempo $t$, a posição (altura) $x$ e o momento $p$.

    * **Modo `B`** (*bouncing*): $m\dot x = p$ e $\dot p = -mg$, com $x\ge 0$.
    * **Modo `F`** (*floor*): impacto no solo ($x=0$). O momento inverte o sentido e perde grandeza:
      $p' = -a\,p$ com $0\le a<1$. A posição e o tempo não mudam.
    * **Estado inicial:** a bola está no solo ($x=0$) com momento $p_0>0$.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.mermaid("""
    stateDiagram-v2
        direction LR
        [*] --> INIT
        INIT --> B : init
        B --> F : impacto [x = 0 ∧ p < 0]
        F --> B : ressalto  p' = −a·p
        INIT : INIT  x=0, p=p₀, t=0
        B : B  m·ẋ = p, ṗ = −m·g, x ≥ 0
        F : F
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. A sequência de impactos

    Sejam $t_n$ os instantes de impacto ($t_0=0$), $p_n$ o momento logo a seguir a $t_n$ e $x_n$ a altura máxima
    seguinte. Integrando as equações do movimento:

    $$p_n = a^n p_0,\qquad t_{n+1}-t_n = \frac{2p_n}{mg},\qquad x_n = \frac g8\,(t_{n+1}-t_n)^2$$

    e portanto

    $$\lim_{n\to\infty} t_n = \frac{2p_0}{mg}\sum_{n\ge0}a^n = \frac{2p_0}{mg\,(1-a)} < \infty .$$

    Uma infinidade de transições num intervalo de tempo finito: o paradoxo de Zenão.
    """)
    return


@app.cell
def _(mo):
    sa = mo.ui.slider(0.1, 0.9, value=0.5, step=0.05, label="coeficiente a", show_value=True)
    sp0 = mo.ui.slider(1, 20, value=10, step=1, label="momento inicial p₀", show_value=True)
    mo.hstack([sa, sp0])
    return sa, sp0


@app.cell
def _(Fraction, sa, sp0):
    M, G = Fraction(1), Fraction(10)
    A = Fraction(str(sa.value))
    P0 = Fraction(sp0.value)
    T_INF = 2 * P0 / (M * G) / (1 - A)

    def impactos(n):
        """Lista (n, t_n, p_n, x_n) para os n primeiros ressaltos."""
        res, t = [], Fraction(0)
        for k in range(n):
            p = A**k * P0
            d = 2 * p / (M * G)
            res.append((k, t, p, G / 8 * d * d))
            t += d
        return res

    return A, G, M, P0, T_INF, impactos


@app.cell
def _(G, M, T_INF, impactos, mo, plt):
    _imp = impactos(40)
    _fig, (_ax1, _ax2) = plt.subplots(1, 2, figsize=(11, 3.5))
    for _k, _t0, _p, _ in _imp:
        _d = float(2 * _p / (M * G))
        _ts = [float(_t0) + _d * i / 40 for i in range(41)]
        _ax1.plot(_ts, [float(_p / M) * (s - float(_t0)) - float(G) / 2 * (s - float(_t0)) ** 2 for s in _ts],
                  color="tab:blue", lw=1.2)
    _ax1.axvline(float(T_INF), ls="--", color="tab:red", label=f"lim tₙ = {float(T_INF):.3g}")
    _ax1.set_xlabel("t")
    _ax1.set_ylabel("x")
    _ax1.legend()
    _ax1.set_title("Altura da bola")
    _ax2.semilogy([k for k, *_ in _imp], [float(T_INF - t) for _, t, _, _ in _imp], "o-", ms=3)
    _ax2.set_xlabel("n")
    _ax2.set_ylabel("lim tₙ − tₙ")
    _ax2.set_title("Distância ao limite (escala log)")
    _fig.tight_layout()
    mo.vstack([
        _fig,
        mo.md("| n | tₙ | pₙ | xₙ |\n|---|---|---|---|\n" + "\n".join(
            f"| {k} | {float(t):.5f} | {float(p):.5f} | {float(x):.5f} |" for k, t, p, x in _imp[:8])),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. Descrição FOTS

    Estado $(\mathit{modo}, t, x, p, n)$, onde $n$ (inteiro) conta os ressaltos — só serve para formular
    as perguntas. A equação do movimento em `B` tem solução fechada, $p' = p - mg\,d$ e
    $m x' = m x + p\,d - \tfrac12 mg\,d^2$ com $d=t'-t$; como a parábola é côncava, basta impor $x\ge0$ e $x'\ge0$
    nas extremidades. A discretização é **exata** mas **não linear** (termos $p\,d$ e $d^2$); o Z3 resolve-a
    com o procedimento `nlsat` para aritmética real não linear.

    Três variantes do *jump* `F → B`:

    * **original:** $p'=-a\,p$ (e $t'=t$);
    * **momento mínimo $\rho$:** $p'=-a\,p\ \land\ p'\ge\rho$ — atrito estático: abaixo de $\rho$ a bola fica bloqueada em `F`;
    * **latência $\lambda$:** $p'=-a\,p\ \land\ t'=t+\lambda$ — cada ressalto demora $\lambda>0$.
    """)
    return


@app.cell
def _(A, And, Const, EnumSort, G, Int, M, Or, P0, Q, Real):
    ModoB, (INIT, B, F) = EnumSort("ModoB", ["INIT", "B", "F"])

    def q(f):
        return Q(f.numerator, f.denominator)

    def estado(k):
        return {"m": Const(f"m_{k}", ModoB), "t": Real(f"t_{k}"), "x": Real(f"x_{k}"),
                "p": Real(f"p_{k}"), "n": Int(f"n_{k}")}

    def init(X):
        return And(X["m"] == INIT, X["t"] == 0, X["x"] == 0, X["p"] == q(P0), X["n"] == 0)

    def transicoes(X, Y, variante="original", rho=None, lam=None):
        mm, gg, aa = q(M), q(G), q(A)
        d = Y["t"] - X["t"]
        igual = lambda *vs: And([Y[v] == X[v] for v in vs])
        ressalto = [X["m"] == F, Y["m"] == B, Y["p"] == -aa * X["p"], Y["x"] == X["x"], Y["n"] == X["n"] + 1]
        if variante == "rho":
            ressalto.append(Y["p"] >= rho)
        ressalto.append(Y["t"] == X["t"] + lam if variante == "lambda" else Y["t"] == X["t"])
        return {
            "init": And(X["m"] == INIT, Y["m"] == B, igual("t", "x", "p", "n")),
            "timed B": And(X["m"] == B, Y["m"] == B, d > 0,
                           Y["p"] == X["p"] - mm * gg * d,
                           mm * Y["x"] == mm * X["x"] + X["p"] * d - mm * gg * d * d / 2,
                           X["x"] >= 0, Y["x"] >= 0, Y["n"] == X["n"]),
            "impacto": And(X["m"] == B, Y["m"] == F, X["x"] == 0, X["p"] < 0, igual("t", "x", "p", "n")),
            "ressalto": And(ressalto),
        }

    def trans(X, Y, **kw):
        return Or(list(transicoes(X, Y, **kw).values()))

    return B, F, INIT, estado, init, trans, transicoes


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. Zenão com o Z3

    Pergunta: existe um traço com $N$ ressaltos que termina **antes** de $\lim t_n$?
    Um ressalto completo usa três transições (voo, impacto, ressalto), por isso usa-se $k = 3N+1$ passos.

    $$\mathbf{init}(\mathsf X_0)\land\bigwedge_{j<k}\mathbf{trans}(\mathsf X_j,\mathsf X_{j+1})
    \land (n_k = N)\land (t_k < \textstyle\lim t_n)$$

    No modelo original a resposta é `sat` para todo o $N$: há traços com um número arbitrário de transições
    num tempo limitado. Com $\rho$ ou $\lambda$ a resposta passa a ser `unsat` a partir de certo $N$.

    Com exatamente $3N+1$ passos e $N$ ressaltos, a sequência de modos fica determinada
    (`INIT`, `B`, e depois $N$ vezes `B`, `F`, `B`). Acrescentar essas igualdades não muda a resposta
    mas ajuda muito o `nlsat`.
    """)
    return


@app.cell
def _(mo):
    sN = mo.ui.slider(1, 12, value=6, label="N (ressaltos)", show_value=True)
    srho = mo.ui.slider(0.05, 5, value=0.5, step=0.05, label="ρ", show_value=True)
    slam = mo.ui.slider(0.05, 1, value=0.2, step=0.05, label="λ", show_value=True)
    mo.hstack([sN, srho, slam])
    return sN, slam, srho


@app.cell
def _(B, F, INIT, Q, Solver, T_INF, estado, init, is_true, sat, time, trans, transicoes):
    def zeno(N, variante="original", rho=None, lam=None):
        k = 3 * N + 1
        kw = {"variante": variante, "rho": rho, "lam": lam}
        S = [estado(j) for j in range(k + 1)]
        s = Solver()
        s.add(init(S[0]), *[trans(S[j], S[j + 1], **kw) for j in range(k)])
        s.add(S[k]["n"] == N, S[k]["t"] < Q(T_INF.numerator, T_INF.denominator))
        # sequência de modos forçada por k = 3N+1: INIT, B, (B, F, B)^N
        padrao = [INIT] + [B, B, F] * N + [B]
        s.add([X["m"] == md for X, md in zip(S, padrao)])
        t0 = time.time()
        r = s.check()
        dt = time.time() - t0
        traco = None
        if r == sat:
            m = s.model()
            traco = []
            for j, X in enumerate(S):
                usada = "" if j == 0 else next(
                    nm for nm, f in transicoes(S[j - 1], X, **kw).items() if is_true(m.eval(f, model_completion=True)))
                val = lambda v: m.eval(X[v], model_completion=True)
                traco.append((j, usada, str(val("m")), *(float(val(v).as_fraction()) for v in ("t", "x", "p")),
                              val("n").as_long()))
        return r, dt, traco

    return (zeno,)


@app.cell
def _(Fraction, T_INF, mo, sN, slam, srho, zeno):
    _N = sN.value
    _rho = Fraction(str(srho.value))
    _lam = Fraction(str(slam.value))
    _res = {
        "original": zeno(_N),
        f"ρ = {srho.value}": zeno(_N, "rho", rho=_rho),
        f"λ = {slam.value}": zeno(_N, "lambda", lam=_lam),
    }
    _tab = "| variante | resultado | tempo (s) | $t_k$ |\n|---|---|---|---|\n" + "\n".join(
        f"| {nm} | `{r}` | {dt:.2f} | {tr[-1][3]:.5f} |" if tr else f"| {nm} | `{r}` | {dt:.2f} | — |"
        for nm, (r, dt, tr) in _res.items())
    _tr = _res["original"][2]
    _det = ""
    if _tr:
        _det = "\n\n**Traço do modelo original** (cada voo dura $2p/mg$):\n\n| j | transição | modo | t | x | p | n |\n|---|---|---|---|---|---|---|\n" + "\n".join(
            f"| {j} | {u} | {m} | {t:.5f} | {x:.4g} | {p:.5g} | {n} |" for j, u, m, t, x, p, n in _tr)
    mo.md(f"$N = {_N}$, $k = {3 * _N + 1}$, $\\lim t_n = {float(T_INF):.5f}$\n\n" + _tab + _det)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. Quantos ressaltos são possíveis?

    * Com **$\rho$**: o ressalto $n$ só ocorre se $a^n p_0\ge\rho$, isto é, há no máximo
      $\lfloor \log(\rho/p_0)/\log a\rfloor$ ressaltos — o número de transições é finito.
    * Com **$\lambda$**: $t_N \ge N\lambda$, por isso só há $N$ ressaltos antes de $\lim t_n$ se
      $N\lambda$ ficar abaixo desse limite — um número infinito de transições exige tempo infinito.

    A tabela compara, para cada variante, o maior $N$ com resposta `sat` (procurado pelo Z3) com o valor teórico.
    """)
    return


@app.cell
def _(A, Fraction, G, M, P0, T_INF, mo, sat, slam, srho, zeno):
    import math as _math

    def max_N(variante, **kw):
        ultimo = 0
        for N in range(1, 13):
            r, _, _ = zeno(N, variante, **kw)
            if r != sat:
                return ultimo
            ultimo = N
        return f"≥ {ultimo} (limite da pesquisa)"

    _rho = Fraction(str(srho.value))
    _lam = Fraction(str(slam.value))
    # teórico com rho: ressaltos n = 1..N com a^n p0 >= rho
    _teo_rho = max(0, _math.floor(_math.log(float(_rho / P0)) / _math.log(float(A)))) if _rho <= P0 else 0

    # teórico com lambda: t_N = sum_{i<N} (2 p_i / mg) + N*lambda < lim t_n
    def _teo_lam():
        N, t = 0, Fraction(0)
        while True:
            t2 = t + 2 * A**N * P0 / (M * G) + _lam
            if t2 >= T_INF:
                return N
            N, t = N + 1, t2

    mo.md(
        "| variante | maior N com `sat` | teórico |\n|---|---|---|\n"
        f"| ρ = {srho.value} | {max_N('rho', rho=_rho)} | {_teo_rho} |\n"
        f"| λ = {slam.value} | {max_N('lambda', lam=_lam)} | {_teo_lam()} |"
    )
    return


if __name__ == "__main__":
    app.run()
