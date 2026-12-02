import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import networkx as nx
    import matplotlib.pyplot as plt

    return mo, nx, plt


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Capítulo 3 (1ª parte) — FSM, LFSM, ETS e *Bounded Temporal Logic*

    Este notebook implementa, de forma explícita (enumerando estados), os conceitos das secções
    *"Máquinas de Estados Finitas"*, *"Labelled Finite State Machines (LFSM)"*, *"Error Transition Systems"* e
    *"Bounded Temporal Logic"*, e os **Exemplos (A)** e **(B)**.

    * Uma FSM é $\Sigma\equiv\langle Q, I, \delta\rangle$ com $Q$ finito, $I\subseteq Q$, $\delta\subseteq Q\times Q$.
    * Uma LFSM acrescenta *labels* $L$ e uma relação de *labelling* $\ell\subseteq Q\times L$.
    * Um ETS acrescenta um conjunto de estados de erro $E\subseteq Q$.

    **Traços limitados.** Numa FSM todos os traços são limitados: cada traço é determinado por um
    prefixo $\langle s_0,\dots,s_{n-1}\rangle$ e por uma transição $s_{n-1}\to s_k$ que fecha o *loop*
    (classe $(n,k)$). Um traço **finito** é o caso $k=n-1$: o último estado repete-se para sempre.
    Neste notebook um traço só é finito quando o último estado não tem sucessores
    (o estado "para").
    """)
    return


@app.cell
def _():
    class FSM:
        """FSM / LFSM / ETS explícita: Q, I, delta (conjunto de pares), labels e erros opcionais."""

        def __init__(self, Q, I, delta, label=None, E=None):
            self.Q = list(Q)
            self.I = set(I)
            self.delta = set(delta)
            self.label = label or {}          # estado -> conjunto de labels
            self.E = set(E or [])

        def succ(self, s):
            return [t for (a, t) in self.delta if a == s]

        def pred(self, s):
            return [a for (a, t) in self.delta if t == s]

        def fecho(self):
            """delta* : menor relação com (x,x) e (x,z)∈δ ∧ (z,y)∈δ* ⇒ (x,y)∈δ*  (ponto fixo)."""
            D = {(x, x) for x in self.Q}
            while True:
                novo = D | {(x, y) for (x, z) in self.delta for (z2, y) in D if z == z2}
                if novo == D:
                    return D
                D = novo

        def alcancaveis(self):
            """R: menor conjunto com I ⊆ R e  s∈R ∧ (s,r)∈δ ⇒ r∈R."""
            R = set(self.I)
            while True:
                novo = R | {t for (s, t) in self.delta if s in R}
                if novo == R:
                    return R
                R = novo

        def inseguros(self):
            """U: menor conjunto com E ⊆ U e  (e,s)∈δ ∧ s∈U ⇒ e∈U."""
            U = set(self.E)
            while True:
                novo = U | {e for (e, s) in self.delta if s in U}
                if novo == U:
                    return U
                U = novo

        def tracos(self, inicio=None):
            """Enumera todos os traços limitados 'rooted' como pares (prefixo, k).
            O traço é s_0 … s_{n-1} seguido de s_k, s_{k+1}, … (loop para a posição k)."""
            res = []

            def dfs(caminho):
                s = caminho[-1]
                suc = self.succ(s)
                if not suc:                                  # estado terminal: traço finito
                    res.append((tuple(caminho), len(caminho) - 1))
                for t in suc:
                    if t in caminho:                         # fecha um loop
                        res.append((tuple(caminho), caminho.index(t)))
                    else:
                        dfs(caminho + [t])

            for s0 in (inicio if inicio is not None else sorted(self.I, key=str)):
                dfs([s0])
            return res

    return (FSM,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## A lógica BTL

    $$\phi ::= p \mid \psi\to\varphi \mid \neg\psi \mid X\psi \mid \psi\,U\,\varphi$$

    Num traço limitado da classe $(n,k)$ a posição a seguir a $i$ é $i+1$ se $i<n-1$, e $k$ se $i=n-1$.
    A semântica é calculada para **todas** as posições do traço:

    * $\alpha \models p$ sse $(\alpha_0,p)\in\ell$;
    * $\alpha\models X\psi$ sse $\alpha'\models\psi$;
    * $\psi\,U\,\varphi$ é o **menor ponto fixo** de $\;\psi U\varphi \equiv \varphi\lor(\psi\land X(\psi U\varphi))$;
    * $F\varphi \equiv \mathtt{True}\,U\,\varphi$ e $G\varphi\equiv\neg F\neg\varphi$ (maior ponto fixo de $G\varphi\equiv\varphi\land XG\varphi$).

    As fórmulas são representadas por tuplos: `("p","stop")`, `("not",f)`, `("imp",f,g)`,
    `("and",f,g)`, `("or",f,g)`, `("X",f)`, `("U",f,g)`, `("F",f)`, `("G",f)`, `("true",)`.
    """)
    return


