import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import math
    import matplotlib.pyplot as plt
    from z3 import (
        And, Const, EnumSort, Not, Optimize, Or, Real, Solver, Xor, is_true,
        sat, unsat,
    )

    return (
        And,
        Const,
        EnumSort,
        Not,
        Optimize,
        Or,
        Real,
        Solver,
        Xor,
        is_true,
        math,
        mo,
        plt,
        sat,
        unsat,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Capítulo 5 — Composição de autómatos híbridos: *Termostato* ⊗ *Contador*

    Um sistema híbrido $\mathcal H\equiv\mathcal A_0\otimes\mathcal A_1$ é formado por dois autómatos que
    partilham o conjunto de eventos $E$. Tudo o resto (modos, variáveis, relógios) é local.
    O estado do FOTS de $\mathcal H$ é o par $(\mathsf X_0,\mathsf X_1)$ e as transições são **sincronismos**:

    * duas transições só sincronizam se tiverem a **mesma duração**: $\mathsf{eqd}\equiv(\tau_0=\tau_1)$,
      ou, numericamente, $-\varepsilon\le\tau_0-\tau_1\le\varepsilon$;
    * duas transições discretas só sincronizam se tiverem o **mesmo evento**.

    $$
    \begin{array}{l}
    \mathsf{untimed}\equiv\bigvee_{e\in E}\mathsf{untimed}_{0,e}\land\mathsf{untimed}_{1,e}\\
    \mathsf{timed}\equiv\bigvee_{m\in Q_0}\bigvee_{n\in Q_1}\mathsf{timed}_{0,m}\land\mathsf{timed}_{1,n}\\
    \mathsf{mixed}\equiv\bigvee_{e,n}\mathsf{untimed}_{0,e}\land\mathsf{timed}_{1,n}\ \lor\ \bigvee_{e,m}\mathsf{timed}_{0,m}\land\mathsf{untimed}_{1,e}\\[4pt]
    \mathbf{trans}\equiv\mathsf{eqd}\land(\mathsf{untimed}\lor\mathsf{timed}\lor\mathsf{mixed})
    \end{array}
    $$

    Este notebook implementa esta construção de forma **genérica** (para quaisquer dois autómatos dados
    pelas suas transições específicas) e aplica-a ao termostato e ao contador.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. Os dois autómatos

    Cada autómato é um objeto com: `estado(k)`, `init(X)`, `untimed(X, Y)` (dicionário evento → fórmula),
    `timed(X, Y)` (dicionário modo → fórmula) e o nome da sua variável de tempo.

    A **duração** das transições é um parâmetro, para se poderem comparar as hipóteses do capítulo:

    * `"livre"` — *untimed* com $t'-t\ge 0$ e *timed* com $t'-t>0$ (sem hipóteses);
    * `"zero"` — *untimed* com $t'=t$ e *timed* com $t'>t$ (a simplificação mais extrema);
    * `"latencia"` — *untimed* com $\lambda\le t'-t<\varepsilon$ e *timed* com $t'-t>2\varepsilon$.

    No termostato há ainda a opção `bilateral`, que usa a discretização de dois lados
    (válida porque $18\le x\le 22$ em todos os estados acessíveis):
    `OFF`: $-22(t'-t)\le 5(x'-x)\le-18(t'-t)$; `ON`: $3(t'-t)\le 5(x'-x)\le 7(t'-t)$.
    """)
    return


@app.cell
def _(And, Const, EnumSort, Real):
    class AH:
        """Autómato híbrido descrito pelas suas transições específicas."""

        def __init__(self, nome, sort, modos, variaveis, tempo, init, untimed, timed):
            self.nome, self.sort, self.modos = nome, sort, modos
            self.variaveis, self.tempo = variaveis, tempo
            self._init, self._untimed, self._timed = init, untimed, timed

        def estado(self, k):
            X = {"modo": Const(f"{self.nome}_modo_{k}", self.sort)}
            X.update({v: Real(f"{self.nome}_{v}_{k}") for v in self.variaveis})
            return X

        def init(self, X):
            return self._init(self, X)

        def dur(self, X, Y):
            return Y[self.tempo] - X[self.tempo]

        def untimed(self, X, Y):
            return self._untimed(self, X, Y)

        def timed(self, X, Y):
            return self._timed(self, X, Y)

    def duracoes(modo, lam=0.0, eps=0.1):
        """Devolve (restrição para untimed, restrição para timed) sobre a duração d."""
        if modo == "livre":
            return (lambda d: d >= 0), (lambda d: d > 0)
        if modo == "zero":
            return (lambda d: d == 0), (lambda d: d > 0)
        return (lambda d: And(d >= lam, d < eps)), (lambda d: d > 2 * eps)

    ModoT, (T_INIT, T_OFF, T_ON) = EnumSort("ModoT", ["INIT", "OFF", "ON"])
    ModoC, (C_INIT, C_OFF, C_ON) = EnumSort("ModoC", ["INIT", "OFF", "ON"])

    def termostato(duracao="zero", bilateral=False, lam=0.0, eps=0.1):
        du, dt = duracoes(duracao, lam, eps)

        def init(A, X):
            return And(X["modo"] == T_INIT, X["t"] == 0, X["x"] == 20)

        def untimed(A, X, Y):
            base = lambda m0, m1, *g: And(X["modo"] == m0, Y["modo"] == m1, *g,
                                          Y["x"] == X["x"], du(A.dur(X, Y)))
            return {"init": base(T_INIT, T_OFF),
                    "on": base(T_OFF, T_ON, X["x"] < 19),
                    "off": base(T_ON, T_OFF, X["x"] >= 21)}

        def timed(A, X, Y):
            d, dx = A.dur(X, Y), Y["x"] - X["x"]
            off = [5 * dx <= -18 * d, X["x"] >= 18, Y["x"] >= 18]
            on = [5 * dx >= 3 * d, X["x"] <= 22, Y["x"] <= 22]
            if bilateral:
                off += [5 * dx >= -22 * d, X["x"] <= 22, Y["x"] <= 22]
                on += [5 * dx <= 7 * d, X["x"] >= 18, Y["x"] >= 18]
            return {"OFF": And(X["modo"] == T_OFF, Y["modo"] == T_OFF, dt(d), *off),
                    "ON": And(X["modo"] == T_ON, Y["modo"] == T_ON, dt(d), *on)}

        return AH("T", ModoT, ["INIT", "OFF", "ON"], ["t", "x"], "t", init, untimed, timed)

    def contador(duracao="zero", lam=0.0, eps=0.1):
        du, dt = duracoes(duracao, lam, eps)

        def init(A, X):
            return And(X["modo"] == C_INIT, X["tau"] == 0, X["c"] == 0)

        def untimed(A, X, Y):
            base = lambda m0, m1: And(X["modo"] == m0, Y["modo"] == m1, Y["c"] == X["c"], du(A.dur(X, Y)))
            return {"init": base(C_INIT, C_OFF), "on": base(C_OFF, C_ON), "off": base(C_ON, C_OFF)}

        def timed(A, X, Y):
            d, dc = A.dur(X, Y), Y["c"] - X["c"]
            return {"OFF": And(X["modo"] == C_OFF, Y["modo"] == C_OFF, dt(d), dc == 0),
                    "ON": And(X["modo"] == C_ON, Y["modo"] == C_ON, dt(d), dc == d)}

        return AH("C", ModoC, ["INIT", "OFF", "ON"], ["tau", "c"], "tau", init, untimed, timed)

    return (
        C_INIT,
        C_OFF,
        C_ON,
        T_INIT,
        T_OFF,
        T_ON,
        contador,
        termostato,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. A composição genérica

    `compoe(A0, A1, eps)` devolve as famílias de sincronismos `untimed`, `timed` e `mixed`
    (cada uma um dicionário nome → fórmula) e a relação $\mathbf{trans}$.
    Com `eps = 0` usa-se $\mathsf{eqd}\equiv(\tau_0=\tau_1)$; com `eps > 0` usa-se a versão com tolerância.
    """)
    return


