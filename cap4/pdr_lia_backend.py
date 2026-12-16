"""Backend de `pdr_lia`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `pdr_lia_frontend.py`.
"""

import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")

with app.setup:
    import z3


@app.function
def mbp(model, elim, fml):
    """Model-based projection: elimina as variáveis `elim` de `fml`, guiado por `model`.
    O resultado R satisfaz  model ⊨ R  e  R → ∃ elim · fml."""
    n = len(elim)
    arr = (z3.z3types.Ast * n)(*[v.as_ast() for v in elim])
    r = z3.Z3_qe_model_project(fml.ctx_ref(), model.model, n, arr, fml.as_ast())
    return z3.ExprRef(r, fml.ctx)


@app.function
def literais(f):
    """Fórmula (conjunção) -> lista de literais; igualdades inteiras partidas em ≤ e ≥."""
    f = z3.simplify(f)
    if z3.is_true(f):
        return []
    if z3.is_and(f):
        return [l for c in f.children() for l in literais(c)]
    if z3.is_eq(f) and z3.is_int(f.arg(0)):
        return [f.arg(0) <= f.arg(1), f.arg(0) >= f.arg(1)]
    return [f]


@app.function
def conj(cubo):
    return z3.And(cubo) if len(cubo) > 1 else (cubo[0] if cubo else z3.BoolVal(True))


@app.class_definition
class CFA:
    """Variáveis inteiras, local inicial, local de erro e uma relação τ(X,X') por ramo."""

    def __init__(self, nomes, ramos, programa, init="system", error="error"):
        self.nomes = nomes
        self.X = [z3.Int(n) for n in nomes]
        self.Xp = [z3.Int(n + "'") for n in nomes]
        self.init, self.error = init, error
        self.ramos = ramos
        self.programa = programa
        self.locais = sorted({l for e in ramos for l in e},
                             key=lambda l: (l != init, l == error))

    def linha(self, f):                 # f(X) -> f(X')
        return z3.substitute(f, *zip(self.X, self.Xp))

    def entradas(self, l):              # ramos que chegam a l
        return [(a, t) for (a, b), t in self.ramos.items() if b == l]


@app.function
def exemplos():
    x, y, n = z3.Ints("x y n")
    xp, yp, np_ = z3.Ints("x' y' n'")
    And = z3.And
    return {
        "1. contador (seguro)": CFA(
            ["x", "n"],
            {("system", "do"): And(xp == 0, np_ >= 0),
             ("do", "do"): And(x < n, xp == x + 1, np_ == n),
             ("do", "stop"): And(x >= n, xp == x, np_ == n),
             ("stop", "error"): And(x != n, xp == x, np_ == n)},
            "assume n ≥ 0; x := 0; while x < n: x := x+1; assert x = n"),
        "2. contador sem n ≥ 0 (inseguro)": CFA(
            ["x", "n"],
            {("system", "do"): xp == 0,
             ("do", "do"): And(x < n, xp == x + 1, np_ == n),
             ("do", "stop"): And(x >= n, xp == x, np_ == n),
             ("stop", "error"): And(x != n, xp == x, np_ == n)},
            "x := 0; while x < n: x := x+1; assert x = n"),
        "3. passo 2 (inseguro, contra-exemplo longo)": CFA(
            ["x"],
            {("system", "do"): xp == 0,
             ("do", "do"): And(x < 5, xp == x + 2),
             ("do", "stop"): And(x >= 5, xp == x),
             ("stop", "error"): And(x != 5, xp == x)},
            "x := 0; while x < 5: x := x+2; assert x = 5"),
        "4. duas velocidades (seguro; precisa de generalização)": CFA(
            ["x", "y"],
            {("system", "do"): And(xp == 0, yp == 0),
             ("do", "do"): And(x < 100, xp == x + 1, yp == y + 2),
             ("do", "stop"): And(x >= 100, xp == x, yp == y),
             ("stop", "error"): And(y < x, xp == x, yp == y)},
            "x := 0; y := 0; while x < 100: x := x+1, y := y+2; assert y ≥ x"),
        "5. transferência (seguro; este PDR diverge)": CFA(
            ["x", "y", "n"],
            {("system", "do"): And(xp == 0, yp == np_, np_ >= 0),
             ("do", "do"): And(y > 0, xp == x + 1, yp == y - 1, np_ == n),
             ("do", "stop"): And(y <= 0, xp == x, yp == y, np_ == n),
             ("stop", "error"): And(x != n, xp == x, yp == y, np_ == n)},
            "assume n ≥ 0; x := 0; y := n; while y > 0: x := x+1, y := y-1; assert x = n"),
    }


@app.class_definition
class Limite(Exception):
    pass


