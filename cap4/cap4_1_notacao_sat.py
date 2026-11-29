import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import z3

    return mo, z3


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Capítulo 4 (1ª parte) — Verificação com SAT e notação "livre de variáveis"

    Este notebook acompanha as secções *"Verificação usando algoritmos de SAT"*,
    *"Notação livre de variáveis"* e *Exemplo 1*.

    Os *solvers* SMT não decidem a validade de fórmulas quantificadas genéricas, mas decidem se uma
    fórmula $P$ **sem quantificadores** é satisfazível e, quando é, devolvem um modelo
    $m\equiv\{x\leftarrow\upsilon\}$ com $m\models P$:

    $$
    m \leftarrow \mathsf{SAT}(P) \qquad\qquad m=\emptyset \;\text{ quando } P \text{ é } \textbf{unsat}.
    $$

    $\mathsf{SAT}^+$ é a variante que produz **todos** os modelos (quando são em número finito).
    Com $\mathsf{SAT}$ responde-se a:

    1. $\models\forall x\cdot P$ sse $\mathsf{SAT}(\neg P)=\emptyset$; um modelo de $\neg P$ é um **contra-exemplo** de $P$;
    2. $\models\forall x\cdot P\to Q$ sse $\mathsf{SAT}(P\land\neg Q)=\emptyset$.
    """)
    return


@app.cell
def _(z3):
    def SAT(*P):
        """m ← SAT(P): devolve um modelo (dicionário) ou None (o caso m = ∅)."""
        s = z3.Solver()
        s.add(*P)
        r = s.check()
        if r == z3.unknown:
            raise RuntimeError("o solver respondeu 'unknown'")
        if r == z3.unsat:
            return None
        m = s.model()
        return {str(d): m[d] for d in sorted(m.decls(), key=str)}

    def SAT_mais(P, vs, limite=64):
        """SAT⁺(P): enumera os modelos de P restritos às variáveis vs (bloqueando cada um)."""
        s = z3.Solver()
        s.add(P)
        modelos = []
        while len(modelos) < limite and s.check() == z3.sat:
            m = s.model()
            vals = [m.eval(v, model_completion=True) for v in vs]
            modelos.append(dict(zip(map(str, vs), vals)))
            s.add(z3.Or([v != a for v, a in zip(vs, vals)]))
        return modelos

    def tautologia(P):
        """(True, None) se ⊨ ∀x·P; senão (False, contra-exemplo)."""
        m = SAT(z3.Not(P))
        return m is None, m

    def implica(P, Q):
        """⊨ ∀x·P → Q  sse  SAT(P ∧ ¬Q) = ∅."""
        m = SAT(P, z3.Not(Q))
        return m is None, m

    return SAT, SAT_mais, implica, tautologia


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Experimentar $\mathsf{SAT}$, $\mathsf{SAT}^+$ e tautologias

    As variáveis `x`, `y`, `z` são vetores de 4 *bits* (sem sinal), para que o número de modelos seja
    finito e $\mathsf{SAT}^+$ termine. Escreva fórmulas na sintaxe do Z3
    (`And`, `Or`, `Not`, `Implies`, `If`, `ULT`, `UGE`, …).
    """)
    return


@app.cell
def _(mo):
    P_ui = mo.ui.text(value="And(x + y == 5, ULT(x, y), z == 0)", label="P", full_width=True)
    Q_ui = mo.ui.text(value="ULE(x, 2)", label="Q", full_width=True)
    mo.vstack([P_ui, Q_ui])
    return P_ui, Q_ui