@app.cell
def _(And, Or):
    class Composicao:
        def __init__(self, A0, A1, eps=0, com_mixed=True):
            self.A0, self.A1, self.eps, self.com_mixed = A0, A1, eps, com_mixed
            self.eventos = sorted(set(A0.untimed(*[A0.estado("_")] * 2)) & set(A1.untimed(*[A1.estado("_")] * 2)))

        def estado(self, k):
            return (self.A0.estado(k), self.A1.estado(k))

        def init(self, Y):
            return And(self.A0.init(Y[0]), self.A1.init(Y[1]))

        def eqd(self, Y, Z):
            d = self.A0.dur(Y[0], Z[0]) - self.A1.dur(Y[1], Z[1])
            return d == 0 if self.eps == 0 else And(-self.eps <= d, d <= self.eps)

        def sincronismos(self, Y, Z):
            u0, u1 = self.A0.untimed(Y[0], Z[0]), self.A1.untimed(Y[1], Z[1])
            t0, t1 = self.A0.timed(Y[0], Z[0]), self.A1.timed(Y[1], Z[1])
            fam = {
                "untimed": {f"untimed {e}": And(u0[e], u1[e]) for e in self.eventos},
                "timed": {f"timed {m},{n}": And(t0[m], t1[n]) for m in t0 for n in t1},
                "mixed": {},
            }
            if self.com_mixed:
                fam["mixed"].update({f"mixed {e}|{n}": And(u0[e], t1[n]) for e in u0 for n in t1})
                fam["mixed"].update({f"mixed {m}|{e}": And(t0[m], u1[e]) for m in t0 for e in u1})
            return fam

        def todas(self, Y, Z):
            return {k: v for fam in self.sincronismos(Y, Z).values() for k, v in fam.items()}

        def trans(self, Y, Z):
            return And(self.eqd(Y, Z), Or(list(self.todas(Y, Z).values())))

    def compoe(A0, A1, eps=0, com_mixed=True):
        return Composicao(A0, A1, eps, com_mixed)

    return (compoe,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. Quando é que os sincronismos `mixed` podem ocorrer?

    Para cada hipótese sobre as durações pergunta-se ao Z3 se **algum** sincronismo `mixed`
    (uma transição discreta de um autómato com uma contínua do outro) é satisfazível juntamente com $\mathsf{eqd}$.
    """)
    return


@app.cell
def _(Or, Solver, compoe, contador, mo, termostato):
    def mixed_possivel(duracao, eps_eqd, lam=0.0, eps=0.1):
        H = compoe(termostato(duracao, lam=lam, eps=eps), contador(duracao, lam=lam, eps=eps), eps_eqd)
        Y, Z = H.estado(0), H.estado(1)
        s = Solver()
        s.add(H.eqd(Y, Z), Or(list(H.sincronismos(Y, Z)["mixed"].values())))
        return s.check()

    mo.md(
        "| durações | eqd | mixed satisfazível? |\n|---|---|---|\n"
        f"| livre (untimed ≥ 0, timed > 0) | τ₀ = τ₁ | `{mixed_possivel('livre', 0)}` |\n"
        f"| zero (untimed = 0, timed > 0) | τ₀ = τ₁ | `{mixed_possivel('zero', 0)}` |\n"
        f"| latência (λ ≤ untimed < ε, timed > 2ε), ε = 0,1, λ = 0,01 | \\|τ₀ − τ₁\\| ≤ ε | "
        f"`{mixed_possivel('latencia', 0.1, lam=0.01, eps=0.1)}` |\n\n"
        "Nas duas últimas hipóteses nenhum `untimed` sincroniza com um `timed`, e "
        "$\\mathbf{trans}\\equiv\\mathsf{untimed}\\lor\\mathsf{timed}$."
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. O FOTS do exemplo, escrito à mão, coincide com o gerado

    O capítulo escreve explicitamente os sete sincronismos com a hipótese `"zero"`
    ($\mathsf{untimed}_{init}$, $\mathsf{untimed}_{on}$, $\mathsf{untimed}_{off}$ e os quatro $\mathsf{timed}_{m,n}$),
    com $\mathsf Y\equiv\langle m,t,x,n,\tau,c\rangle$. Verifica-se com o Z3 que essa fórmula é equivalente à
    $\mathbf{trans}$ produzida por `compoe` (a disjunção exclusiva das duas é `unsat`).
    """)
    return


