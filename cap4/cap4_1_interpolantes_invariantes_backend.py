"""Backend de `cap4_1_interpolantes_invariantes`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap4_1_interpolantes_invariantes_frontend.py`.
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
    """Conjunto das constantes não interpretadas (variáveis livres) de uma fórmula Z3."""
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
def sem_quantificadores(f, timeout=10_000):
    """Elimina os quantificadores de f (táticas qe2/qe), simplificando o resultado."""
    if not tem_quantificadores(f):
        return z3.simplify(f)       # atenção: a tática qe2 devolve [] (True!) para fórmulas sem quantificadores
    g = z3.Goal()
    g.add(f)
    t = z3.TryFor(z3.OrElse(z3.Then("qe2", "ctx-solver-simplify"),
                            z3.Then("qe", "ctx-solver-simplify")), timeout)
    return z3.simplify(z3.Or([z3.And(*sg) for sg in t(g)]))


@app.function
def existe(vs, f):
    """∃ vs · f, já sem quantificadores."""
    return sem_quantificadores(z3.Exists(list(vs), f)) if vs else z3.simplify(f)


@app.function
def unsat(*fs, timeout=10_000):
    s = z3.Solver()
    s.set("timeout", timeout)
    s.add(*fs)
    r = s.check()
    if r == z3.unknown:
        raise RuntimeError("o solver respondeu 'unknown'")
    return r == z3.unsat


@app.function
def itp_forte(A, B):
    comuns = free_vars(A) & free_vars(B)
    return existe(free_vars(A) - comuns, A)


@app.function
def itp_fraco(A, B):
    comuns = free_vars(A) & free_vars(B)
    return z3.simplify(z3.Not(existe(free_vars(B) - comuns, B)))


@app.function
def itp_spacer(A, B, timeout=10_000):
    """Interpolação binária por redução a CHC (Exemplo C da 3ª parte)."""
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
    C = s.model().eval(C)
    # o modelo pode trazer quantificadores (∃k · …); elimina-se para simplificar os testes seguintes
    return sem_quantificadores(C) if "Exists" in str(C) or "ForAll" in str(C) else C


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
    return z3.simplify(C)


@app.function
def verifica_itp(A, B, C):
    """Verifica as três condições definidoras de interpolante."""
    return {
        "só variáveis comuns": free_vars(C) <= (free_vars(A) & free_vars(B)),
        "A → C": unsat(A, z3.Not(C)),
        "C ∧ B unsat": unsat(C, B),
    }


@app.class_definition
class SFOTS:
    def __init__(self, X, I, T, E):
        self.X, self.I, self.T, self.E = X, I, T, E
        self._c = {}

    def clone(self, p, i):
        if (p, i) not in self._c:
            self._c[(p, i)] = {v: z3.Const(f"{p}{i}.{v}", s) for v, s in self.X.items()}
        return self._c[(p, i)]

    def R(self, n):
        X = [self.clone("X", i) for i in range(n + 1)]
        return z3.And([self.I(X[0])] + [self.T(X[i], X[i + 1]) for i in range(n)])

    def U(self, m):
        Y = [self.clone("Y", j) for j in range(m + 1)]
        return z3.And([self.E(Y[0])] + [self.T(Y[j + 1], Y[j]) for j in range(m)])


@app.function
def subst(f, de, para):
    return z3.substitute(f, *[(de[v], para[v]) for v in de])


@app.function
def iguais(s, t):
    return z3.And([s[v] == t[v] for v in s])


@app.class_definition
class TestInterpolantes:
    """Testes pytest: `pytest cap4_1_interpolantes_invariantes_backend.py`."""

    @staticmethod
    def par():
        x, y, z = z3.Ints("x y z")
        return z3.And(x > 0, y == x + 1), z3.And(y < 0, z == y), y      # A, B, variável comum

    def test_free_vars_e_quantificadores(self):
        A, B, y = self.par()
        assert {str(v) for v in free_vars(A)} == {"x", "y"}
        assert {str(v) for v in free_vars(A) & free_vars(B)} == {"y"}
        x = z3.Int("x")
        assert tem_quantificadores(z3.Exists([x], A)) and not tem_quantificadores(A)
        assert {str(v) for v in free_vars(z3.Exists([x], A))} == {"y"}

    def test_eliminacao_de_quantificadores(self):
        A, _, y = self.par()
        x = z3.Int("x")
        f = sem_quantificadores(z3.Exists([x], A))
        assert not tem_quantificadores(f) and unsat(f != (y > 1))
        assert unsat(existe([x], A) != (y > 1))
        assert unsat(existe([], A) != A)

    def test_unsat(self):
        x = z3.Int("x")
        assert unsat(x > 0, x < 0) and not unsat(x > 0)

    def test_os_tres_interpolantes(self):
        A, B, y = self.par()
        forte, fraco, spacer = itp_forte(A, B), itp_fraco(A, B), itp_spacer(A, B)
        for C in (forte, fraco, spacer):
            assert all(verifica_itp(A, B, C).values())
        assert unsat(forte != (y > 1)) and unsat(fraco != (y >= 0))
        assert unsat(forte, z3.Not(spacer)) and unsat(spacer, z3.Not(fraco))   # forte → C → fraco

    def test_verifica_itp_rejeita(self):
        A, B, y = self.par()
        r = verifica_itp(A, B, y > 5)
        assert r["só variáveis comuns"] and not r["A → C"] and r["C ∧ B unsat"]

    def test_sfots(self):
        INT = z3.IntSort()
        sf = SFOTS({"x": INT}, lambda s: s["x"] == 0, lambda s, t: t["x"] == s["x"] + 2, lambda s: s["x"] == 7)
        X2, Y0, Y1 = sf.clone("X", 2), sf.clone("Y", 0), sf.clone("Y", 1)
        assert sf.clone("X", 2) is X2 and str(X2["x"]) == "X2.x"
        assert unsat(sf.R(2), X2["x"] != 4)
        assert unsat(sf.U(1), Y1["x"] != 5)
        assert unsat(sf.R(2), iguais(X2, Y0), sf.U(0))
        assert unsat(subst(X2["x"] > 0, X2, Y0) != (Y0["x"] > 0))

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


if __name__ == "__main__":
    app.run()
