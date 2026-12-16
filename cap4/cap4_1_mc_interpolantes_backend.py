"""Backend de `cap4_1_mc_interpolantes`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap4_1_mc_interpolantes_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import os
    import shutil
    import subprocess
    import pytest
    import z3


@app.function
def free_vars(fml):
    seen, vs = set(), set()

    def fv(f):
        if f in seen:
            return
        seen.add(f)
        if z3.is_app(f):
            if f.num_args() == 0 and f.decl().kind() == z3.Z3_OP_UNINTERPRETED:
                vs.add(f)
            for ch in f.children():
                fv(ch)
        elif z3.is_quantifier(f):
            fv(f.body())

    fv(fml)
    return vs


@app.function
def tem_quantificadores(f):
    if z3.is_quantifier(f):
        return True
    return z3.is_app(f) and any(tem_quantificadores(ch) for ch in f.children())


@app.function
def simplifica(f, timeout=10_000):
    """Elimina quantificadores (se houver) e simplifica no contexto."""
    if not tem_quantificadores(f):
        return z3.simplify(f)       # atenção: a tática qe2 devolve [] (True!) para fórmulas sem quantificadores
    g = z3.Goal()
    g.add(f)
    t = z3.TryFor(z3.OrElse(z3.Then("qe2", "ctx-solver-simplify"),
                            z3.Then("qe", "ctx-solver-simplify"),
                            z3.Tactic("skip")), timeout)
    return z3.simplify(z3.Or([z3.And(*sg) for sg in t(g)]))


@app.function
def itp_forte(A, B):
    priv = free_vars(A) - free_vars(B)
    return simplifica(z3.Exists(list(priv), A)) if priv else simplifica(A)


@app.function
def itp_fraco(A, B):
    priv = free_vars(B) - free_vars(A)
    return simplifica(z3.Not(z3.Exists(list(priv), B) if priv else B))


@app.function
def itp_spacer(A, B, timeout=10_000):
    As, Bs = free_vars(A), free_vars(B)
    comuns = sorted(As & Bs, key=str)
    Itp = z3.Function("Itp", *([v.sort() for v in comuns] + [z3.BoolSort()]))
    C = Itp(*comuns)
    s = z3.SolverFor("HORN")
    s.set("timeout", timeout)
    s.add(z3.ForAll(list(As), z3.Implies(A, C)),
          z3.ForAll(list(Bs), z3.Implies(z3.And(C, B), z3.BoolVal(False))))
    r = s.check()
    if r != z3.sat:
        raise RuntimeError(f"o Spacer respondeu {r}")
    return simplifica(s.model().eval(C))


@app.function
def executavel_mathsat():
    """Caminho do executável `mathsat` nesta máquina, ou None se não existir.
    Procura primeiro o ficheiro indicado na variável de ambiente MATHSAT e depois um `mathsat` na PATH.
    Basta o executável distribuído em https://mathsat.fbk.eu: não é preciso o PySMT nem `pysmt-install`."""
    caminho = os.environ.get("MATHSAT")
    if caminho and os.path.isfile(caminho) and os.access(caminho, os.X_OK):
        return caminho
    return shutil.which("mathsat")


@app.function
def mathsat_disponivel():
    """Esta máquina tem o executável do MathSAT?"""
    return executavel_mathsat() is not None