@app.cell
def _(And, C_INIT, C_OFF, C_ON, Or, T_INIT, T_OFF, T_ON):
    def trans_manual(Y, Z):
        (T, C), (T_, C_) = Y, Z
        m, t, x = T["modo"], T["t"], T["x"]
        n, tau, c = C["modo"], C["tau"], C["c"]
        m_, t_, x_ = T_["modo"], T_["t"], T_["x"]
        n_, tau_, c_ = C_["modo"], C_["tau"], C_["c"]
        fixo = And(x_ == x, c_ == c, t_ == t, tau_ == tau)
        off = And(5 * (x_ - x) <= -18 * (t_ - t), x >= 18, x_ >= 18)
        on = And(5 * (x_ - x) >= 3 * (t_ - t), x <= 22, x_ <= 22)
        return Or(
            And(m == T_INIT, n == C_INIT, m_ == T_OFF, n_ == C_OFF, fixo),
            And(m == T_OFF, n == C_OFF, m_ == T_ON, n_ == C_ON, x < 19, fixo),
            And(m == T_ON, n == C_ON, m_ == T_OFF, n_ == C_OFF, x >= 21, fixo),
            And(m == T_OFF, n == C_OFF, m_ == T_OFF, n_ == C_OFF, off,
                t_ > t, c_ == c, tau_ - tau == t_ - t),
            And(m == T_OFF, n == C_ON, m_ == T_OFF, n_ == C_ON, off,
                t_ > t, c_ - c == tau_ - tau, tau_ - tau == t_ - t),
            And(m == T_ON, n == C_OFF, m_ == T_ON, n_ == C_OFF, on,
                t_ > t, c_ == c, tau_ - tau == t_ - t),
            And(m == T_ON, n == C_ON, m_ == T_ON, n_ == C_ON, on,
                t_ > t, c_ - c == tau_ - tau, tau_ - tau == t_ - t),
        )

    return (trans_manual,)


