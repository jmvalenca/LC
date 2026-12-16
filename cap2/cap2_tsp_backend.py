"""Backend de `cap2_tsp`: definições reutilizáveis (uma por célula) e testes pytest.

A interface está em `cap2_tsp_frontend.py`.
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import numpy as np
    from ortools.sat.python import cp_model


@app.function
def grafo_tsp(tipo, custos, n, rng):
    """Grafo do exemplo: devolve (nomes, pos, E, custo).
    `tipo` é "exemplo do capítulo" (com custos "unitários" ou aleatórios) ou um grafo euclidiano
    completo com n nodos aleatórios."""
    if tipo == "exemplo do capítulo":
        nomes = list("abcdef")
        pos = np.array([(0, 2), (1, 2), (2, 2), (1, 1), (0, 0), (2, 0)], float)
        a, b, c, d, e, f = range(6)
        # ramos 0..7 como na figura do capítulo
        E = [(a, b), (b, c), (c, f), (e, f), (a, e), (a, d), (b, d), (b, f)]
        if custos == "unitários":
            custo = [1] * len(E)
        else:
            custo = [int(x) for x in rng.integers(1, 10, len(E))]
    else:
        nomes = [str(k) for k in range(n)]
        pos = rng.random((n, 2)) * 100
        # grafo completo; custo = distância euclidiana arredondada
        E = [(u, v) for u in range(n) for v in range(u + 1, n)]
        custo = [int(round(np.linalg.norm(pos[u] - pos[v]))) for u, v in E]
    return nomes, pos, E, custo


@app.function
def delta(E, A):
    """Índices dos ramos com exatamente um extremo em A."""
    return [j for j, (u, v) in enumerate(E) if (u in A) != (v in A)]


@app.function
def componentes(n, E, ramos):
    """Componentes ligadas do subgrafo formado pelos ramos escolhidos."""
    adj = {v: [] for v in range(n)}
    for j in ramos:
        u, v = E[j]
        adj[u].append(v)
        adj[v].append(u)
    vistos, comps = set(), []
    for s in range(n):
        if s in vistos:
            continue
        pilha, comp = [s], set()
        while pilha:
            x = pilha.pop()
            if x in comp:
                continue
            comp.add(x)
            pilha.extend(adj[x])
        vistos |= comp
        comps.append(comp)
    return comps


@app.function
def tsp_preguicoso(n, E, custo, max_iter=200):
    """Geração preguiçosa de cortes: devolve (ramos do ciclo, custo, histórico, estado)."""
    m = len(E)
    cortes = []          # conjuntos A cujas restrições de corte já foram acrescentadas
    historico = []       # (iteração, custo, nº de subciclos)
    for it in range(1, max_iter + 1):
        mdl = cp_model.CpModel()
        H = [mdl.NewBoolVar(f"H{j}") for j in range(m)]
        for a in range(n):
            mdl.Add(sum(H[j] for j in delta(E, {a})) == 2)
        for A in cortes:
            mdl.Add(sum(H[j] for j in delta(E, A)) >= 2)
        mdl.Minimize(sum(c * h for c, h in zip(custo, H)))
        s = cp_model.CpSolver()
        s.parameters.max_time_in_seconds = 30
        st = s.Solve(mdl)
        if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            return None, None, historico, s.StatusName(st)
        ramos = [j for j in range(m) if s.Value(H[j])]
        comps = componentes(n, E, ramos)
        historico.append((it, int(s.ObjectiveValue()), len(comps)))
        if len(comps) == 1:
            return ramos, int(s.ObjectiveValue()), historico, s.StatusName(st)
        cortes.extend(comps)
    return None, None, historico, "limite de iterações"


@app.function
def tsp_circuit(E, custo):
    """Verificação com a restrição global AddCircuit (arcos nos dois sentidos)."""
    m = len(E)
    mdl = cp_model.CpModel()
    H = [mdl.NewBoolVar(f"H{j}") for j in range(m)]
    arcos = []
    for j, (u, v) in enumerate(E):
        uv, vu = mdl.NewBoolVar(""), mdl.NewBoolVar("")
        arcos += [(u, v, uv), (v, u, vu)]
        mdl.Add(uv + vu == H[j])
    mdl.AddCircuit(arcos)
    mdl.Minimize(sum(c * h for c, h in zip(custo, H)))
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = 30
    st = s.Solve(mdl)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None, s.StatusName(st)
    return int(s.ObjectiveValue()), s.StatusName(st)


@app.class_definition
class TestTSP:
    """Testes pytest: `pytest cap2_tsp_backend.py`."""

    @staticmethod
    def exemplo():
        return grafo_tsp("exemplo do capítulo", "unitários", 0, np.random.default_rng(1))

    def test_grafo(self):
        nomes, pos, E, custo = self.exemplo()
        assert nomes == list("abcdef") and len(E) == 8 and custo == [1] * 8
        nomes, pos, E, custo = grafo_tsp("euclidiano aleatório", "", 7, np.random.default_rng(1))
        assert len(nomes) == 7 and pos.shape == (7, 2) and len(E) == len(custo) == 21

    def test_delta_e_componentes(self):
        _, _, E, _ = self.exemplo()
        assert delta(E, {0}) == [0, 4, 5]
        assert delta(E, set(range(6))) == []
        assert len(componentes(6, E, [])) == 6
        assert len(componentes(6, E, [0])) == 5
        assert componentes(6, E, range(8)) == [set(range(6))]

    def test_ciclo_hamiltoniano_do_exemplo(self):
        nomes, _, E, custo = self.exemplo()
        ramos, valor, historico, estado = tsp_preguicoso(len(nomes), E, custo)
        # d, c e e têm grau 2: o ciclo é a-d-b-c-f-e-a
        assert sorted(ramos) == [1, 2, 3, 4, 5, 6] and valor == 6
        assert historico[-1][2] == 1
        assert tsp_circuit(E, custo)[0] == 6

    def test_preguicoso_coincide_com_circuit(self):
        nomes, _, E, custo = grafo_tsp("euclidiano aleatório", "", 8, np.random.default_rng(3))
        ramos, valor, _, _ = tsp_preguicoso(len(nomes), E, custo)
        assert len(ramos) == 8 and len(componentes(8, E, ramos)) == 1
        assert valor == tsp_circuit(E, custo)[0]

    def test_sem_ciclo_hamiltoniano(self):
        # um caminho 0-1-2 não tem ciclo Hamiltoniano
        ramos, valor, _, _ = tsp_preguicoso(3, [(0, 1), (1, 2)], [1, 1])
        assert ramos is None and valor is None


if __name__ == "__main__":
    app.run()