@app.cell
def _(P_ui, Q_ui, SAT, SAT_mais, implica, mo, tautologia, z3):
    _x, _y, _z = z3.BitVecs("x y z", 4)
    _amb = {n: getattr(z3, n) for n in ("And", "Or", "Not", "Implies", "If", "ULT", "ULE", "UGT", "UGE", "Xor")}
    _amb.update(x=_x, y=_y, z=_z)

    def _fmt(m):
        return "∅" if m is None else "{" + ", ".join(f"{k} ← {v}" for k, v in m.items()) + "}"

    try:
        _P = eval(P_ui.value, _amb)
        _Q = eval(Q_ui.value, _amb)
        _todos = SAT_mais(_P, [_x, _y, _z])
        _tP, _cP = tautologia(_P)
        _tPQ, _cPQ = implica(_P, _Q)
        _out = mo.md(f"""
    | pergunta | resposta |
    |---|---|
    | $m\\leftarrow\\mathsf{{SAT}}(P)$ | `{_fmt(SAT(_P))}` |
    | número de modelos ($\\mathsf{{SAT}}^+$) | {len(_todos)}{' (limite atingido)' if len(_todos) == 64 else ''} |
    | $P$ é tautologia? | {'sim' if _tP else 'não — contra-exemplo `' + _fmt(_cP) + '`'} |
    | $P\\to Q$ é tautologia? | {'sim' if _tPQ else 'não — contra-exemplo `' + _fmt(_cPQ) + '`'} |

    $\\mathsf{{SAT}}^+(P)$ (primeiros modelos): `{'; '.join(_fmt(m) for m in _todos[:12])}`
    """)
    except Exception as _e:
        _out = mo.md(f"Erro a interpretar as fórmulas: `{_e}`")
    _out
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## O operador $\mathsf{next}$ e os "clones" das variáveis

    A indução simples para $G\,P$ num FOTS $\Sigma\equiv\langle X,I,T\rangle$ escreve-se com
    quantificadores, $\models\forall s\cdot I(s)\to P(s)$ e $\models\forall s,s'\cdot P(s)\land T(s,s')\to P(s')$;
    mas o $\mathsf{SAT}$ trabalha com um conjunto **fixo** de variáveis livres. Introduz-se por isso um operador
    **determinístico** $\mathsf{next}$ que cria "clones" das variáveis:

    $$
    X_0\equiv X,\qquad X_{i}\equiv \mathsf{next}(X_{i-1}) = (X_{i-1})'.
    $$

    A sequência $\{X_i\}_{i\ge0}$ é um **dicionário** construído uma só vez: pedir $X_i$ duas vezes devolve
    as mesmas variáveis. Na classe seguinte isso é feito com uma *cache* e nomes indexados
    (`x_0`, `x_1`, …), como se recomenda no texto em alternativa ao `FreshSymbol`.

    Um predicado **$n$-ário** é uma expressão nas variáveis livres $X_0,\dots,X_{n-1}$ e

    $$
    P'\equiv P\{X_i/X_{i+1}\ \text{para}\ i<n\},\qquad \mathsf{top}(P)=X_{n-1}.
    $$
    """)
    return


@app.cell
def _(z3):
    class Clones:
        """Variáveis base X = {nome: sort} e os seus clones X_i, criados uma única vez (next determinístico)."""

        def __init__(self, X, prefixo=""):
            self.X, self.prefixo, self._cache = dict(X), prefixo, {}

        def __getitem__(self, i):
            if i not in self._cache:
                self._cache[i] = {v: z3.Const(f"{self.prefixo}{v}_{i}", s) for v, s in self.X.items()}
            return self._cache[i]

        def lista(self, i):
            return list(self[i].values())

    class Pred:
        """Predicado n-ário sobre os clones X_0 … X_{n-1} de uma família `Clones`."""

        def __init__(self, cl, fml, n):
            self.cl, self.fml, self.n = cl, fml, n

        @staticmethod
        def unario(cl, f):
            """f: dicionário de variáveis -> fórmula; devolve o predicado unário f(X_0)."""
            return Pred(cl, f(cl[0]), 1)

        @staticmethod
        def binario(cl, f):
            """f: (s, t) -> fórmula; devolve o predicado binário f(X_0, X_1)."""
            return Pred(cl, f(cl[0], cl[1]), 2)

        def linha(self):
            """P' ≡ P{X_i / X_{i+1}, i < n}: as variáveis passam a ser X_1 … X_n (top = X_n)."""
            if self.n == 0:
                return self
            pares = [(a, b) for i in range(self.n) for a, b in zip(self.cl.lista(i), self.cl.lista(i + 1))]
            return Pred(self.cl, z3.substitute(self.fml, *pares), self.n + 1)

        def top(self):
            return self.cl[max(self.n - 1, 0)]

        def __and__(self, outro):
            return Pred(self.cl, z3.And(self.fml, outro.fml), max(self.n, outro.n))

        def __invert__(self):
            return Pred(self.cl, z3.Not(self.fml), self.n)

    def verdade(cl):
        """True: um predicado sem variáveis (aridade 0)."""
        return Pred(cl, z3.BoolVal(True), 0)

    def potencia(P, n):
        """P^0 ≡ True ;  P^{n+1} ≡ P ∧ (P^n)'   (vale para unários e binários)."""
        R = verdade(P.cl)
        for _ in range(n):
            R = P & R.linha()
        return R

    return Clones, Pred, potencia, verdade


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Nota sobre a aridade.** Em $P'$ todas as variáveis andam uma posição; a variável "mais recente" passa a ser
    $X_n$. Por isso, no código, `linha()` devolve um predicado cuja última variável é $X_n$: um predicado sobre
    $X_1,\dots,X_n$ (o $X_0$ deixa de ocorrer). Com esta convenção

    $$
    T^0\equiv\mathsf{True},\quad T^{n+1}\equiv T\land(T^n)',\qquad
    P^0\equiv\mathsf{True},\quad P^{n+1}\equiv P\land(P^n)',\qquad \mathsf{top}(T^n)=X_n,
    $$

    e, porque $\mathsf{next}$ é determinístico, $(P\land T)^n\equiv P^n\land T^n$.

    ## Exemplo 1 — indução e $k$-indução sem quantificadores

    Considere-se o FOTS com $X=\{x,y\}$ inteiros,

    $$
    I\equiv(x=0)\land(y=1),\qquad T\equiv(x'=y)\land(y'=x+1),
    $$

    cujos estados acessíveis são $(0,1),(1,1),(1,2),(2,2),(2,3),\dots$ Escolha uma propriedade $P$ e o $k$:

    * indução simples: $\mathsf{SAT}(I\land\neg P)=\emptyset$ e $\mathsf{SAT}(P\land T\land\neg P')=\emptyset$;
    * $k$-indução: $\mathsf{SAT}(I\land T^{k-1}\land\neg P^k)=\emptyset$ e $\mathsf{SAT}(P^k\land T^k\land\neg P^{k+1})=\emptyset$.
    """)
    return


@app.cell
def _(mo):
    prop_ui = mo.ui.dropdown(
        options={
            "x ≥ 0": "x >= 0",
            "x ≤ y": "x <= y",
            "y ≤ x + 1": "y <= x + 1",
            "x ≥ 0 ∧ y ≥ 1": "And(x >= 0, y >= 1)",
            "x = y (falsa)": "x == y",
        },
        value="x ≥ 0", label="propriedade P",
    )
    k_ui = mo.ui.slider(1, 5, value=2, label="k", show_value=True)
    mo.hstack([prop_ui, k_ui])
    return k_ui, prop_ui


@app.cell
def _(Clones, Pred, SAT, k_ui, mo, potencia, prop_ui, z3):
    cl = Clones({"x": z3.IntSort(), "y": z3.IntSort()})
    I = Pred.unario(cl, lambda s: z3.And(s["x"] == 0, s["y"] == 1))
    T = Pred.binario(cl, lambda s, t: z3.And(t["x"] == s["y"], t["y"] == s["x"] + 1))
    P = Pred.unario(cl, lambda s: eval(prop_ui.value, {"And": z3.And, "Or": z3.Or}, dict(s)))

    def _fmt(m):
        return "∅" if m is None else "`{" + ", ".join(f"{a} ← {b}" for a, b in m.items()) + "}`"

    _k = k_ui.value
    _ind = [SAT(I.fml, z3.Not(P.fml)), SAT(P.fml, T.fml, z3.Not(P.linha().fml))]
    _kind = [SAT(I.fml, potencia(T, _k - 1).fml, z3.Not(potencia(P, _k).fml)),
             SAT(potencia(P, _k).fml, potencia(T, _k).fml, z3.Not(potencia(P, _k + 1).fml))]

    def _ok(ms):
        return "✅ prova $G\\,P$" if all(m is None for m in ms) else "❌ não prova"

    mo.md(f"""
    | teste | $m$ |
    |---|---|
    | $\\mathsf{{SAT}}(I\\land\\neg P)$ | {_fmt(_ind[0])} |
    | $\\mathsf{{SAT}}(P\\land T\\land\\neg P')$ | {_fmt(_ind[1])} |
    | **indução simples** | {_ok(_ind)} |
    | $\\mathsf{{SAT}}(I\\land T^{{{_k - 1}}}\\land\\neg P^{{{_k}}})$ | {_fmt(_kind[0])} |
    | $\\mathsf{{SAT}}(P^{{{_k}}}\\land T^{{{_k}}}\\land\\neg P^{{{_k + 1}}})$ | {_fmt(_kind[1])} |
    | **{_k}-indução** | {_ok(_kind)} |

    Um modelo do passo indutivo **não** é forçosamente um traço acessível (é um *contra-exemplo à indução*);
    um modelo do caso base é um contra-exemplo verdadeiro de $G\\,P$.
    """)
    return I, P, T, cl


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### As fórmulas geradas

    As potências constroem-se uma só vez a partir de $T$ e $P$, sem nunca escrever índices à mão:
    """)
    return


@app.cell
def _(P, T, mo, potencia, z3):
    _n = 3
    _Tn, _Pn = potencia(T, _n), potencia(P, _n)
    _iguais = z3.Solver()
    _iguais.add(z3.Not(potencia(P & T, _n).fml == z3.And(_Pn.fml, _Tn.fml)))
    mo.md(f"""
    * $T^{{{_n}}}$ = `{z3.simplify(_Tn.fml)}`
    * $\\mathsf{{top}}(T^{{{_n}}})$ = `{list(_Tn.top().values())}`
    * $P^{{{_n}}}$ = `{z3.simplify(_Pn.fml)}`
    * $(P\\land T)^{{{_n}}}\\equiv P^{{{_n}}}\\land T^{{{_n}}}$ ? **{'sim' if _iguais.check() == z3.unsat else 'não'}**
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## `Symbol` *versus* `FreshSymbol` (PySMT)

    Em PySMT as variáveis base criam-se com `Symbol` e os clones podiam criar-se com `FreshSymbol`. A diferença
    essencial: `Symbol` com o mesmo nome devolve **a mesma** variável (como $\mathsf{next}$), enquanto
    cada invocação de `FreshSymbol` produz uma variável **nova**. Daí a recomendação do texto: usar só `Symbol`
    com nomes indexados e controlar o índice diretamente.
    """)
    return


@app.cell
def _(mo):
    try:
        from pysmt.shortcuts import FreshSymbol, Symbol, reset_env
        from pysmt.typing import INT

        reset_env()
        _a, _b = Symbol("x_1", INT), Symbol("x_1", INT)
        _c, _d = FreshSymbol(INT, template="x_%d"), FreshSymbol(INT, template="x_%d")
        _out = mo.md(f"""
    | invocação | resultado | iguais? |
    |---|---|---|
    | `Symbol("x_1", INT)` duas vezes | `{_a}`, `{_b}` | **{_a is _b}** |
    | `FreshSymbol(INT)` duas vezes | `{_c}`, `{_d}` | **{_c is _d}** |
    """)
    except ImportError:
        _out = mo.md("_O PySMT não está instalado (`pip install pysmt`)._")
    _out
    return


if __name__ == "__main__":
    app.run()
