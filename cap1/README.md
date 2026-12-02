# Capítulo 1a — Terminologia, Decidibilidade, Satisfabilidade e Realização

O Capítulo 1 (*Breve Revisão da Lógica*) não tem notebooks; o material desta pasta acompanha o Capítulo 1a.

- `cap1a_mip.py` — secções «Problemas de Programação», «Algoritmos para a Programação Inteira Binária»,
  «Algoritmo *branch-and-bound*» e «Algoritmo do plano de corte»: um *solver* MIP a partir do zero
  (variáveis inteiras e reais em $[0,1]$):
  LP pelo método dos pontos interiores (Mehrotra), purificação até um vértice, *branch-and-bound*
  (o *split-and-bound* do texto), plano de corte com cortes de Gomory (inteiros mistos) e *cut-and-branch*;
  inclui um contra-exemplo à regra de corte usada numa versão anterior do texto e uma validação
  contra o `scipy.optimize.milp` (HiGHS).

Dependências: `marimo`, `numpy`, `matplotlib`; `scipy` é opcional (só para a validação).
