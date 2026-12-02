import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import random as rn
    import time
    import z3

    return mo, rn, time, z3


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Capítulo 3 (1ª parte) — o problema do centróide

    Este notebook acompanha a secção *"Um exemplo: problema do centro"*.

    O *data set* é formado por $m$ palavras de bits de tamanho $n$,
    $W \equiv \{w_j \in \{0,1\}^n\}_{j=1\cdots m}$.

    * **distância de Hamming**: $d(x,y) \equiv |\{\,i \mid x_i \neq y_i\,\}|$
    * **peso de Hamming**: $|x| \equiv d(x,0^n)$
    * **excentricidade** de $x$ em relação a $W$: $\mathbf{ex}(x,W) \equiv \max\{\,d(x,y) \mid y \in W\,\}$

    **Problema do centróide.** Determinar $x\in\{0,1\}^n$ que minimiza $\mathbf{ex}(x,W)$:

    $$\hat W \equiv \min\{\,\mathbf{ex}(x,W) \mid x\in\{0,1\}^n\,\}$$

    O máximo é codificado por uma variável $e$ e por uma restrição $d(x,w_j) \le e$ para cada $w_j\in W$.
    Minimiza-se $e$ por **pseudo-otimização**: percorrem-se os valores $t = 1,2,\dots$ e
    o primeiro $t$ para o qual $e = t$ é satisfazível é o ótimo.

    São apresentadas três versões:

    1. Z3 com `IntVector` (como no texto);
    2. Z3 com o objeto `Optimize` (otimização exata, para comparação);
    3. PySMT com `BitVec`, para poder comparar *solvers* (Z3, MathSAT, … conforme o que estiver instalado).
    """)
    return


@app.cell
def _(mo):
    n_ui = mo.ui.slider(8, 32, value=16, label="n (bits)", show_value=True)
    m_ui = mo.ui.slider(4, 128, value=32, label="m (amostras)", show_value=True)
    seed_ui = mo.ui.number(value=2026, label="semente")
    mo.hstack([n_ui, m_ui, seed_ui])
    return m_ui, n_ui, seed_ui


@app.cell
def _(m_ui, mo, n_ui, rn, seed_ui):
    n = n_ui.value
    m = m_ui.value
    rn.seed(seed_ui.value)

    def expl():
        return rn.choices([0, 1], k=n)

    W = [expl() for _ in range(m)]
    mo.md("**Data set** (primeiras 8 amostras)\n\n```\n"
          + "\n".join("".join(map(str, w)) for w in W[:8]) + "\n```")
    return W, m, n


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. Z3 com vetores de inteiros

    Cada componente de $x$ é um `Int` restrito a $\{0,1\}$. A distância de Hamming entre $x$ e $w$
    é a soma das paridades $(x_i + w_i) \bmod 2$.
    """)
    return


@app.cell
def _(W, m, n, time, z3):
    def hamm(x, y):
        return z3.Sum([(x[i] + y[i]) % 2 for i in range(n)])

    def centroide_int():
        x = z3.IntVector('x', n)
        e = z3.Int('e')
        s = z3.Solver()
        for i in range(n):
            s.add(x[i] >= 0, x[i] <= 1)
        for j in range(m):
            s.add(hamm(x, W[j]) <= e)
        # pseudo-otimização
        registo = []
        for t in range(0, n + 1):
            s.push()
            s.add(e == t)
            r = s.check()
            registo.append((t, str(r)))
            if r == z3.sat:
                mod = s.model()
                sol = [mod.eval(x[i]).as_long() for i in range(n)]
                s.pop()
                return t, sol, registo
            s.pop()
        return None, None, registo

    _t0 = time.perf_counter()
    e_int, x_int, reg_int = centroide_int()
    t_int = time.perf_counter() - _t0
    return e_int, hamm, reg_int, t_int, x_int


