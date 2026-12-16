import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import marimo as mo
    from pdr_lia_backend import PDR, e_modelo, spacer
    from cap4_1_mc_heuristica_backend import com_contagem, model_check, para_cfa, todos_os_sistemas


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Escolha heurística entre o interpolante forte e o fraco

    **Observação.** No notebook `cap4_1_mc_interpolantes_frontend.py` o interpolante e o índice estão acoplados:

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
def _():
    TODOS = todos_os_sistemas()
    return (TODOS,)


@app.cell
def _():
    correr_ui = mo.ui.run_button(label="Comparar as três políticas")
    correr_ui
    return (correr_ui,)


@app.cell
def _(TODOS, correr_ui):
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
def _():
    mo.md(r"""
    ## Resultados e comentários

    Custo = nº de chamadas ao solver (SAT e cálculo de interpolantes); "ciclos" inclui o ciclo final em que
    $Q_{n,m}$ é `sat` (por isso os inseguros têm mais 1 ciclo do que o registo de `cap4_1_mc_interpolantes_frontend.py`).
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


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Comparação com o PDR

    Os mesmos sistemas são agora entregues ao PDR didático de `pdr_lia_frontend.py` e ao Spacer do Z3. Cada SFOTS
    $\langle X,I,T,E\rangle$ passa a um CFA com os ramos `system → do` ($I(X')$), `do → do` ($T(X,X')$) e
    `do → error` ($E(X)$, com $X'=X$). As variáveis booleanas são codificadas como inteiros em $\{0,1\}$,
    porque o PDR do repositório só trata inteiros. Mede-se o nº de chamadas a `Solver.check`: o Spacer conta
    como uma só chamada, e na heurística não se conta a eliminação de quantificadores dos interpolantes.
    """)
    return


@app.cell
def _():
    pdr_ui = mo.ui.run_button(label="Comparar com o PDR e o Spacer")
    pdr_ui
    return (pdr_ui,)


@app.cell
def _(TODOS, pdr_ui):
    mo.stop(not pdr_ui.value, mo.md("_Carregue no botão (demora cerca de 20 segundos)._"))
    _ver = {"sat": "safe", "unsat": "unsafe"}
    _lin, _invs = [], []
    for _nome, _mk in TODOS.items():
        _S = para_cfa(_mk())
        _p = PDR(_S, max_N=16, max_passos=300)
        (_r, _w), _c1, _t1 = com_contagem(_p.resolve)
        (_rs, _is), _c2, _t2 = com_contagem(lambda: spacer(_S, 20_000))
        _h, _c3, _t3 = com_contagem(lambda: model_check(_mk(), "heurística"))
        _ok = " ✅" if _rs == "sat" and e_modelo(_S, _is) else ""
        _lin.append(f"| {_nome} | {_ver.get(_r, _r)}, N = {_p.N}, {_p.passos} obrigações, {_c1} chamadas, "
                    f"{_t1:.1f} s | {_ver.get(_rs, _rs)}{_ok}, {_t2:.1f} s | {_h[0]}, {_h[1]} ciclos, "
                    f"{_c3} chamadas, {_t3:.1f} s |")
        if _r == "sat":
            _invs.append(f"| {_nome} | `{' '.join(str(_w['do']).split())}` | "
                         f"`{' '.join(str(_is['do']).split()) if _rs == 'sat' else ''}` |")
    mo.md("| SFOTS | PDR do repositório | Spacer | heurística |\n|---|---|---|---|\n" + "\n".join(_lin)
          + "\n\n**Invariantes no local `do`** (✅ = o modelo do Spacer passa a verificação independente)\n\n"
          + "| SFOTS | PDR | Spacer |\n|---|---|---|\n" + "\n".join(_invs))
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### O que o PDR faz de diferente

    Resultados obtidos (z3 5.5.0): o PDR resolve tudo o que o algoritmo com interpolantes resolve e ainda o
    **contador par**; mas no **relógio inseguro** precisa de $N=15$ frames, 152 obrigações, cerca de 1870 chamadas e
    15 s, contra 0,6 s da heurística. O Spacer resolve todos os sistemas instantaneamente.

    1. **Generaliza.** Os interpolantes forte e fraco são os dois extremos: o conjunto exato $\mathsf{Post}^n(I)$ e o
       complemento exato de $\mathsf{Pre}^m(E)$. O PDR, ao bloquear um cubo, retira-lhe literais enquanto o cubo
       continuar sem predecessores no frame anterior. No *ciclo 0..5* encontra $x>-3$ em $N=2$: não é o conjunto
       acessível $\{0,\dots,5\}$ nem $\neg\mathsf{Pre}^m(E)$, mas a generalização de $x=-3$ para $x\le-3$. No
       *contador par* encontra $x\ge0\land x\notin\{1,3,5,7\}$, que usa o facto de o contador nunca descer. O que
       conta não é escolher entre forte e fraco, mas ter **interpolantes intermédios**.
    2. **Junta as duas direções.** As obrigações de prova partem de $E$ e recuam (como o fraco); os frames $F_i$ são
       majorantes dos estados acessíveis em $\le i$ passos (como a acumulação $S$ do forte). A escolha que a
       heurística tenta adivinhar em cada ciclo é feita pelo PDR em cada obrigação.
    3. **Não desenrola $T$.** Cada pergunta ao solver usa um só passo de $T$ entre dois frames, enquanto
       $Q_{n,m}$ cresce com $n+m$.
    4. **É fraco a encontrar contra-exemplos.** No relógio o contra-exemplo tem 13 transições, e o PDR precisa de
       15 frames (mais as arestas de entrada e de saída do CFA), construindo e bloqueando obrigações pelo caminho.
       O algoritmo com interpolantes é, no fundo, BMC e encontra-o diretamente.

    O Spacer junta o melhor dos dois mundos: é um PDR que generaliza os lemas com interpolação e usa MBP para os
    predecessores (ver a 3.ª parte do capítulo).
    """)
    return


if __name__ == "__main__":
    app.run()
