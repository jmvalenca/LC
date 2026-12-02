# Capítulo 2 — Programação com Restrições · Capítulo 2a — Programação Cónica

Notebooks [marimo](https://marimo.io) com os exemplos dos Capítulos 2 e 2a.

### Capítulo 2 — Programação com Restrições
- `cap2_alocacao_operadores.py` — secção «Alocação de Operadores a Máquinas»: o exemplo do capítulo com OR-Tools (`SCIP` para IP/MIP, `GLOP` para a relaxação LP)
- `cap2_max_cut.py` — secção «Corte máximo (*max-cut*)»: modelo CP em CP-SAT e relaxação SDP (primal e dual, resolvidas com CVXPY/Clarabel)
- `cap2_tsp.py` — secção «Problema do Caixeiro Viajante»: CP-SAT com geração preguiçosa de restrições de eliminação de subcircuitos
- `cap2_dip.py` — secção «Programação Inteira Disjuntiva (DIP)»: a formulação de Balas em CP-SAT
- `cap2_k_centros.py` — secção «Problemas do $k$-centros num espaço de vetores de *bits*» (1.ª e 2.ª abordagens) em CP-SAT

### Capítulo 2a — Programação Cónica
- `cap2a_portfolio_clarabel.py` — secção «Problema do “portfolio” em KKT»: corre os dois exemplos Clarabel do texto e compara-os com uma resolução de referência em CVXPY
- `cap2a_risk_parity.py` — secção «Problema do portfolio com partilha de risco (“risk parity portfolio”)»: verificação do RPP em CVXPY

Dependências: `marimo`, `numpy`, `ortools` (alocação, max-cut, TSP, DIP, $k$-centros),
`cvxpy` e `clarabel` (max-cut e Cap. 2a), `matplotlib` (TSP).

Para abrir um notebook:

```bash
pip install marimo numpy matplotlib ortools cvxpy clarabel
marimo edit cap2/cap2_tsp.py
```