@app.cell
def _(e_int, mo, reg_int, t_int, x_int):
    mo.md(
        "| t | resultado |\n|---|---|\n"
        + "\n".join(f"| {t} | `{r}` |" for t, r in reg_int)
        + f"\n\n**Excentricidade mínima:** {e_int}  \n"
        + f"**Centróide:** `{''.join(map(str, x_int))}`  \n"
        + f"Tempo: {t_int:.3f} s"
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. Z3 com `Optimize`

    O mesmo modelo, mas deixando o Z3 minimizar $e$ diretamente.
    """)
    return


@app.cell
def _(W, hamm, m, mo, n, time, z3):
    def centroide_opt():
        x = z3.IntVector('x', n)
        e = z3.Int('e')
        o = z3.Optimize()
        for i in range(n):
            o.add(x[i] >= 0, x[i] <= 1)
        for j in range(m):
            o.add(hamm(x, W[j]) <= e)
        o.minimize(e)
        o.check()
        mod = o.model()
        return mod.eval(e).as_long(), [mod.eval(x[i]).as_long() for i in range(n)]

    _t0 = time.perf_counter()
    e_opt, x_opt = centroide_opt()
    _dt = time.perf_counter() - _t0
    mo.md(f"**Excentricidade mínima (Optimize):** {e_opt} — centróide `{''.join(map(str, x_opt))}` — {_dt:.3f} s")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. PySMT com `BitVec`

    Agora $x$, $e$ e cada $w_j$ são `BitVec` de $n$ bits. A distância de Hamming é o peso de
    Hamming do `xor`, e o peso calcula-se extraindo cada bit e estendendo-o para $n$ bits
    (ver a explicação no StackOverflow citada no texto).

    > **Nota.** No PySMT o operador `==` entre fórmulas é a igualdade *sintática* do Python;
    > para impor $e = t$ usa-se `Equals(e, BV(t, n))`. As comparações em `BitVec` são feitas com
    > `BVULE` (comparação sem sinal).

    O *solver* MathSAT (`msat`) só aparece na lista se estiver instalado
    (`pysmt-install --msat`).
    """)
    return


@app.cell
def _():
    from pysmt.shortcuts import (And, BV, BVAdd, BVExtract, BVULE, BVXor, BVZExt,
                                 Equals, Solver, Symbol, get_env)
    import pysmt.typing as types
    from pysmt.logics import QF_UFLRA, QF_UFIDL, QF_LRA, QF_IDL, QF_LIA, LIA

    solvers_disponiveis = sorted(get_env().factory.all_solvers().keys())
    return (
        And,
        BV,
        BVAdd,
        BVExtract,
        BVULE,
        BVXor,
        BVZExt,
        Equals,
        Solver,
        Symbol,
        solvers_disponiveis,
        types,
    )


@app.cell
def _(mo, solvers_disponiveis):
    solver_ui = mo.ui.dropdown(
        options=solvers_disponiveis,
        value="msat" if "msat" in solvers_disponiveis else solvers_disponiveis[0],
        label="solver PySMT")
    solver_ui
    return (solver_ui,)


@app.cell
def _():

    # Escolha de "solver"
    # Add a solver to the environment
    #name = "mathsat"
    #path = ["/usr/local/bin/mathsat"]
    #logics = [LIA]
    #env = get_env()
    #env.factory.add_generic_solver(name, path, logics)
    return


@app.cell
def _(
    And,
    BV,
    BVAdd,
    BVExtract,
    BVULE,
    BVXor,
    BVZExt,
    Equals,
    Solver,
    Symbol,
    W,
    n,
    solver_ui,
    time,
    types,
):
    def bv_de_lista(w):
        return BV(int("".join(map(str, reversed(w))), 2), n)   # bit i = w[i]

    def bv_sel(z, i):                     # i-ésimo bit de z, estendido para n bits
        return BVZExt(BVExtract(z, start=i, end=i), n - 1)

    def bv_hamm(z, y=None):               # distância / peso de Hamming
        if y is not None:
            return bv_hamm(BVXor(z, y))
        return BVAdd(*[bv_sel(z, i) for i in range(n)])

    def centroide_bv(name):
        Wbv = [bv_de_lista(w) for w in W]
        x = Symbol('x', types.BVType(n))
        e = Symbol('e', types.BVType(n))
        problem = And([BVULE(bv_hamm(w, x), e) for w in Wbv])
        with Solver(name=name) as solver:
            solver.add_assertion(problem)
            for t in range(0, n + 1):
                solver.push()
                solver.add_assertion(Equals(e, BV(t, n)))
                if solver.solve():
                    v = solver.get_value(x).bv_unsigned_value()
                    return t, [(v >> i) & 1 for i in range(n)]
                solver.pop()
        return None, None

    _t0 = time.perf_counter()
    e_bv, x_bv = centroide_bv(solver_ui.value)
    t_bv = time.perf_counter() - _t0
    return e_bv, t_bv, x_bv


@app.cell
def _(W, e_bv, e_int, mo, n, solver_ui, t_bv, t_int, x_bv):
    def ex(x):
        return max(sum(a != b for a, b in zip(x, w)) for w in W)

    mo.md(f"""
    **PySMT / `{solver_ui.value}`:** excentricidade {e_bv}, centróide `{''.join(map(str, x_bv))}` — {t_bv:.3f} s

    | versão | excentricidade | tempo (s) |
    |---|---|---|
    | Z3 `IntVector` | {e_int} | {t_int:.3f} |
    | PySMT `BitVec` ({solver_ui.value}) | {e_bv} | {t_bv:.3f} |

    Verificação direta em Python: $\\mathbf{{ex}}(x,W)$ = {ex(x_bv)} (o centróide não é necessariamente único;
    {n} bits).
    """)
    return


if __name__ == "__main__":
    app.run()