@app.cell
def _():
    def btl(fsm, traco, phi):
        """Devolve a lista de valores lógicos de phi em cada posição i do traço (prefixo, k)."""
        pref, k = traco
        n = len(pref)
        nxt = [i + 1 if i < n - 1 else k for i in range(n)]
        op = phi[0]
        if op == "true":
            return [True] * n
        if op == "p":
            return [phi[1] in fsm.label.get(s, set()) for s in pref]
        if op == "not":
            return [not v for v in btl(fsm, traco, phi[1])]
        if op in ("imp", "and", "or"):
            a, b = btl(fsm, traco, phi[1]), btl(fsm, traco, phi[2])
            f = {"imp": lambda x, y: (not x) or y,
                 "and": lambda x, y: x and y,
                 "or": lambda x, y: x or y}[op]
            return [f(x, y) for x, y in zip(a, b)]
        if op == "X":
            a = btl(fsm, traco, phi[1])
            return [a[nxt[i]] for i in range(n)]
        if op == "U":
            a, b = btl(fsm, traco, phi[1]), btl(fsm, traco, phi[2])
            v = [False] * n                       # menor ponto fixo
            while True:
                novo = [b[i] or (a[i] and v[nxt[i]]) for i in range(n)]
                if novo == v:
                    return v
                v = novo
        if op == "F":
            return btl(fsm, traco, ("U", ("true",), phi[1]))
        if op == "G":
            return btl(fsm, traco, ("not", ("F", ("not", phi[1]))))
        raise ValueError(op)

    def valida(fsm, phi):
        """Σ ⊨ φ : φ é válida na posição 0 de todos os traços 'rooted'.
        Devolve (True, []) ou (False, contra-exemplos)."""
        contra = [t for t in fsm.tracos() if not btl(fsm, t, phi)[0]]
        return (not contra), contra

    def mostra_traco(t):
        pref, k = t
        return f"{' → '.join(map(str, pref[:k]))}{' → ' if k else ''}({' → '.join(map(str, pref[k:]))})^ω"

    return btl, mostra_traco, valida


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Exemplo (A)

    ```
    0: while z > 0:
    1:    z = z - 1
    2: stop
    ```

    O espaço de estados é uma partição do domínio de $(z,c)\in\mathbb{N}\times\{0,1,2\}$:

    $$
    s_0 \equiv c=0\land z>0,\quad s_1\equiv c=0\land z\le 0,\quad s_2\equiv c=1,\quad
    s_3 \equiv c=2\land z=0,\quad s_4\equiv c=2\land z\neq 0
    $$

    $I\equiv\{s_0,s_1\}$; $\delta$: $s_0\to s_2$, $s_2\to s_0$, $s_2\to s_1$, $s_1\to s_3$, $s_1\to s_4$.
    *Labels* $L\equiv\{start,stop\}$ com $\ell\equiv\{(s,start)\mid s\neq s_3\}\cup\{(s_3,stop)\}$.

    Quer-se verificar $\;\Sigma\models F\,stop$.
    """)
    return


@app.cell
def _(FSM):
    QA = ["s0", "s1", "s2", "s3", "s4"]
    fsmA = FSM(
        QA, {"s0", "s1"},
        {("s0", "s2"), ("s2", "s0"), ("s2", "s1"), ("s1", "s3"), ("s1", "s4")},
        label={s: ({"stop"} if s == "s3" else {"start"}) for s in QA},
        E={"s4"},
    )
    F_stop = ("F", ("p", "stop"))
    return F_stop, fsmA


@app.cell
def _(nx, plt):
    def desenha(fsm, pos=None, destaque=(), titulo=""):
        G = nx.DiGraph()
        G.add_nodes_from(fsm.Q)
        G.add_edges_from(fsm.delta)
        pos = pos or nx.spring_layout(G, seed=1)
        cores = ["#f4a6a6" if s in fsm.E else "#a6d8f4" if s in fsm.I else "#dddddd" for s in fsm.Q]
        fig, ax = plt.subplots(figsize=(6, 3.5))
        nx.draw_networkx(G, pos, ax=ax, node_color=cores, node_size=700, font_size=8,
                         connectionstyle="arc3,rad=0.15", arrowsize=15)
        if destaque:
            nx.draw_networkx_edges(G, pos, edgelist=list(destaque), ax=ax, edge_color="red",
                                   width=2.5, connectionstyle="arc3,rad=0.15", arrowsize=15)
        ax.set_title(titulo + "   (azul: iniciais, vermelho: erro)", fontsize=9)
        ax.axis("off")
        return fig

    return (desenha,)


@app.cell
def _(F_stop, desenha, fsmA, mo, mostra_traco, valida):
    okA, contraA = valida(fsmA, F_stop)
    _pos = {"s0": (0, 1), "s2": (0, 0), "s1": (1, 1), "s3": (0.7, 0), "s4": (1.3, 0)}
    _pref, _k = contraA[0]
    _laco = list(zip(_pref, _pref[1:])) + [(_pref[-1], _pref[_k])]
    mo.vstack([
        desenha(fsmA, _pos, _laco, "Exemplo (A)"),
        mo.md(f"**Σ ⊨ F stop ?** `{okA}`\n\nTraços 'rooted' que violam `F stop`:\n\n"
              + "\n".join(f"* `{mostra_traco(t)}`" for t in contraA)),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Como previsto, `F stop` **não** é válida na FSM: o *loop* $s_0\to s_2\to s_0$ e o estado $s_4$
    produzem traços que nunca chegam a $s_3$. O programa, pelo contrário, termina sempre: a FSM tem
    mais traços do que o programa.

    ### ETS do Exemplo (A)

    Marcando $E\equiv\{s_4\}$ (o programa pára com $z\neq 0$), calculam-se os pontos fixos

    $$r\in R\equiv r\in I\lor\exists (s,r)\in\delta\cdot s\in R\qquad
    e\in U\equiv e\in E\lor\exists (e,s)\in\delta\cdot s\in U$$

    O ETS é inseguro sse $R\cap U\neq\emptyset$.
    """)
    return


