"""Backend de `pdr_bv`: definições reutilizáveis (uma por célula) e testes pytest.

Um PDR didático sobre CHC's com variáveis booleanas e *bit-vectors*, irmão de `pdr_lia_backend.py`.
A interface está em `pdr_bv_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import z3


@app.function
def variavel(nome, tipo):
    """Constante Z3 de nome `nome`: booleana se `tipo is bool`, senão um bit-vector com `tipo` bits."""
    return z3.Bool(nome) if tipo is bool else z3.BitVec(nome, tipo)


@app.function
def conj(cubo):
    """Conjunção dos literais de um cubo (o cubo vazio é True)."""
    return z3.And(cubo) if len(cubo) > 1 else (cubo[0] if cubo else z3.BoolVal(True))


@app.class_definition
class CFA:
    """CFA com variáveis booleanas e bit-vectors: local inicial, local de erro e uma relação τ(X,X') por ramo.

    `variaveis` é um dicionário nome -> tipo, em que o tipo é `bool` ou o número de bits.
    Cada relação τ só pode referir as variáveis X e as suas cópias X' (sem variáveis auxiliares):
    é isso que permite levantar um predecessor fixando o sucessor (ver `levanta`).

    O espaço de estados é visto ao nível do *bit*. Os **átomos** são as variáveis booleanas e os bits
    individuais dos bit-vectors; um **literal** é um átomo ou a sua negação e um **cubo** é uma lista de
    literais. É esta a granularidade a que os lemas são generalizados."""

    def __init__(self, variaveis, ramos, programa, init="system", error="error"):
        self.variaveis = dict(variaveis)
        self.nomes = list(self.variaveis)
        self.X = [variavel(n, t) for n, t in self.variaveis.items()]
        self.Xp = [variavel(n + "'", t) for n, t in self.variaveis.items()]
        self.init, self.error = init, error
        self.ramos = ramos
        self.programa = programa
        self.locais = sorted({l for e in ramos for l in e},
                             key=lambda l: (l != init, l == error))
        # átomos: (texto, fórmula booleana sobre X), um por variável booleana e um por bit
        self.atomos = []
        for n, v in zip(self.nomes, self.X):
            if z3.is_bool(v):
                self.atomos.append((n, v))
            else:
                self.atomos += [(f"{n}[{i}]", z3.Extract(i, i, v) == 1) for i in range(v.size())]
        # o identificador da AST de cada átomo dá o seu texto (as fórmulas Z3 são partilhadas)
        self._texto = {a.get_id(): t for t, a in self.atomos}

    def linha(self, f):                 # f(X) -> f(X')
        return z3.substitute(f, *zip(self.X, self.Xp))

    def entradas(self, l):              # ramos que chegam a l
        return [(a, t) for (a, b), t in self.ramos.items() if b == l]

    def texto(self, cubo):
        """Um cubo em notação compacta: `x[3] ∧ ¬x[0] ∧ p` (`x[i]` é o bit i de x)."""
        partes = []
        for lit in cubo:
            neg = z3.is_not(lit)
            atomo = lit.arg(0) if neg else lit
            partes.append(("¬" if neg else "") + self._texto.get(atomo.get_id(), str(atomo)))
        return " ∧ ".join(partes) if partes else "True"


@app.function
def cubo_do_modelo(S, m):
    """O estado X do modelo `m` como cubo completo: um literal por átomo de `S`."""
    return [a if z3.is_true(m.eval(a, model_completion=True)) else z3.Not(a) for _, a in S.atomos]


@app.function
def nucleo(s, literais):
    """Núcleo de insatisfazibilidade: índices de um subconjunto de `literais` que, juntamente com o que já
    está no solver `s`, é insatisfazível. Devolve None se `s` com todos os literais for satisfazível.

    Cada literal é guardado por uma constante booleana auxiliar, passada ao solver como hipótese
    (*assumption*); o solver devolve as hipóteses que usou na refutação."""
    marcas = [z3.Bool(f"__lit_{k}") for k in range(len(literais))]
    s.push()
    s.add([z3.Implies(p, l) for p, l in zip(marcas, literais)])
    r = s.check(marcas)
    usadas = {str(c) for c in s.unsat_core()} if r == z3.unsat else None
    s.pop()
    if usadas is None:
        return None
    return [k for k, p in enumerate(marcas) if str(p) in usadas]


@app.function
def levanta(S, tau, m):
    """Levantamento (*lifting*) do predecessor: o análogo, para booleanos e bit-vectors, do MBP da versão LIA.

    O modelo `m` satisfaz τ(X,X'): dá um estado x e um sucessor x'. Em vez do estado x completo, procura-se
    um cubo c ⊆ x, o mais pequeno possível, tal que **todo** o estado de c tem a transição τ para esse mesmo
    sucessor x'; isto é, c ∧ (X' = x') ∧ ¬τ é insatisfazível. O cubo c cobre 2^k estados, em que k é o número
    de literais retirados, e substitui 2^k obrigações de prova por uma só."""
    estado = cubo_do_modelo(S, m)
    sucessor = [xp == m.eval(xp, model_completion=True) for xp in S.Xp]
    s = z3.Solver()
    s.add(sucessor)
    s.add(z3.Not(tau))
    usados = nucleo(s, estado)
    if usados is None:                  # só acontece se τ tiver variáveis para além de X e X'
        return estado
    cubo = [estado[k] for k in usados]
    for lit in list(cubo):              # o núcleo devolvido pelo solver não é mínimo: tenta retirar mais
        menor = [k for k in cubo if not k.eq(lit)]
        s.push()
        s.add(menor)
        r = s.check()
        s.pop()
        if r == z3.unsat:
            cubo = menor
    return cubo


@app.function
def exemplos():
    """CFA's de exemplo: dicionário nome -> CFA. As comparações entre bit-vectors são sem sinal.
    Nos ramos para `error` a relação é só a guarda (X' fica livre), o que deixa levantar os predecessores."""
    And, Or, Not = z3.And, z3.Or, z3.Not
    x, xp = z3.BitVec("x", 4), z3.BitVec("x'", 4)            # contador de 4 bits
    a, ap, b, bp = z3.BitVecs("a a' b b'", 3)                # soma em 3 bits
    k, kp = z3.BitVec("k", 3), z3.BitVec("k'", 3)            # contador de 3 bits
    c1, c1p, c2, c2p, t, tp = z3.Bools("c1 c1' c2 c2' t t'")  # exclusão mútua
    p, pp = z3.Bools("p p'")                                 # bit de paridade
    j, jp = z3.BitVec("j", 2), z3.BitVec("j'", 2)            # contador com dados irrelevantes
    return {
        "1. contador de 4 bits com limite (seguro)": CFA(
            {"x": 4},
            {("system", "do"): xp == 0,
             ("do", "do"): And(z3.ULT(x, 10), xp == x + 1),
             ("do", "stop"): And(z3.UGE(x, 10), xp == x),
             ("stop", "error"): x != 10},
            "x := 0; while x < 10: x := x+1; assert x = 10        (x com 4 bits)"),
        "2. soma com overflow (inseguro)": CFA(
            {"a": 3, "b": 3},
            {("system", "do"): And(z3.ULE(ap, 5), bp == ap + 3),
             ("do", "error"): z3.ULT(b, a)},
            "assume a ≤ 5; b := a + 3; assert b ≥ a                (a, b com 3 bits: 5 + 3 dá a volta)"),
        "3. contador até 5 (inseguro, contra-exemplo longo)": CFA(
            {"k": 3},
            {("system", "do"): kp == 0,
             ("do", "do"): And(k != 5, kp == k + 1),
             ("do", "error"): k == 5},
            "k := 0; while true: assert k ≠ 5; k := k+1            (k com 3 bits)"),
        "4. exclusão mútua com vez (seguro; só booleanos)": CFA(
            {"c1": bool, "c2": bool, "t": bool},
            {("system", "do"): And(Not(c1p), Not(c2p)),
             ("do", "do"): Or(
                 And(Not(c1), Not(c2), Not(t), c1p, Not(c2p), tp == t),     # 1 entra (é a sua vez)
                 And(Not(c1), Not(c2), t, c2p, Not(c1p), tp == t),          # 2 entra (é a sua vez)
                 And(c1, Not(c1p), c2p == c2, tp),                          # 1 sai e passa a vez
                 And(c2, Not(c2p), c1p == c1, Not(tp))),                    # 2 sai e passa a vez
             ("do", "error"): And(c1, c2)},
            "dois processos; c_i: i está na secção crítica; t: de quem é a vez; assert ¬(c1 ∧ c2)"),
        "5. exclusão mútua sem guarda (inseguro; só booleanos)": CFA(
            {"c1": bool, "c2": bool},
            {("system", "do"): And(Not(c1p), Not(c2p)),
             ("do", "do"): Or(
                 And(Not(c1), c1p, c2p == c2),                              # 1 entra sem olhar para 2
                 And(Not(c2), c2p, c1p == c1),                              # 2 entra sem olhar para 1
                 And(c1, Not(c1p), c2p == c2),
                 And(c2, Not(c2p), c1p == c1)),
             ("do", "error"): And(c1, c2)},
            "dois processos que entram na secção crítica sem verificar o outro; assert ¬(c1 ∧ c2)"),
        "6. bit de paridade (seguro; booleano + bit-vector)": CFA(
            {"k": 3, "p": bool},
            {("system", "do"): And(kp == 0, Not(pp)),
             ("do", "do"): And(kp == k + 1, pp == Not(p)),
             ("do", "error"): z3.Xor(p, z3.Extract(0, 0, k) == 1)},
            "k := 0; p := false; while true: assert p = (k é ímpar); k := k+1; p := ¬p"),
        "7. contador com dados irrelevantes (seguro; mostra o levantamento)": CFA(
            {"j": 2, "d": 3},
            {("system", "do"): jp == 0,                               # d' fica livre: dados arbitrários
             ("do", "do"): And(j != 2, jp == j + 1),                  # d' fica livre: d := entrada()
             ("do", "error"): j == 3},
            "j := 0; while j ≠ 2: j := j+1; d := entrada(); assert j ≠ 3     (j: 2 bits; d: 3 bits de dados)"),
    }


@app.class_definition
class Limite(Exception):
    """Esgotou-se o orçamento de obrigações de prova."""


@app.class_definition
class PDR:
    """PDR/IC3 sobre um `CFA` de booleanos e bit-vectors, com os *frames* à vista.

    Tem a mesma estrutura do `PDR` de `pdr_lia_backend.py` e as mesmas otimizações, adaptadas ao bit:

    * `levantar`    — os predecessores são cubos levantados (`levanta`), em vez de estados concretos;
                      corresponde ao MBP da versão LIA;
    * `generalizar` — cada lema é generalizado: primeiro pelo núcleo de insatisfazibilidade das consultas
                      de bloqueio, depois retirando literais um a um;
    * cada lema é empurrado para o frame mais alto em que ainda vale, e a propagação procura F_i = F_{i+1}.

    Como o espaço de estados é finito, o algoritmo termina sempre que os limites `max_N` e `max_passos`
    sejam suficientes; as otimizações mudam o custo, não a resposta."""

    def __init__(self, S, generalizar=True, levantar=True, max_N=16, max_passos=2000):
        self.S, self.generalizar, self.levantar = S, generalizar, levantar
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

    def predecessor(self, tau, m):
        """Cubo em X a partir do modelo de uma consulta satisfazível: levantado, ou o estado completo."""
        if self.levantar:
            return levanta(self.S, tau, m)
        return cubo_do_modelo(self.S, m)

    def nucleo_do_bloqueio(self, cubo, l, i):
        """Literais de `cubo` usados para refutar F_{i-1}(a) ∧ τ ∧ cubo' em cada ramo (a,l).
        A união dos núcleos dos vários ramos continua sem predecessores."""
        usados = set()
        for a, tau in self.S.entradas(l):
            s = z3.Solver()
            s.add(self.F(i - 1, a), tau)
            idx = nucleo(s, [self.S.linha(c) for c in cubo])
            if idx is None:             # não acontece: só se chama quando o cubo não tem predecessores
                return list(cubo)
            usados |= set(idx)
        return [c for k, c in enumerate(cubo) if k in usados]

    def generaliza(self, cubo, l, i):
        """Encolhe o cubo (alarga o conjunto de estados excluídos) mantendo-o sem predecessores em F_{i-1}."""
        if not self.generalizar:
            return cubo
        cubo = self.nucleo_do_bloqueio(cubo, l, i)          # 1) de uma vez, pelo núcleo
        for lit in list(cubo):                              # 2) literal a literal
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
                self.nota(f"lema em F_{j}", l, f"¬({S.texto(g)})")
                pilha.pop()
            else:
                a, tau, m = r
                p = self.predecessor(tau, m)
                self.nota(f"obrigação de nível {i - 1}", a, S.texto(p))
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
        """Devolve ("sat", modelo das CHC's), ("unsat", caminho até `error`) ou ("unknown", None)."""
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
    """Valores concretos ao longo do caminho do contra-exemplo (BMC sobre esse caminho).
    Os bit-vectors são mostrados como inteiros sem sinal."""
    E = [[variavel(f"{n}_{i}", t) for n, t in S.variaveis.items()] for i in range(len(caminho))]
    s = z3.Solver()
    for i, e in enumerate(zip(caminho, caminho[1:])):
        s.add(z3.substitute(S.ramos[e], *zip(S.X, E[i]), *zip(S.Xp, E[i + 1])))
    if s.check() != z3.sat:
        return None
    m = s.model()
    estados = []
    for i, local in enumerate(caminho):
        linha = {"local": local}
        for n, v in zip(S.nomes, E[i]):
            r = m.eval(v, model_completion=True)
            linha[n] = z3.is_true(r) if z3.is_bool(v) else r.as_long()
        estados.append(linha)
    return estados


@app.function
def spacer(S, timeout_ms=10_000):
    """O mesmo sistema de CHC's entregue ao Spacer."""
    P = {l: z3.Function("P_" + l, *[v.sort() for v in S.X], z3.BoolSort()) for l in S.locais}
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


@app.function
def compara(S, max_N=30, max_passos=5000):
    """Corre o PDR em `S` com as quatro combinações de otimizações. Devolve uma lista de dicionários com o
    resultado, o número de frames, de obrigações tratadas e de lemas de cada combinação."""
    linhas = []
    for levantar in (True, False):
        for generalizar in (True, False):
            pdr = PDR(S, generalizar=generalizar, levantar=levantar, max_N=max_N, max_passos=max_passos)
            resultado, _ = pdr.resolve()
            linhas.append({"levantar": levantar, "generalizar": generalizar, "resultado": resultado,
                           "N": pdr.N, "obrigações": pdr.passos,
                           "lemas": sum(len(ls) for ls in pdr.lemas.values())})
    return linhas


@app.class_definition
class TestPDRBV:
    """Testes pytest: `pytest pdr_bv_backend.py`."""

    ESPERADO = {"1.": "sat", "2.": "unsat", "3.": "unsat", "4.": "sat", "5.": "unsat", "6.": "sat", "7.": "sat"}

    @staticmethod
    def cfa(prefixo):
        return next(S for nome, S in exemplos().items() if nome.startswith(prefixo))

    @staticmethod
    def unsat(*fs):
        s = z3.Solver()
        s.add(*fs)
        return s.check() == z3.unsat

    def test_variaveis_e_atomos(self):
        assert z3.is_bool(variavel("b", bool)) and variavel("v", 5).size() == 5
        S = self.cfa("6.")
        assert S.nomes == ["k", "p"] and [str(v) for v in S.Xp] == ["k'", "p'"]
        assert [t for t, _ in S.atomos] == ["k[0]", "k[1]", "k[2]", "p"]
        assert set(S.locais) == {"system", "do", "error"} and S.locais[0] == "system" and S.locais[-1] == "error"
        assert sorted(a for a, _ in S.entradas("do")) == ["do", "system"]

    def test_conj_e_texto(self):
        S = self.cfa("6.")
        k0, p = S.atomos[0][1], S.atomos[3][1]
        assert z3.is_true(conj([])) and conj([p]) is p and z3.is_and(conj([k0, p]))
        assert S.texto([]) == "True"
        assert S.texto([k0, z3.Not(p)]) == "k[0] ∧ ¬p"

    def test_cubo_do_modelo(self):
        S = self.cfa("6.")
        k, p = S.X
        s = z3.Solver()
        s.add(k == 5, z3.Not(p))
        assert s.check() == z3.sat
        cubo = cubo_do_modelo(S, s.model())
        assert S.texto(cubo) == "k[0] ∧ ¬k[1] ∧ k[2] ∧ ¬p"           # 5 = 101 em binário
        assert self.unsat(conj(cubo), z3.Or(k != 5, p))

    def test_nucleo(self):
        a, b, c = z3.Bools("a b c")
        s = z3.Solver()
        s.add(a)
        assert 1 in nucleo(s, [b, z3.Not(a), c])                      # ¬a contradiz a
        assert nucleo(s, [b, c]) is None                              # satisfazível: não há núcleo
        s.add(z3.Not(a))
        assert nucleo(s, [b, c]) == []                                # já era insatisfazível sem os literais

    def test_levanta(self):
        S = self.cfa("1.")
        x, xp = S.X[0], S.Xp[0]
        # ramo determinista x' = x + 1 com sucessor 5: o único predecessor é 4, nada se pode retirar
        tau = S.ramos[("do", "do")]
        s = z3.Solver()
        s.add(tau, xp == 5)
        assert s.check() == z3.sat
        cubo = levanta(S, tau, s.model())
        assert len(cubo) == 4 and self.unsat(conj(cubo), x != 4)
        # ramo x' = 0: qualquer estado tem esse sucessor, o cubo levantado é True
        tau = S.ramos[("system", "do")]
        s = z3.Solver()
        s.add(tau, x == 9)
        assert s.check() == z3.sat
        assert levanta(S, tau, s.model()) == []
        # ramo x ≥ 10 ∧ x' = x: o predecessor de 12 é só 12
        tau = S.ramos[("do", "stop")]
        s = z3.Solver()
        s.add(tau, xp == 12)
        assert s.check() == z3.sat
        assert self.unsat(conj(levanta(S, tau, s.model())), x != 12)

    def test_pdr_em_todos_os_exemplos(self):
        for prefixo, esperado in self.ESPERADO.items():
            S = self.cfa(prefixo)
            resultado, testemunha = PDR(S, max_N=30, max_passos=5000).resolve()
            assert resultado == esperado, prefixo
            if esperado == "sat":
                assert e_modelo(S, testemunha), prefixo
            else:
                assert testemunha[0] == "system" and testemunha[-1] == "error", prefixo
                assert concretiza(S, testemunha) is not None, prefixo

    def test_contra_exemplos(self):
        S = self.cfa("2.")
        _, caminho = PDR(S).resolve()
        assert caminho == ["system", "do", "error"]
        estado = concretiza(S, caminho)[1]
        assert estado["a"] == 5 and estado["b"] == 0                  # 5 + 3 = 8 = 0 (mod 8)
        S = self.cfa("3.")
        _, caminho = PDR(S).resolve()
        assert caminho == ["system"] + ["do"] * 6 + ["error"]
        assert [e["k"] for e in concretiza(S, caminho)[1:7]] == [0, 1, 2, 3, 4, 5]
        S = self.cfa("5.")
        _, caminho = PDR(S).resolve()
        assert caminho == ["system", "do", "do", "do", "error"]
        final = concretiza(S, caminho)[-2]
        assert final["c1"] is True and final["c2"] is True

    def test_invariantes(self):
        S = self.cfa("4.")
        _, inv = PDR(S, max_N=30, max_passos=5000).resolve()
        c1, c2, _ = S.X
        assert self.unsat(inv["do"], c1, c2)                          # exclusão mútua
        S = self.cfa("6.")
        _, inv = PDR(S, max_N=30, max_passos=5000).resolve()
        k, p = S.X
        assert self.unsat(inv["do"], z3.Xor(p, z3.Extract(0, 0, k) == 1))
        S = self.cfa("1.")
        _, inv = PDR(S, max_N=30, max_passos=5000).resolve()
        assert self.unsat(inv["do"], z3.UGT(S.X[0], 10))

    def test_levantamento_ignora_os_dados(self):
        # no exemplo 7 o ramo para `error` só olha para j: o predecessor levantado não fala de d
        S = self.cfa("7.")
        tau = S.ramos[("do", "error")]
        s = z3.Solver()
        s.add(tau)
        assert s.check() == z3.sat
        assert S.texto(levanta(S, tau, s.model())) == "j[0] ∧ j[1]"
        assert len(cubo_do_modelo(S, s.model())) == 5

    def test_as_otimizacoes_nao_mudam_a_resposta(self):
        # espaço de estados finito: as quatro combinações decidem, só o custo é diferente
        for prefixo in self.ESPERADO:
            linhas = compara(self.cfa(prefixo))
            assert len(linhas) == 4
            assert {l["resultado"] for l in linhas} == {self.ESPERADO[prefixo]}, prefixo

    def test_e_modelo_rejeita(self):
        S = self.cfa("1.")
        assert not e_modelo(S, {l: z3.BoolVal(True) for l in S.locais})
        errado = {l: z3.BoolVal(l == "system") for l in S.locais}     # P_do = False não admite x = 0
        assert not e_modelo(S, errado)

    def test_spacer(self):
        S = self.cfa("4.")
        r, inv = spacer(S)
        assert r == "sat" and e_modelo(S, inv)
        assert spacer(self.cfa("5.")) == ("unsat", None)
        assert spacer(self.cfa("2.")) == ("unsat", None)


if __name__ == "__main__":
    app.run()
