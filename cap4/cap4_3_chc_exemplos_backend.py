"""Backend de `cap4_3_chc_exemplos`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap4_3_chc_exemplos_frontend.py`.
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
def aplicacoes(f):
    """Aplicações de variáveis de predicado (funções não interpretadas → Bool com argumentos) em f."""
    out, vistos = [], set()

    def go(g):
        if g in vistos:
            return
        vistos.add(g)
        if z3.is_app(g):
            d = g.decl()
            if d.kind() == z3.Z3_OP_UNINTERPRETED and d.arity() > 0 and z3.is_bool(g):
                out.append(g)
            for c in g.children():
                go(c)
        elif z3.is_quantifier(g):
            go(g.body())

    go(f)
    return out


@app.function
def classifica(chc):
    """Devolve (n, tipo, linear) para ∀υ·(corpo → cabeça)."""
    corpo_cabeca = chc.body() if z3.is_quantifier(chc) else chc
    if not z3.is_implies(corpo_cabeca):
        return None
    corpo, cabeca = corpo_cabeca.arg(0), corpo_cabeca.arg(1)
    n = len(aplicacoes(corpo))
    objetivo = z3.is_false(cabeca)
    tipo = "objetivo" if objetivo else ("facto" if n == 0 else "regra")
    return n, tipo, n <= 1


@app.function
def tabela_chcs(chcs, nomes):
    linhas = []
    for nome, c in zip(nomes, chcs):
        r = classifica(c)
        linhas.append(f"| `{nome}` | {r[0]} | {r[1]} | {'sim' if r[2] else 'não'} |" if r else f"| `{nome}` | ? | | |")
    return "| cláusula | $n$ | tipo | linear |\n|---|---|---|---|\n" + "\n".join(linhas)


@app.function
def valida(f, timeout=10_000):
    s = z3.Solver()
    s.set("timeout", timeout)
    s.add(z3.Not(f))
    return s.check() == z3.unsat


@app.function
def invariante(phi, b, T, post, xs, xs_, init_errada=False):
    """Procura um invariante para: assume phi; while b do S od; assert post."""
    Inv = z3.Function("inv", *[v.sort() for v in xs], z3.BoolSort())
    pre, pos = Inv(*xs), Inv(*xs_)
    ini = z3.And(phi, b) if init_errada else phi
    chcs = [
        z3.ForAll(xs, z3.Implies(ini, pre)),                                     # inicialização
        z3.ForAll(xs + xs_, z3.Implies(z3.And(pre, b, T), pos)),                 # preservação
        z3.ForAll(xs, z3.Implies(z3.And(pre, z3.Not(b), z3.Not(post)), z3.BoolVal(False))),  # utilidade
    ]
    s = z3.SolverFor("HORN")
    s.add(chcs)
    r = s.check()
    return r, (s.model().eval(pre) if r == z3.sat else None), chcs


@app.function
def free_vars(fml):
    """Conjunto das constantes não interpretadas de uma fórmula."""
    seen, vs = set(), set()

    def fv(f):
        if f in seen:
            return
        seen.add(f)
        if z3.is_app(f):
            if f.num_args() == 0 and f.decl().kind() == z3.Z3_OP_UNINTERPRETED:
                vs.add(f)            # constante não interpretada: x, a, ...
            for ch in f.children():  # desce sempre, mesmo em f(x)
                fv(ch)
        elif z3.is_quantifier(f):
            fv(f.body())

    fv(fml)
    return vs


@app.function
def interpolate(A, B, timeout=10_000):
    """Interpolação de Craig binária por redução a CHC."""
    As, Bs = free_vars(A), free_vars(B)
    shared = sorted(As & Bs, key=str)
    Itp = z3.Function("Itp", *([v.sort() for v in shared] + [z3.BoolSort()]))
    C = Itp(*shared)
    chc0 = z3.ForAll(list(As), z3.Implies(A, C))
    chc1 = z3.ForAll(list(Bs), z3.Implies(z3.And(C, B), z3.BoolVal(False)))
    solver = z3.SolverFor("HORN")
    solver.set("timeout", timeout)
    solver.add(chc0, chc1)
    r = solver.check()
    return r, (solver.model().eval(C) if r == z3.sat else None)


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
def interpolate_mathsat(A, B):
    """Interpolação de Craig binária pelo MathSAT (extraída da refutação de A ∧ B), em alternativa a `interpolate`.

    Devolve um par com a mesma convenção de `interpolate`: (sat, C) se existe interpolante, (unsat, None) se
    A ∧ B é satisfazível e (unknown, None) se o MathSAT não está instalado ou não conseguiu responder."""
    r, C = pergunta_mathsat(A, B)
    if r == "unsat":
        return z3.sat, z3.simplify(C)
    return (z3.unsat, None) if r == "sat" else (z3.unknown, None)


@app.class_definition
class TestCHCExemplos:
    """Testes pytest: `pytest cap4_3_chc_exemplos_backend.py`."""

    @staticmethod
    def clausulas():
        x, y = z3.Ints("x y")
        P = z3.Function("P", z3.IntSort(), z3.BoolSort())
        return [
            z3.ForAll([x], z3.Implies(x == 0, P(x))),                           # facto
            z3.ForAll([x], z3.Implies(z3.And(P(x), x < 5), P(x + 1))),          # regra linear
            z3.ForAll([x, y], z3.Implies(z3.And(P(x), P(y)), P(x + y))),        # regra não linear
            z3.ForAll([x], z3.Implies(z3.And(P(x), x < 0), z3.BoolVal(False))),  # objetivo
        ]

    def test_aplicacoes(self):
        chcs = self.clausulas()
        assert [len(aplicacoes(c)) for c in chcs] == [1, 2, 3, 1]

    def test_classifica(self):
        chcs = self.clausulas()
        assert [classifica(c) for c in chcs] == [
            (0, "facto", True), (1, "regra", True), (2, "regra", False), (1, "objetivo", True)]
        assert classifica(z3.Int("x") > 0) is None

    def test_tabela(self):
        txt = tabela_chcs(self.clausulas(), ["f", "r1", "r2", "o"])
        assert txt.startswith("| cláusula | $n$ | tipo | linear |") and "| `r2` | 2 | regra | não |" in txt

    def test_valida(self):
        x = z3.Int("x")
        assert valida(z3.Implies(x > 1, x > 0)) and not valida(x > 0)

    def test_invariante_de_ciclo(self):
        x, x_ = z3.Ints("x x_")
        phi, b, T = x == 0, x < 10, x_ == x + 1
        r, inv, chcs = invariante(phi, b, T, x == 10, [x], [x_])
        assert r == z3.sat and len(chcs) == 3
        assert valida(z3.Implies(phi, inv))                                   # inicialização
        assert valida(z3.Implies(z3.And(inv, z3.Not(b)), x == 10))            # utilidade
        r, inv, _ = invariante(phi, b, T, x == 11, [x], [x_])
        assert r == z3.unsat and inv is None

    def test_interpolacao(self):
        x, y, z = z3.Ints("x y z")
        A, B = z3.And(x > 0, y == x + 1), z3.And(y < 0, z == y)
        r, C = interpolate(A, B)
        assert r == z3.sat
        assert {str(v) for v in free_vars(C)} <= {"y"}
        assert valida(z3.Implies(A, C)) and valida(z3.Not(z3.And(C, B)))
        r, C = interpolate(y > 0, y > 1)                                      # A ∧ B é sat
        assert r == z3.unsat and C is None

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

    def test_interpolacao_com_mathsat(self):
        x, y, z = z3.Ints("x y z")
        A, B = z3.And(x > 0, y == x + 1), z3.And(y < 0, z == y)
        r, C = interpolate_mathsat(A, B)
        if not mathsat_disponivel():
            assert (r, C) == (z3.unknown, None)        # sem MathSAT a alternativa não responde
            return
        assert r == z3.sat
        assert {str(v) for v in free_vars(C)} <= {"y"}
        assert valida(z3.Implies(A, C)) and valida(z3.Not(z3.And(C, B)))
        assert interpolate_mathsat(y > 0, y > 1) == (z3.unsat, None)


if __name__ == "__main__":
    app.run()