@app.cell
def _(fsmA, mo):
    RA, UA = fsmA.alcancaveis(), fsmA.inseguros()
    mo.md(f"""
    * $R$ = `{sorted(RA)}`
    * $U$ = `{sorted(UA)}`
    * $R\\cap U$ = `{sorted(RA & UA)}` → o ETS é **{'inseguro' if RA & UA else 'seguro'}**
    * $|\\delta^*|$ = {len(fsmA.fecho())} pares
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Exemplo (B)

    Limitando $z$ a $\mathbb{Z}_N\equiv\{0,\dots,N-1\}$:

    ```
    assert (0 <= z) and (z < N)
    0: while z > 0:
    1:    z = z - 1
    2: stop
    ```

    $Q\equiv\mathbb{Z}_N\times\mathbb{Z}_3$, $I\equiv\{(n,0)\mid 0\le n<N\}$ e
    $(0,0)\to(0,2)$, $(n,0)\to(n,1)$ e $(n,1)\to(n-1,0)$ para $N>n>0$.
    $\ell(0,2)=stop$ e $\ell(n,0)=start$.

    Como o grafo não tem ciclos, todos os traços acabam em $(0,2)$ e $\Sigma\models F\,stop$.
    Como ETS, com $E\equiv\{(n,2)\mid n\neq 0\}$, o sistema é seguro.
    """)
    return