@app.class_definition
class PDR:
    def __init__(self, S, generalizar=True, usar_mbp=True, max_N=10, max_passos=300):
        self.S, self.generalizar, self.usar_mbp = S, generalizar, usar_mbp
        self.max_N, self.max_passos = max_N, max_passos
        self.lemas = {l: [] for l in S.locais}    # local -> [[cubo, nível]] ; lema = ¬cubo
        self.N, self.passos, self.log = 0, 0, []

    def nota(self, acao, local, formula):
        self.log.append({"N": self.N, "ação": acao, "local": local, "fórmula": formula})

    def F(self, i, l):
        """Frame F_i(ℓ): conjunção dos lemas de nível ≥ i."""
        if l == self.S.init:
            return z3.BoolVal(True)
        if i == 0:
            return z3.BoolVal(False)
        return z3.And([z3.Not(conj(c)) for c, k in self.lemas[l] if k >= i])

    def tem_predecessor(self, cubo, l, i):
        """Algum ramo (a,l) com F_{i-1}(a) ∧ τ ∧ cubo' satisfazível?"""
        for a, tau in self.S.entradas(l):
            s = z3.Solver()
            s.add(self.F(i - 1, a), tau, self.S.linha(conj(cubo)))
            if s.check() == z3.sat:
                return a, tau, s.model()
        return None

    def predecessor(self, tau, cubo, m):
        S = self.S
        if self.usar_mbp:      # cubo de (des)igualdades lineares: cobre infinitos estados
            return literais(mbp(m, S.Xp, z3.And(tau, S.linha(conj(cubo)))))
        return [v == m.eval(v, model_completion=True) for v in S.X]   # um só estado

    def generaliza(self, cubo, l, i):
        """Retira literais enquanto o cubo continuar sem predecessores em F_{i-1}."""
        if not self.generalizar:
            return cubo
        cubo = list(cubo)
        for lit in list(cubo):
            menor = [k for k in cubo if not k.eq(lit)]
            if self.tem_predecessor(menor, l, i) is None:
                cubo = menor
        return cubo

    def novo_lema(self, cubo, l, nivel):
        for lem in self.lemas[l]:
            if len(lem[0]) == len(cubo) and all(a.eq(b) for a, b in zip(lem[0], cubo)):
                lem[1] = max(lem[1], nivel)
                return
        self.lemas[l].append([cubo, nivel])

    def bloqueia(self, cubo, l, i):
        """Trata a obrigação (cubo, l, i). Devolve None ou o caminho de um contra-exemplo."""
        S = self.S
        pilha = [(cubo, l, i, None)]
        while pilha:
            self.passos += 1
            if self.passos > self.max_passos:
                raise Limite
            ob = pilha[-1]
            cubo, l, i, _ = ob
            if l == S.init:                       # P_system = True: é um estado inicial
                caminho = []
                while ob:
                    caminho.append(ob[1])
                    ob = ob[3]
                self.nota("contra-exemplo", "", " → ".join(caminho))
                return caminho
            r = self.tem_predecessor(cubo, l, i)
            if r is None:
                g = self.generaliza(cubo, l, i)
                j = i                             # empurra o lema o mais longe possível
                while j < self.N and self.tem_predecessor(g, l, j + 1) is None:
                    j += 1
                self.novo_lema(g, l, j)
                self.nota(f"lema em F_{j}", l, str(z3.simplify(z3.Not(conj(g)))))
                pilha.pop()
            else:
                a, tau, m = r
                p = self.predecessor(tau, cubo, m)
                self.nota(f"obrigação de nível {i - 1}", a, str(conj(p)))
                pilha.append((p, a, i - 1, ob))
        return None

    def propaga(self):
        """Empurra lemas; devolve i se F_i = F_{i+1} em todos os locais."""
        for i in range(1, self.N + 1):
            for l in self.S.locais:
                for lem in self.lemas[l]:
                    if lem[1] == i and self.tem_predecessor(lem[0], l, i + 1) is None:
                        lem[1] = i + 1
            if all(k != i for l in self.S.locais for _, k in self.lemas[l]):
                return i
        return None

    def resolve(self):
        S = self.S
        try:
            while self.N < self.max_N:
                self.N += 1
                self.nota("novo frame", "", f"N = {self.N}")
                cex = self.bloqueia([], S.error, self.N)
                if cex:
                    return "unsat", cex
                i = self.propaga()
                if i is not None:
                    self.nota("ponto fixo", "", f"F_{i} = F_{i + 1}")
                    return "sat", {l: z3.simplify(self.F(i + 1, l)) for l in S.locais}
        except Limite:
            self.nota("limite de passos", "", f"{self.max_passos} obrigações tratadas")
        return "unknown", None