@app.cell
def _(Solver, Xor, compoe, contador, mo, termostato, trans_manual):
    H = compoe(termostato("zero"), contador("zero"))
    _Y, _Z = H.estado(0), H.estado(1)
    _s = Solver()
    _s.add(Xor(H.trans(_Y, _Z), trans_manual(_Y, _Z)))
    mo.md(f"`Xor(trans_gerado, trans_manual)` → **`{_s.check()}`**  (`unsat` = equivalentes)")
    return (H,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5. *Bounded model checking* do sistema composto

    Procura-se o menor traço até o termostato desligar pela segunda vez (o contador acompanha).
    """)
    return


@app.cell
def _(Solver, is_true, sat):
    def valor(m, v):
        r = m.eval(v, model_completion=True)
        try:
            return f"{float(r.as_fraction()):.4g}"
        except Exception:
            return str(r)

    def bmc(H, alvo, K=15):
        S = [H.estado(0)]
        s = Solver()
        s.add(H.init(S[0]))
        for k in range(K + 1):
            s.push()
            s.add(alvo(S))
            if s.check() == sat:
                m = s.model()
                linhas = []
                for j, (T, C) in enumerate(S):
                    usada = "" if j == 0 else next(
                        nm for nm, f in H.todas(S[j - 1], S[j]).items() if is_true(m.eval(f, model_completion=True)))
                    linhas.append(f"| {j} | {usada} | {valor(m, T['modo'])} | {valor(m, T['t'])} | {valor(m, T['x'])} "
                                  f"| {valor(m, C['modo'])} | {valor(m, C['tau'])} | {valor(m, C['c'])} |")
                return k, ("| j | sincronismo | m | t | x | n | τ | c |\n|---|---|---|---|---|---|---|---|\n"
                           + "\n".join(linhas))
            s.pop()
            S.append(H.estado(k + 1))
            s.add(H.trans(S[k], S[k + 1]))
        return None, "sem traço"

    return (bmc,)


@app.cell
def _(And, H, Or, T_OFF, T_ON, bmc, mo):
    def _desligou_duas_vezes(S):
        trocas = [And(S[j][0]["modo"] == T_ON, S[j + 1][0]["modo"] == T_OFF) for j in range(len(S) - 1)]
        if len(trocas) < 2:
            return False
        return Or([And(trocas[i], trocas[j]) for i in range(len(trocas)) for j in range(i + 1, len(trocas))])

    _k, _tab = bmc(H, _desligou_duas_vezes)
    mo.md(f"Menor $k$ = **{_k}**\n\n{_tab}")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. Invariantes

    Como os eventos são partilhados, os dois autómatos mudam sempre de modo ao mesmo tempo, e os relógios
    avançam juntos. Prova-se por 1-indução que

    $$I \equiv (m \simeq n)\land(\tau=t)\land(0\le c\le t)\land(18\le x\le 22)$$

    é um invariante indutivo, onde $m\simeq n$ significa "mesmo nome de modo". Daí resulta que os
    sincronismos $\mathsf{timed}_{\mathtt{OFF},\mathtt{ON}}$ e $\mathsf{timed}_{\mathtt{ON},\mathtt{OFF}}$ nunca são usados
    (verifica-se também com o Z3).
    """)
    return