@app.cell
def _(mo):
    N_ui = mo.ui.slider(2, 12, value=5, label="N", show_value=True)
    N_ui
    return (N_ui,)


@app.cell
def _(FSM, N_ui):
    N = N_ui.value
    QB = [(z, c) for z in range(N) for c in range(3)]
    deltaB = {((0, 0), (0, 2))}
    deltaB |= {((n, 0), (n, 1)) for n in range(1, N)}
    deltaB |= {((n, 1), (n - 1, 0)) for n in range(1, N)}
    labB = {(0, 2): {"stop"}} | {(n, 0): {"start"} for n in range(N)}
    fsmB = FSM(QB, {(n, 0) for n in range(N)}, deltaB, label=labB,
               E={(n, 2) for n in range(1, N)})
    return N, fsmB


@app.cell
def _(F_stop, N, desenha, fsmB, mo, mostra_traco, valida):
    okB, contraB = valida(fsmB, F_stop)
    _pos = {(z, c): (z, -c) for (z, c) in fsmB.Q}
    RB, UB = fsmB.alcancaveis(), fsmB.inseguros()
    _tr = fsmB.tracos(inicio=[(N - 1, 0)])[0]
    mo.vstack([
        desenha(fsmB, _pos, titulo=f"Exemplo (B), N={N}"),
        mo.md(f"""
    **Σ ⊨ F stop ?** `{okB}`  ({len(fsmB.tracos())} traços 'rooted')

    Traço a partir de $({N-1},0)$: `{mostra_traco(_tr)}`

    ETS: $R\\cap U$ = `{sorted(RB & UB)}` → **{'inseguro' if RB & UB else 'seguro'}**
    """),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Outras fórmulas BTL

    Escolha uma fórmula e um exemplo para ver em que traços é válida.
    """)
    return


@app.cell
def _(mo):
    formulas = {
        "F stop": ("F", ("p", "stop")),
        "G start": ("G", ("p", "start")),
        "start U stop": ("U", ("p", "start"), ("p", "stop")),
        "X start": ("X", ("p", "start")),
        "G (stop → X stop)": ("G", ("imp", ("p", "stop"), ("X", ("p", "stop")))),
        "F G stop": ("F", ("G", ("p", "stop"))),
        "G F start": ("G", ("F", ("p", "start"))),
    }
    f_ui = mo.ui.dropdown(options=list(formulas), value="start U stop", label="fórmula")
    ex_ui = mo.ui.radio(options=["Exemplo (A)", "Exemplo (B)"], value="Exemplo (A)")
    mo.hstack([f_ui, ex_ui])
    return ex_ui, f_ui, formulas


@app.cell
def _(btl, ex_ui, f_ui, formulas, fsmA, fsmB, mo, mostra_traco):
    _fsm = fsmA if ex_ui.value == "Exemplo (A)" else fsmB
    _phi = formulas[f_ui.value]
    _linhas = [f"| `{mostra_traco(t)}` | {'✅' if btl(_fsm, t, _phi)[0] else '❌'} |"
               for t in _fsm.tracos()]
    mo.md(f"| traço | α ⊨ {f_ui.value} |\n|---|---|\n" + "\n".join(_linhas))
    return


if __name__ == "__main__":
    app.run()
