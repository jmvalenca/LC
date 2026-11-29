import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import math
    from fractions import Fraction
    import matplotlib.pyplot as plt
    from z3 import (
        And, Goal, Optimize, Probe, Real, RealVal, Solver, is_true, sat,
        simplify, substitute,
    )

    return (
        And,
        Fraction,
        Goal,
        Optimize,
        Probe,
        Real,
        RealVal,
        Solver,
        is_true,
        math,
        mo,
        plt,
        sat,
        simplify,
        substitute,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Capítulo 5 — Discretização das transições contínuas

    Num modo $m$, a transição $\mathsf{timed}_m\big((m,x,t),(m,x',t')\big)$ ocorre sse existe uma função
    diferenciável $y$ em $[t,t']$ com $y(t)=x$, $y(t')=x'$ e $\mathsf{flow}_m(y(s),\dot y(s))$ para todo o $s$.

    **Discretizar** o fluxo $f(x,\dot x)$ é encontrar uma relação $\hat f(x,t,x',t')$ — de preferência em
    aritmética linear (LRA), para ser decidível e eficiente — que valha sempre que essa função $y$ exista.
    Em todas as formas impõe-se ainda uma duração mínima $t'-t\ge\lambda$, com $\lambda>0$ constante.

    | | fluxo $f(x,\dot x)$ | discretização $\hat f(x,t,x',t')$ |
    |---|---|---|
    | 1 | $\dot x = c$ | $(x'-x)=c\,(t'-t)$ |
    | 2 | $(\dot x = c)\land(x\le b)$ | $(x'-x)=c\,(t'-t)\land x\le b\land x'\le b$ |
    | 3 | $(\dot x = c)\land(a\le x\le b)$ | $(x'-x)=c\,(t'-t)\land a\le x\le b\land a\le x'\le b$ |
    | 4 | $(\dot x + x = c)\land(a\le x\le b)$ | $(c-b)(t'-t)\le x'-x\le(c-a)(t'-t)\land a\le x\le b\land a\le x'\le b$ |

    Nas formas 1–3 a discretização é **exata** (a solução é linear). Na forma 4 a solução
    $y(s)=c+(x-c)e^{-(s-t)}$ não é linear e a discretização é uma **sobre-aproximação**: como
    $a\le y\le b$, a derivada $\dot y=c-y$ fica entre $c-b$ e $c-a$, e pelo teorema do valor médio
    $x'-x$ fica entre $(c-b)(t'-t)$ e $(c-a)(t'-t)$.
    """)
    return


@app.cell
def _(And, Real):
    x, t, x_, t_ = Real("x"), Real("t"), Real("x'"), Real("t'")

    def _dur(lam):
        return t_ - t >= lam if lam > 0 else t_ > t

    def forma1(c, lam=0):
        return And(x_ - x == c * (t_ - t), _dur(lam))

    def forma2(c, b, lam=0):
        return And(forma1(c, lam), x <= b, x_ <= b)

    def forma3(c, a, b, lam=0):
        return And(forma1(c, lam), a <= x, x <= b, a <= x_, x_ <= b)

    def forma4(c, a, b, lam=0):
        return And((c - b) * (t_ - t) <= x_ - x, x_ - x <= (c - a) * (t_ - t),
                   a <= x, x <= b, a <= x_, x_ <= b, _dur(lam))

    def euler(c, lam=0):
        """Pseudo-solução: derivada aproximada por (x'-x)/(t'-t). Não é linear."""
        return And((x_ - x) + x * (t_ - t) == c * (t_ - t), _dur(lam))

    return euler, forma1, forma2, forma3, forma4, t, t_, x, x_


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. Que lógica? (sondas do Z3)

    A sonda `arith-max-deg` do Z3 dá o grau máximo dos polinómios de uma fórmula: grau 1 é aritmética linear.
    A aproximação de Euler $(x'-x)+x\,(t'-t)=c\,(t'-t)$ tem o produto não escalar $x\,(t'-t)$
    e cai em aritmética **não linear** (NRA): ainda é decidível nos reais, mas muito mais cara.
    """)
    return


@app.cell
def _(Goal, Probe, euler, forma1, forma2, forma3, forma4, mo):
    def logica(f):
        g = Goal()
        g.add(f)
        grau = int(Probe("arith-max-deg")(g))
        return f"{'LRA' if grau <= 1 else 'NRA'} (grau {grau})"

    _casos = {
        "1: ẋ = 3": forma1(3, 0.1),
        "2: ẋ = 3, x ≤ 22": forma2(3, 22, 0.1),
        "3: ẋ = 3, 18 ≤ x ≤ 22": forma3(3, 18, 22, 0.1),
        "4: ẋ + x = 25, 18 ≤ x ≤ 22": forma4(25, 18, 22, 0.1),
        "Euler: ẋ + x = 25": euler(25, 0.1),
    }
    mo.md("| fluxo | lógica |\n|---|---|\n" + "\n".join(f"| {k} | {logica(f)} |" for k, f in _casos.items()))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. A forma 4 em detalhe

    Fixado o estado inicial $(x,t)=(x_0,0)$, a região de pares $(t',x')$ admitidos por $\hat g$ é um
    "leque" entre as retas de declive $c-b$ e $c-a$, cortado pela faixa $a\le x'\le b$ e por $t'\ge\lambda$.
    A curva exata está sempre dentro da região.
    """)
    return


@app.cell
def _(mo):
    pa = mo.ui.number(value=18, step=0.5, label="a")
    pb = mo.ui.number(value=22, step=0.5, label="b")
    pc = mo.ui.number(value=25, step=0.5, label="c")
    px0 = mo.ui.slider(18, 22, value=19, step=0.25, label="x₀", show_value=True)
    plam = mo.ui.slider(0, 0.5, value=0.05, step=0.01, label="λ", show_value=True)
    mo.hstack([pa, pb, pc, px0, plam])
    return pa, pb, pc, plam, px0


@app.cell
def _(math):
    def exata(c, x0, s):
        return c + (x0 - c) * math.exp(-s)

    def saida(a, b, c, x0, smax=10.0):
        """Primeiro instante em que a solução exata sai de [a,b] (ou smax)."""
        if x0 == c:
            return smax
        alvo = b if c > x0 else a
        if (c > x0 and c <= b) or (c < x0 and c >= a):
            return smax
        return min(smax, -math.log((alvo - c) / (x0 - c)))

    return exata, saida


@app.cell
def _(exata, mo, pa, pb, pc, plam, plt, px0, saida):
    mo.stop(not (pa.value < pb.value and pa.value <= px0.value <= pb.value),
            mo.md("⚠️ É preciso $a < b$ e $a \\le x_0 \\le b$."))
    _a, _b, _c, _x0, _lam = pa.value, pb.value, pc.value, px0.value, plam.value
    _T = max(0.6, 1.3 * min(saida(_a, _b, _c, _x0), 3.0))
    _n = 200
    _ss = [_T * i / _n for i in range(_n + 1)]
    _fig, _ax = plt.subplots(figsize=(8, 4))
    _lo = [max(_a, _x0 + (_c - _b) * s) for s in _ss]
    _hi = [min(_b, _x0 + (_c - _a) * s) for s in _ss]
    _ax.fill_between(_ss, _lo, _hi, where=[s >= _lam and lo <= hi for s, lo, hi in zip(_ss, _lo, _hi)],
                     color="tab:orange", alpha=0.3, label="região admitida por ĝ")
    _sx = saida(_a, _b, _c, _x0, _T)
    _se = [s for s in _ss if s <= _sx]
    _ax.plot(_se, [exata(_c, _x0, s) for s in _se], color="tab:blue", lw=2, label="solução exata")
    _ax.axhline(_a, ls=":", color="gray")
    _ax.axhline(_b, ls=":", color="gray")
    _ax.axvline(_lam, ls="--", color="gray", lw=1)
    _ax.set_xlabel("t' − t")
    _ax.set_ylabel("x'")
    _ax.set_ylim(_a - 0.5, _b + 0.5)
    _ax.legend(loc="best")
    _ax.set_title(f"ẋ + x = {_c:g},  {_a:g} ≤ x ≤ {_b:g},  x₀ = {_x0:g}")
    _fig.tight_layout()
    _fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. Correção e perda de precisão (verificadas com o Z3)

    * **Correção:** amostram-se pontos $(t',x')$ da curva exata (com $t'\ge\lambda$ e enquanto $a\le y\le b$)
      e substituem-se em $\hat g$; todos devem dar `True`.
    * **Precisão:** com o `Optimize` do Z3 calcula-se, para uma duração fixa $d$, o menor e o maior $x'$
      admitidos por $\hat g$, e compara-se com o valor exato.
    """)
    return


@app.cell
def _(
    Fraction,
    Optimize,
    RealVal,
    exata,
    forma4,
    is_true,
    mo,
    pa,
    pb,
    pc,
    plam,
    px0,
    saida,
    sat,
    simplify,
    substitute,
    t,
    t_,
    x,
    x_,
):
    mo.stop(not (pa.value < pb.value and pa.value <= px0.value <= pb.value),
            mo.md("⚠️ É preciso $a < b$ e $a \\le x_0 \\le b$."))
    _a, _b, _c, _x0, _lam = pa.value, pb.value, pc.value, px0.value, plam.value
    _g = forma4(_c, _a, _b, _lam)

    def _q(v):
        return RealVal(str(Fraction(v).limit_denominator(10**12)))

    _fim = saida(_a, _b, _c, _x0, 3.0)
    _amostras = [_lam + (_fim - _lam) * i / 20 for i in range(21)] if _fim > _lam else []
    _ok = all(is_true(simplify(substitute(_g, (x, _q(_x0)), (t, _q(0)), (x_, _q(exata(_c, _x0, s))), (t_, _q(s)))))
              for s in _amostras if s > 0)

    _d = max(_lam, min(_fim, 0.5)) if _fim > 0 else _lam
    _lim = []
    for _dir in ("min", "max"):
        _o = Optimize()
        _o.add(_g, x == _q(_x0), t == 0, t_ == _q(_d))
        _h = _o.minimize(x_) if _dir == "min" else _o.maximize(x_)
        _lim.append(float(_o.model().eval(x_).as_fraction()) if _o.check() == sat else None)

    _fmt = lambda v: "—" if v is None else f"{v:.4f}"
    mo.md(
        f"* {len(_amostras)} pontos da curva exata em $[\\lambda, {_fim:.3f}]$: "
        f"**{'todos satisfazem ĝ ✅' if _ok else 'há pontos que falham ❌'}**\n"
        f"* para $d = t'-t = {_d:.3f}$: exato $x' = {exata(_c, _x0, _d):.4f}$; "
        f"$\\hat g$ admite $x'\\in[{_fmt(_lim[0])},\\ {_fmt(_lim[1])}]$"
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. Porque não basta $\dot x\ge c-b$ (forma de um só lado)

    No termostato usou-se apenas a restrição $x\le b$ (modo `ON`), o que dá a relação de um só lado
    $(x'-x)\ge(c-b)(t'-t)$. Comparam-se as duas versões, para o modo `ON` do termostato com tempo
    reescalado ($\dot x + x = 25$, $18 \le x\le 22$): o Z3 calcula o menor tempo para aquecer de 19 a 21.
    O valor exato é $\ln(6/4)\approx 0{,}405$.
    """)
    return


@app.cell
def _(And, Optimize, forma4, math, mo, sat, t, t_, x, x_):
    def tempo_min(f):
        o = Optimize()
        o.add(f, x == 19, x_ == 21, t == 0)
        h = o.minimize(t_)
        if o.check() != sat:
            return "—"
        v = h.value()
        try:
            return f"{float(v.as_fraction()):.4f}"
        except Exception:
            return f"`{v}` (ínfimo 0, não atingido)"

    _um_lado = And((25 - 22) * (t_ - t) <= x_ - x, x <= 22, x_ <= 22, t_ > t)
    _dois_lados = forma4(25, 18, 22)
    mo.md(
        "| discretização | menor $t'-t$ (ínfimo) |\n|---|---|\n"
        f"| só $x\\le 22$ | {tempo_min(_um_lado)} |\n"
        f"| $18\\le x\\le 22$ (forma 4) | {tempo_min(_dois_lados)} |\n"
        f"| exato | {math.log(6 / 4):.4f} |\n\n"
        "Com um só lado, o aquecimento pode ser arbitrariamente rápido: não há mínimo e o Z3 devolve o "
        "infinitesimal `epsilon`. Com os dois lados obtém-se o limite inferior $2/(25-18)\\approx 0{,}286$."
    )
    return


if __name__ == "__main__":
    app.run()