@app.function
def e_modelo(S, inv):
    """Verificação independente: `inv` satisfaz todas as CHC's?"""
    if not z3.is_true(inv[S.init]):
        return False
    for (a, b), tau in S.ramos.items():
        s = z3.Solver()
        s.add(inv[a], tau, z3.Not(S.linha(inv[b])))
        if s.check() != z3.unsat:
            return False
    s = z3.Solver()
    s.add(inv[S.error])
    return s.check() == z3.unsat


@app.function
def concretiza(S, caminho):
    """Valores concretos ao longo do caminho do contra-exemplo (BMC sobre esse caminho)."""
    E = [[z3.Int(f"{n}_{i}") for n in S.nomes] for i in range(len(caminho))]
    s = z3.Solver()
    for i, e in enumerate(zip(caminho, caminho[1:])):
        s.add(z3.substitute(S.ramos[e], *zip(S.X, E[i]), *zip(S.Xp, E[i + 1])))
    if s.check() != z3.sat:
        return None
    m = s.model()
    return [{"local": caminho[i],
             **{n: m.eval(v, model_completion=True).as_long() for n, v in zip(S.nomes, E[i])}}
            for i in range(len(caminho))]


@app.function
def spacer(S, timeout_ms=10_000):
    """O mesmo sistema de CHC's entregue ao Spacer."""
    P = {l: z3.Function("P_" + l, *[z3.IntSort()] * len(S.X), z3.BoolSort()) for l in S.locais}
    s = z3.SolverFor("HORN")
    s.set("timeout", timeout_ms)
    s.add(z3.ForAll(S.X, P[S.init](*S.X)))
    for (a, b), tau in S.ramos.items():
        s.add(z3.ForAll(S.X + S.Xp, z3.Implies(z3.And(P[a](*S.X), tau), P[b](*S.Xp))))
    s.add(z3.ForAll(S.X, z3.Implies(P[S.error](*S.X), False)))
    r = s.check()
    inv = None
    if r == z3.sat:
        m = s.model()
        inv = {l: z3.simplify(m.eval(P[l](*S.X))) for l in S.locais}
    return str(r), inv


@app.class_definition
class TestPDR:
    """Testes pytest: `pytest pdr_lia_backend.py`."""

    @staticmethod
    def cfa(prefixo):
        return next(S for nome, S in exemplos().items() if nome.startswith(prefixo))

    def test_exemplos_e_cfa(self):
        assert len(exemplos()) == 5
        S = self.cfa("1.")
        assert set(S.locais) == {"system", "do", "stop", "error"} and S.nomes == ["x", "n"]
        assert sorted(a for a, _ in S.entradas("do")) == ["do", "system"]
        assert str(S.linha(S.X[0] > S.X[1])) == "x' > n'"

    def test_literais_e_conj(self):
        x, y = z3.Ints("x y")
        assert literais(z3.BoolVal(True)) == []
        assert len(literais(z3.And(x == 1, y < 2))) == 3      # a igualdade parte-se em ≤ e ≥
        assert z3.is_true(conj([]))
        lit = x > 0
        assert conj([lit]) is lit and z3.is_and(conj([lit, y > 0]))

    def test_mbp(self):
        x, y = z3.Ints("x y")
        fml = z3.And(x == y + 1, y > 0)
        s = z3.Solver()
        s.add(fml)
        assert s.check() == z3.sat
        m = s.model()
        R = mbp(m, [y], fml)
        assert z3.is_true(m.eval(R, model_completion=True))           # model ⊨ R
        s = z3.Solver()
        s.add(R, z3.Not(z3.Exists([y], fml)))                         # R → ∃y · fml
        assert s.check() == z3.unsat

    def test_pdr_prova_seguranca(self):
        S = self.cfa("1.")
        r, inv = PDR(S).resolve()
        assert r == "sat" and e_modelo(S, inv)

    def test_pdr_encontra_contra_exemplo(self):
        S = self.cfa("2.")
        r, caminho = PDR(S).resolve()
        assert r == "unsat" and caminho[0] == "system" and caminho[-1] == "error"
        valores = concretiza(S, caminho)
        assert valores is not None and [v["local"] for v in valores] == list(caminho)

    def test_spacer(self):
        S = self.cfa("1.")
        r, inv = spacer(S)
        assert r == "sat" and e_modelo(S, inv)
        assert spacer(self.cfa("2.")) == ("unsat", None)

    def test_e_modelo_rejeita(self):
        S = self.cfa("1.")
        assert not e_modelo(S, {l: z3.BoolVal(True) for l in S.locais})


if __name__ == "__main__":
    app.run()