@app.function
def pergunta_mathsat(A, B, timeout=20):
    """Pede ao executável do MathSAT um interpolante de Craig de (A, B), num diálogo SMT-LIB 2.

    O MathSAT estende a SMT-LIB com a opção `:produce-interpolants`, a anotação `:interpolation-group` em cada
    `assert` e o comando `get-interpolant`, cujo argumento são os grupos que formam a parte A.
    Devolve ("unsat", C) com o interpolante C como fórmula Z3, ("sat", None) se A ∧ B é satisfazível, ou
    ("erro", mensagem) se o executável não existe ou não respondeu como esperado."""
    exe = executavel_mathsat()
    if exe is None:
        return "erro", "o executável do MathSAT não foi encontrado (variável MATHSAT ou PATH)"
    # as declarações (constantes, funções, sorts) são as que o próprio Z3 escreve para A e B
    s = z3.Solver()
    s.add(A, B)
    decls = "\n".join(l for l in s.to_smt2().splitlines() if l.startswith("(declare-"))
    guiao = "\n".join([
        "(set-option :produce-interpolants true)",
        decls,
        f"(assert (! {A.sexpr()} :interpolation-group gA))",
        f"(assert (! {B.sexpr()} :interpolation-group gB))",
        "(check-sat)",
        "(get-interpolant (gA))",
        "(exit)", ""])
    try:
        r = subprocess.run([exe, "-input=smt2"], input=guiao, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as e:
        return "erro", f"não foi possível correr o MathSAT: {e}"
    saida = r.stdout.strip()
    if saida.startswith("sat"):
        return "sat", None
    corpo = saida[len("unsat"):].strip() if saida.startswith("unsat") else ""
    if not corpo or corpo.startswith("(error"):
        return "erro", f"resposta inesperada do MathSAT: {(saida or r.stderr.strip())[:200]}"
    try:                                # o interpolante vem como termo SMT-LIB: o Z3 lê-o com as mesmas declarações
        fs = z3.parse_smt2_string(decls + f"\n(assert {corpo})")
    except z3.Z3Exception as e:
        return "erro", f"o Z3 não conseguiu ler o interpolante do MathSAT: {e}"
    return "unsat", (fs[0] if len(fs) == 1 else z3.And(list(fs)))


@app.function
def itp_mathsat(A, B):
    """Interpolante de Craig calculado pelo MathSAT, que o extrai da prova por refutação de A ∧ B.
    É a alternativa ao cálculo via CHC's de `itp_spacer`; só funciona se `mathsat_disponivel()`."""
    r, C = pergunta_mathsat(A, B)
    if r == "sat":
        raise RuntimeError("A ∧ B é satisfazível: não existe interpolante")
    if r != "unsat":
        raise RuntimeError(C)
    return simplifica(C)


@app.function
def interpolantes():
    """Os métodos de interpolação, por nome: os três de sempre e, se a máquina o tiver, o MathSAT."""
    metodos = {"mais forte (∃ de A)": itp_forte, "mais fraco (¬∃ de B)": itp_fraco, "Spacer (CHC)": itp_spacer}
    if mathsat_disponivel():
        metodos["MathSAT (refutação)"] = itp_mathsat
    return metodos


@app.function
def unsat(*fs, timeout=10_000):
    s = z3.Solver()
    s.set("timeout", timeout)
    s.add(*fs)
    r = s.check()
    if r == z3.unknown:
        raise RuntimeError("o solver respondeu 'unknown'")
    return r == z3.unsat


@app.class_definition
class SFOTS:
    def __init__(self, X, I, T, E):
        self.X, self.I, self.T, self.E = X, I, T, E
        self._c = {}
        self.base = {v: z3.Const(v, s) for v, s in X.items()}

    def clone(self, p, i):
        """next determinístico: X_i (p = 'X') ou Y_i (p = 'Y')."""
        if (p, i) not in self._c:
            self._c[(p, i)] = {v: z3.Const(f"{p}{i}.{v}", s) for v, s in self.X.items()}
        return self._c[(p, i)]

    def em(self, f, st):
        """Instancia um predicado escrito nas variáveis base no estado st."""
        return z3.substitute(f, *[(self.base[v], st[v]) for v in self.X])

    def para_base(self, f, st):
        return z3.substitute(f, *[(st[v], self.base[v]) for v in self.X])


@app.function
def iguais(s, t):
    return z3.And([s[v] == t[v] for v in s])


@app.function
def sistemas():
    """Os SFOTS de exemplo: dicionário nome -> construtor (cada chamada cria um sistema novo)."""
    INT, BOOL = z3.IntSort(), z3.BoolSort()

    def _T_A(s, t):
        x, on, x_, on_ = s["x"], s["on"], t["x"], t["on"]
        return z3.Or(z3.And(on, x > 0, x_ == x - 1, on_ == on),
                     z3.And(on, x == 0, x_ == x, on_ == z3.Not(on)))

    def _T_euc(s, t):
        a, b, c, a_, b_, c_ = s["a"], s["b"], s["c"], t["a"], t["b"], t["c"]
        return z3.Or(z3.And(a == b, c == 0, a_ == a, b_ == b, c_ == 1),
                     z3.And(a > b, c == 0, a_ + b == a, b_ == b, c_ == 0),
                     z3.And(a < b, c == 0, b_ + a == b, a_ == a, c_ == 0),
                     z3.And(c == 1, c_ == 1, a_ == a, b_ == b))

    def _euc(E):
        return lambda: SFOTS({"a": INT, "b": INT, "c": INT},
                             lambda s: z3.And(s["a"] > 0, s["b"] > 0, s["c"] == 0), _T_euc, E)

    def _T_rel(s, t):
        # relógio de 12 horas: h ← h + 1 (mod 12) ; o alarme a liga-se às 7h
        h, a, h_, a_ = s["h"], s["a"], t["h"], t["a"]
        return z3.And(h_ == z3.If(h == 11, 0, h + 1), a_ == z3.Or(a, h_ == 7))

    return {
        "Exemplo A: contador com on/off (seguro)": lambda: SFOTS(
            {"x": INT, "on": BOOL}, lambda s: z3.And(s["x"] > 0, s["on"]), _T_A,
            lambda s: z3.And(s["x"] != 0, z3.Not(s["on"]))),
        "Euclides, E: a ≤ 0 ∨ b ≤ 0 (seguro)": _euc(lambda s: z3.Or(s["a"] <= 0, s["b"] <= 0)),
        "Euclides, E: c = 1 ∧ a ≠ b (seguro)": _euc(lambda s: z3.And(s["c"] == 1, s["a"] != s["b"])),
        "Euclides, E: c = 1 ∧ a > 2 (inseguro)": _euc(lambda s: z3.And(s["c"] == 1, s["a"] > 2)),
        "Relógio com alarme, E: a ∧ h < 7 ∧ h > 0 (inseguro)": lambda: SFOTS(
            {"h": INT, "a": BOOL}, lambda s: z3.And(s["h"] == 0, z3.Not(s["a"])), _T_rel,
            lambda s: z3.And(s["a"], s["h"] < 7, s["h"] > 0)),
        "Relógio com alarme, E: h > 11 ∨ h < 0 (seguro)": lambda: SFOTS(
            {"h": INT, "a": BOOL}, lambda s: z3.And(s["h"] == 0, z3.Not(s["a"])), _T_rel,
            lambda s: z3.Or(s["h"] > 11, s["h"] < 0)),
        "Saltos +3/−2, E: x = 7 (inseguro)": lambda: SFOTS(
            {"x": INT}, lambda s: s["x"] == 0, lambda s, t: z3.Or(t["x"] == s["x"] + 3, t["x"] == s["x"] - 2),
            lambda s: s["x"] == 7),
        "Contador par x ← x + 2, E: x = 7 (seguro, mas…)": lambda: SFOTS(
            {"x": INT}, lambda s: s["x"] == 0, lambda s, t: t["x"] == s["x"] + 2, lambda s: s["x"] == 7),
    }


@app.function
def model_check(sf, interpolante, estrategia="alternada", max_iter=10, max_maj=8):
    """Devolve (veredicto, certificado, registo). certificado = (S, n, m) se safe; (n, m) se unsafe."""
    X = lambda i: sf.clone("X", i)
    Y = lambda j: sf.clone("Y", j)
    reg = []

    def nota(n, m, passo, texto):
        reg.append((n, m, passo, texto))

    def itp(A, B, topo):
        return sf.para_base(interpolante(A, B), topo)

    if not unsat(sf.I(sf.base), sf.E(sf.base)):
        nota(0, 0, "0", "I ∧ E é sat: trivialmente inseguro")
        return "unsafe", (0, 0), reg
    n = m = 0
    Rn, Um = sf.I(X(0)), sf.E(Y(0))
    for it in range(max_iter):
        # passo 2
        A = z3.And(Rn, iguais(X(n), Y(m)))
        if not unsat(A, Um):
            nota(n, m, "2", f"Q_{{{n},{m}}} é sat: traço de I a E com {n + m} transições")
            return "unsafe", (n, m), reg
        # passo 3
        C = itp(A, Um, Y(m))
        nota(n, m, "3", f"C = {C}")
        # passo 4
        if unsat(sf.em(C, X(n)), sf.T(X(n), X(n + 1)), z3.Not(sf.em(C, X(n + 1)))):
            nota(n, m, "4", "C é invariante de T")
            return "safe", (C, n, m), reg
        nota(n, m, "4", "C não é invariante")
        # passo 5: rotina do majorante
        S = C
        for k in range(max_maj):
            A5 = z3.And(sf.em(S, X(n)), sf.T(X(n), Y(m)))
            if not unsat(A5, Um):
                nota(n, m, f"5({k})", "S ∧ T ∧ U_m é sat: o majorante falha")
                break
            Cs = itp(A5, Um, Y(m))
            if unsat(Cs, z3.Not(S)):
                nota(n, m, f"5({k})", f"C* → S: S é invariante; S = {S}")
                return "safe", (S, n, m), reg
            S = z3.simplify(z3.Or(S, Cs))
            nota(n, m, f"5({k})", f"S ← S ∨ C*,  C* = {Cs}")
        else:
            nota(n, m, "5", "limite de iterações do majorante")
        # passo 6
        if estrategia == "só n" or (estrategia == "alternada" and it % 2 == 0):
            Rn = z3.And(Rn, sf.T(X(n), X(n + 1)))
            n += 1
        else:
            Um = z3.And(Um, sf.T(Y(m + 1), Y(m)))
            m += 1
    return "unknown", (n, m), reg


@app.class_definition
class TestModelCheckingInterpolantes:
    """Testes pytest: `pytest cap4_1_mc_interpolantes_backend.py`."""

    def test_registos(self):
        assert len(sistemas()) == 8 and all(isinstance(mk(), SFOTS) for mk in sistemas().values())
        metodos = list(interpolantes().values())
        assert metodos[:3] == [itp_forte, itp_fraco, itp_spacer]
        assert metodos[3:] == ([itp_mathsat] if mathsat_disponivel() else [])

    def test_interpolantes(self):
        x, y, z = z3.Ints("x y z")
        A, B = z3.And(x > 0, y == x + 1), z3.And(y < 0, z == y)
        for itp in interpolantes().values():
            C = itp(A, B)
            assert {str(v) for v in free_vars(C)} <= {"y"}
            assert unsat(A, z3.Not(C)) and unsat(C, B)
        assert unsat(itp_forte(A, B) != (y > 1)) and unsat(itp_fraco(A, B) != (y >= 0))
        assert not tem_quantificadores(simplifica(z3.Exists([x], A)))

    def test_em_e_para_base(self):
        sf = sistemas()["Saltos +3/−2, E: x = 7 (inseguro)"]()
        X1 = sf.clone("X", 1)
        f = sf.base["x"] > 3
        assert str(X1["x"]) == "X1.x" and unsat(sf.em(f, X1) != (X1["x"] > 3))
        assert unsat(sf.para_base(sf.em(f, X1), X1) != f)

    def test_sistemas_inseguros(self):
        casos = {"Euclides, E: c = 1 ∧ a > 2 (inseguro)": 1, "Saltos +3/−2, E: x = 7 (inseguro)": 4}
        for nome, passos in casos.items():
            veredicto, (n, m), registo = model_check(sistemas()[nome](), itp_fraco)
            assert veredicto == "unsafe" and n + m == passos     # o traço mais curto de I a E
            assert registo[-1][2] == "2"

    def test_trivialmente_inseguro(self):
        sf = SFOTS({"x": z3.IntSort()}, lambda s: s["x"] == 0, lambda s, t: t["x"] == s["x"], lambda s: s["x"] == 0)
        assert model_check(sf, itp_forte)[:2] == ("unsafe", (0, 0))

    def test_sistema_seguro(self):
        sf = sistemas()["Euclides, E: a ≤ 0 ∨ b ≤ 0 (seguro)"]()
        veredicto, (C, n, m), _ = model_check(sf, itp_fraco)
        assert veredicto == "safe" and (n, m) == (0, 0)
        # o certificado é um invariante que separa I de E
        s, t = sf.clone("X", 0), sf.clone("X", 1)
        assert unsat(sf.I(s), z3.Not(sf.em(C, s)))
        assert unsat(sf.em(C, s), sf.T(s, t), z3.Not(sf.em(C, t)))
        assert unsat(sf.em(C, s), sf.E(s))

    def test_nunca_declara_inseguro_um_sistema_seguro(self):
        sf = sistemas()["Exemplo A: contador com on/off (seguro)"]()
        assert model_check(sf, itp_forte, max_iter=4)[0] in ("safe", "unknown")

    @staticmethod
    def mathsat_simulado(pasta, resposta):
        """Um executável que ignora o guião e responde `resposta`: testa o diálogo sem o MathSAT instalado."""
        exe = pasta / "mathsat-simulado"
        exe.write_text("#!/bin/sh\ncat > /dev/null\ncat <<'FIM'\n" + resposta + "\nFIM\n")
        exe.chmod(0o755)
        return str(exe)

    def test_deteta_o_executavel(self, monkeypatch, tmp_path):
        if os.name != "posix":
            pytest.skip("o executável simulado é um script de shell")
        exe = self.mathsat_simulado(tmp_path, "unsat")
        monkeypatch.setenv("MATHSAT", exe)
        assert executavel_mathsat() == exe and mathsat_disponivel()
        monkeypatch.setenv("MATHSAT", str(tmp_path / "nao-existe"))
        monkeypatch.setenv("PATH", str(tmp_path))
        assert executavel_mathsat() is None and not mathsat_disponivel()
        assert pergunta_mathsat(z3.Int("x") > 0, z3.Int("x") < 0)[0] == "erro"

    def test_dialogo_com_executavel_simulado(self, monkeypatch, tmp_path):
        if os.name != "posix":
            pytest.skip("o executável simulado é um script de shell")
        x, y, z = z3.Ints("x y z")
        A, B = z3.And(x > 0, y == x + 1), z3.And(y < 0, z == y)
        monkeypatch.setenv("MATHSAT", self.mathsat_simulado(tmp_path, "unsat\n(let ((.def_1 (<= y 1))) (not .def_1))"))
        r, C = pergunta_mathsat(A, B)
        s = z3.Solver()
        s.add(C != (y > 1))                            # o interpolante lido é ¬(y ≤ 1)
        assert r == "unsat" and s.check() == z3.unsat
        monkeypatch.setenv("MATHSAT", self.mathsat_simulado(tmp_path, "sat"))
        assert pergunta_mathsat(A, B) == ("sat", None)
        monkeypatch.setenv("MATHSAT", self.mathsat_simulado(tmp_path, '(error "opção desconhecida")'))
        assert pergunta_mathsat(A, B)[0] == "erro"

    def test_mathsat(self):
        x, y, z = z3.Ints("x y z")
        A, B = z3.And(x > 0, y == x + 1), z3.And(y < 0, z == y)
        if not mathsat_disponivel():
            with pytest.raises(RuntimeError):          # sem MathSAT a opção recusa-se, não devolve lixo
                itp_mathsat(A, B)
            return
        C = itp_mathsat(A, B)
        assert {str(v) for v in free_vars(C)} <= {"y"}
        assert unsat(A, z3.Not(C)) and unsat(C, B)
        with pytest.raises(RuntimeError):              # A ∧ B satisfazível: não há interpolante
            itp_mathsat(x > 0, x < 5)

    def test_model_checking_com_mathsat(self):
        if not mathsat_disponivel():
            pytest.skip("o MathSAT não está instalado")
        sf = sistemas()["Saltos +3/−2, E: x = 7 (inseguro)"]()
        veredicto, (n, m), _ = model_check(sf, itp_mathsat)
        assert veredicto == "unsafe" and n + m == 4
        sf = sistemas()["Euclides, E: a ≤ 0 ∨ b ≤ 0 (seguro)"]()
        assert model_check(sf, itp_mathsat, max_iter=4)[0] in ("safe", "unknown")


if __name__ == "__main__":
    app.run()