@app.cell
def _(And, C_INIT, C_OFF, C_ON, H, Not, Or, Solver, T_INIT, T_OFF, T_ON, mo):
    def I(Y):
        T, C = Y
        mesmo = Or(And(T["modo"] == T_INIT, C["modo"] == C_INIT),
                   And(T["modo"] == T_OFF, C["modo"] == C_OFF),
                   And(T["modo"] == T_ON, C["modo"] == C_ON))
        return And(mesmo, C["tau"] == T["t"], 0 <= C["c"], C["c"] <= T["t"], 18 <= T["x"], T["x"] <= 22)

    _Y, _Z = H.estado("a"), H.estado("b")
    _s0, _s1 = Solver(), Solver()
    _s0.add(H.init(_Y), Not(I(_Y)))
    _s1.add(I(_Y), H.trans(_Y, _Z), Not(I(_Z)))
    _linhas = [f"| $\\mathbf{{init}}\\land\\neg I$ | `{_s0.check()}` |",
               f"| $I\\land\\mathbf{{trans}}\\land\\neg I'$ | `{_s1.check()}` |"]
    for _nome, _f in H.sincronismos(_Y, _Z)["timed"].items():
        _s = Solver()
        _s.add(I(_Y), _f)
        _linhas.append(f"| $I\\ \\land$ `{_nome}` | `{_s.check()}` |")
    mo.md("| verificação | resultado |\n|---|---|\n" + "\n".join(_linhas))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 7. Quanta energia pode ser consumida?

    Na trajetória exata (ligar a 19, desligar a 21) a fonte de calor está ligada cerca de 80 % do tempo.
    Mesmo aproveitando a liberdade das guardas (ligar logo abaixo de 19, desligar só em 22) não se passa
    muito além disso.

    No modelo discretizado pergunta-se ao Z3 (com `Optimize`) qual o maior valor de $c$ que se pode
    atingir em $t = 10$ com $K$ transições. A resposta mede a perda de precisão da discretização:
    com a discretização de um só lado o aquecimento pode ser arbitrariamente lento e $c$ aproxima-se
    de $t$; com a discretização bilateral o majorante fica muito mais próximo do valor real — mas continua
    acima dele, como deve acontecer numa sobre-aproximação.
    """)
    return


@app.cell
def _(math, plt):
    def simula_composto(T_fim=10.0, liga=19.0, desliga=21.0, passo=0.001):
        ts, xs, cs = [0.0], [20.0], [0.0]
        modo, t, x, c = "OFF", 0.0, 20.0, 0.0
        while t < T_fim - 1e-12:
            d = min(passo, T_fim - t)
            if modo == "OFF":
                x = x * math.exp(-d / 5)
            else:
                x = 25 - (25 - x) * math.exp(-d / 5)
                c += d
            t += d
            if modo == "OFF" and x <= liga:
                modo = "ON"
            elif modo == "ON" and x >= desliga:
                modo = "OFF"
            ts.append(t)
            xs.append(x)
            cs.append(c)
        return ts, xs, cs

    ts_sim, xs_sim, cs_sim = simula_composto()
    c_max_real = simula_composto(desliga=22.0)[2][-1]
    _fig, _ax = plt.subplots(figsize=(9, 3.2))
    _ax.plot(ts_sim, xs_sim, label="x (termostato)")
    _ax2 = _ax.twinx()
    _ax2.plot(ts_sim, cs_sim, color="tab:green", label="c (contador)")
    _ax2.plot(ts_sim, ts_sim, color="gray", ls=":", lw=1, label="c = t")
    _ax.set_xlabel("t = τ")
    _ax.set_ylabel("x")
    _ax2.set_ylabel("c")
    _fig.legend(loc="upper left", bbox_to_anchor=(0.08, 0.95))
    _fig.tight_layout()
    _fig
    return c_max_real, cs_sim


@app.cell
def _(mo):
    sK = mo.ui.slider(4, 16, value=10, label="K (máx. transições)", show_value=True)
    sK
    return (sK,)


@app.cell
def _(Optimize, c_max_real, compoe, contador, cs_sim, mo, sK, sat, termostato):
    def max_c(bilateral, K, T_fim=10):
        H_ = compoe(termostato("zero", bilateral=bilateral), contador("zero"))
        S = [H_.estado(j) for j in range(K + 1)]
        o = Optimize()
        o.add(H_.init(S[0]), *[H_.trans(S[j], S[j + 1]) for j in range(K)])
        # um passo timed pode sempre ser partido em dois, por isso basta exigir t = T_fim no último passo
        o.add(S[K][0]["t"] == T_fim)
        h = o.maximize(S[K][1]["c"])
        if o.check() != sat:
            return "sem traço"
        v = h.value()
        try:
            return f"{float(v.as_fraction()):.3f}"
        except AttributeError:
            return f"`{v}` (supremo, não atingido)"

    mo.md(
        f"| modelo | maior $c$ em $t=10$ |\n|---|---|\n"
        f"| trajetória exata, política 19/21 | {cs_sim[-1]:.3f} |\n"
        f"| trajetória exata, política 19/22 (liga logo que pode, desliga só em 22) | {c_max_real:.3f} |\n"
        f"| discretização de um só lado (capítulo) | {max_c(False, sK.value)} |\n"
        f"| discretização bilateral | {max_c(True, sK.value)} |"
    )
    return


if __name__ == "__main__":
    app.run()
