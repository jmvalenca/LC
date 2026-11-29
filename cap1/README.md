# Capítulo 1 — Terminologia e introdução

- `cap1a_mip.py` — Cap. 1a: um *solver* MIP a partir do zero (variáveis inteiras e reais em $[0,1]$):
  LP pelo método dos pontos interiores (Mehrotra), purificação até um vértice, branch-and-bound,
  plano de corte com cortes de Gomory (inteiros mistos) e *cut-and-branch*; inclui o contra-exemplo
  da regra de corte antiga do texto e uma validação contra o `scipy.optimize.milp` (HiGHS).

Dependências: `marimo`, `numpy`, `matplotlib`; `scipy` é opcional (só para a validação).
