import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import random
    import z3

    # reutiliza as definições do notebook original (tem de estar na mesma pasta)
    from cap4_1_mc_interpolantes import app as _orig

    _, _d = _orig.run()
    SISTEMAS, INTERPOLANTES = _d["SISTEMAS"], _d["INTERPOLANTES"]
    iguais, unsat = _d["iguais"], _d["unsat"]
    return INTERPOLANTES, SISTEMAS, iguais, mo, random, unsat, z3


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Escolha heurística entre o interpolante forte e o fraco

    **Observação.** No notebook `cap4_1_mc_interpolantes.py` o interpolante e o índice estão acoplados:

    * o **forte** $\exists\,\overline X_{<n}\cdot R_n$ só depende de $n$: é $\mathsf{Post}^n(I)$; a rotina do majorante
      faz uma iteração **para a frente** a partir daí;
    * o **fraco** $\neg\exists\,\overline Y_{<m}\cdot U_m$ só depende de $m$: é $\neg\mathsf{Pre}^m(E)$; com ele a
      rotina do majorante é **degenerada** ($C^*$ não depende de $S$, e o passo (b) repete o teste do passo 4).

    Logo, incrementar $n$ não ajuda o fraco e incrementar $m$ não ajuda o forte. Em sistemas inseguros o número
    de ciclos é sempre o comprimento do contra-exemplo mais curto, seja qual for a escolha; a escolha só
    decide (i) o custo de cada ciclo e (ii) **se** e **quando** se encontra o invariante num sistema seguro.

    **Heurística (portfólio).** Em cada ciclo:

    1. faz-se sempre o teste fraco: custa cerca de 2 chamadas ao solver;
    2. o forte só se tenta se $\hat p_F\cdot \text{poupança} > \hat c_F$, sendo
       $\hat p_F\sim\mathrm{Beta}(a,b)$ (amostragem de Thompson), $\hat c_F$ o custo médio das tentativas anteriores,
       e a poupança o custo esperado de continuar só com o fraco ($\approx 3/\hat p_B$ chamadas);
    3. $\hat p_B$ e a penalização de $\hat p_F$ vêm da **tendência das fronteiras**: o nº de contra-exemplos à
       indução do fraco e o nº de estados novos em cada passo da rotina do forte (contados até $K$ modelos).
       Uma fronteira que não encolhe é sinal de divergência;
    4. incrementa-se $m$, a não ser que se tenha usado o forte e a fronteira para trás não esteja a encolher.
    """)
    return


@app.cell
def _(SISTEMAS, z3):
    INT = z3.IntSort()
    SFOTS = type(SISTEMAS[list(SISTEMAS)[0]]())

    NOVOS = {
        "Ciclo 0..5, E: x = −3 (seguro; a frente converge, trás não)": lambda: SFOTS(
            {"x": INT}, lambda s: s["x"] == 0,
            lambda s, t: t["x"] == z3.If(s["x"] == 5, 0, s["x"] + 1), lambda s: s["x"] == -3),
        "Sobe sempre, E: x = −3 (seguro; trás converge, a frente não)": lambda: SFOTS(
            {"x": INT}, lambda s: s["x"] == 0,
            lambda s, t: t["x"] == z3.If(s["x"] >= 0, s["x"] + 1, s["x"]), lambda s: s["x"] == -3),
    }
    TODOS = {**SISTEMAS, **NOVOS}
    return (TODOS,)


@app.cell
def _(INTERPOLANTES, iguais, random, unsat, z3):
    FORTE, FRACO = INTERPOLANTES["mais forte (∃ de A)"], INTERPOLANTES["mais fraco (¬∃ de B)"]

    def conta(fs, vs, K=6):
        """Nº de modelos distintos (projetados em vs), até K: medida grosseira do tamanho de um conjunto."""
        s = z3.Solver()
        s.set("timeout", 5000)
        s.add(*fs)
        k = 0
        while k < K and s.check() == z3.sat:
            mdl = s.model()
            k += 1
            s.add(z3.Or([v != mdl.eval(v, model_completion=True) for v in vs]))
        return k

    def model_check(sf, politica="heurística", max_iter=16, max_maj=14, K=6, seed=0):
        """politica: 'heurística' | 'forte' | 'fraco'. Devolve (veredicto, ciclos, custo = nº de chamadas ao solver)."""
        rnd = random.Random(seed)
        X = lambda i: sf.clone("X", i)
        Y = lambda j: sf.clone("Y", j)
        custo = 0

        def U(*fs):
            nonlocal custo
            custo += 1
            return unsat(*fs)

        def itp(f, A, B, topo):
            nonlocal custo
            custo += 1
            return sf.para_base(f(A, B), topo)

        def rotina_forte(A, Um, n, m):
            C = itp(FORTE, A, Um, Y(m))
            S, fr = C, []
            for _ in range(max_maj):
                A5 = z3.And(sf.em(S, X(n)), sf.T(X(n), Y(m)))
                if not U(A5, Um):
                    return False, fr
                Cs = itp(FORTE, A5, Um, Y(m))
                if U(Cs, z3.Not(S)):
                    return True, fr
                fr.append(conta([Cs, z3.Not(S)], list(sf.base.values()), K))
                S = z3.simplify(z3.Or(S, Cs))
            return False, fr

        if not U(sf.I(sf.base), sf.E(sf.base)):
            return "unsafe", 0, custo
        n = m = 0
        Rn, Um = sf.I(X(0)), sf.E(Y(0))
        aF, bF, cF, histF, histB = 1.0, 1.0, max_maj / 2, [], []
        for it in range(max_iter):
            A = z3.And(Rn, iguais(X(n), Y(m)))
            if not U(A, Um):
                return "unsafe", it + 1, custo
            usar_forte = politica == "forte"
            if politica != "forte":                       # 1) teste fraco
                Cw = itp(FRACO, A, Um, Y(m))
                cti = [sf.em(Cw, X(n)), sf.T(X(n), X(n + 1)), z3.Not(sf.em(Cw, X(n + 1)))]
                if U(*cti):
                    return "safe", it + 1, custo
                histB.append(conta(cti, list(X(n).values()), K))
            if politica == "heurística":                  # 2) vale a pena tentar o forte?
                pF = rnd.betavariate(aF, bF)
                if len(histF) >= 2 and histF[-1] >= histF[-2] and histF[-1] >= K:
                    pF *= 0.3                             # a fronteira para a frente não encolhe
                pB = 0.5 if len(histB) < 2 or histB[-1] < histB[-2] else 0.15
                poupanca = 3.0 * min(max_iter - it - 1, 1.0 / pB)
                usar_forte = pF * poupanca > cF
            if usar_forte:
                c0 = custo
                ok, fr = rotina_forte(A, Um, n, m)
                if ok:
                    return "safe", it + 1, custo
                histF += fr[-2:]
                aF += 0.5 if len(histF) >= 2 and histF[-1] < histF[-2] else 0.0
                bF += 1.0
                cF = 0.5 * cF + 0.5 * (custo - c0)
            # 3) índice acoplado à direção que está a dar frutos
            if politica == "forte" or (usar_forte and not (len(histB) >= 2 and histB[-1] < histB[-2])):
                Rn = z3.And(Rn, sf.T(X(n), X(n + 1)))
                n += 1
            else:
                Um = z3.And(Um, sf.T(Y(m + 1), Y(m)))
                m += 1
        return "unknown", max_iter, custo

    return (model_check,)


@app.cell
def _(mo):
    correr_ui = mo.ui.run_button(label="Comparar as três políticas")
    correr_ui
    return (correr_ui,)


@app.cell
def _(TODOS, correr_ui, mo, model_check):
    mo.stop(not correr_ui.value, mo.md("_Carregue no botão (demora cerca de um minuto)._"))
    _lin = []
    for _nome, _mk in TODOS.items():
        _cel = []
        for _pol in ["forte", "fraco"]:
            _v, _c, _k = model_check(_mk(), _pol)
            _cel.append(f"{_v}, {_c} ciclos, {_k} chamadas")
        _rs = [model_check(_mk(), "heurística", seed=_s) for _s in range(5)]
        _cel.append(f"{'/'.join(sorted({r[0] for r in _rs}))}, {sum(r[1] for r in _rs) / 5:.1f} ciclos, "
                    f"{sum(r[2] for r in _rs) / 5:.1f} chamadas")
        _lin.append(f"| {_nome} | " + " | ".join(_cel) + " |")
    mo.md("| SFOTS | só forte (n) | só fraco (m) | heurística (média de 5 sementes) |\n|---|---|---|---|\n"
          + "\n".join(_lin))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Resultados e comentários

    Custo = nº de chamadas ao solver (SAT e cálculo de interpolantes); "ciclos" inclui o ciclo final em que
    $Q_{n,m}$ é `sat` (por isso os inseguros têm mais 1 ciclo do que o registo de `cap4_1_mc_interpolantes.py`).
    Valores obtidos com z3 5.5.0, marimo 0.26.1 e os limites do notebook original (16 iterações, 14 no majorante).

    | SFOTS | só forte | só fraco | heurística |
    |---|---|---|---|
    | Relógio (inseguro) | 14 ciclos, 275 chamadas | 14 ciclos, 41 chamadas | 14 ciclos, 75 chamadas |
    | Saltos +3/−2 (inseguro) | 5 ciclos, 32 chamadas | 5 ciclos, 14 chamadas | 5 ciclos, 22 chamadas |
    | Contador par | sem conclusão, 705 chamadas | sem conclusão, 49 chamadas | sem conclusão, 92 chamadas |
    | Ciclo 0..5 | **safe**, 1 ciclo, 21 chamadas | sem conclusão | **safe**, 2,2 ciclos, 27 chamadas |
    | Sobe sempre | sem conclusão | **safe**, 1 ciclo, 4 chamadas | **safe**, 1 ciclo, 4 chamadas |
    | os 5 restantes | ciclos iguais | ciclos iguais, custo mínimo | igual ao fraco |

    **Porque é que o fraco parece "não-pior".** Nos exemplos do notebook original o número de ciclos do ciclo
    principal é igual para os três interpolantes; muda apenas o trabalho da rotina do majorante. Nos inseguros o
    número de ciclos é sempre o comprimento do contra-exemplo mais curto. Nos seguros, ou $\neg E$ já é invariante
    (o fraco resolve no 1.º ciclo, quase sem custo) ou nenhum dos dois converge. Os dois sistemas novos mostram
    que nenhuma das escolhas fixas domina a outra.

    **A heurística** é a única política que resolve todos os sistemas que têm solução. O preço é um custo
    30–90 % acima do fraco nos casos em que este basta, porque continua a explorar o forte de vez em quando.
    Com 10 sistemas, os parâmetros ($K$, as probabilidades $0{,}5/0{,}15$ e o fator $0{,}3$) estão ajustados a olho
    e os números não são conclusivos.

    **Trabalho futuro.**

    * Avaliar a heurística num conjunto maior de sistemas seguros gerados ao acaso, sobretudo com uma direção
      convergente e a outra não.
    * Uma rotina do majorante **dual** para o fraco: a mesma rotina aplicada ao sistema invertido
      ($I$ e $E$ trocados, $B\equiv T^{-1}$ no lugar de $T$). Como "$C$ é invariante de $T$ sse $\neg C$ é invariante
      de $B$", o fraco passaria a acumular $S$ tal como o forte, e a escolha seria entre duas pesquisas com igual
      poder.
    """)
    return


if __name__ == "__main__":
    app.run()
