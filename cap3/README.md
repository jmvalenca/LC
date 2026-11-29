# Capítulo 3 — *Satisfiability Modulo Theories*

Notebooks [marimo](https://marimo.io) com os exemplos e algoritmos do Capítulo 3.
Dependências: `marimo`, `z3-solver`, `pysmt`, `networkx`, `matplotlib`.

### 1.ª parte
- `cap3_centroide.py` — problema do centróide: Z3 com `IntVector` e pseudo-otimização, `Optimize`, e PySMT com `BitVec` (comparação de *solvers*)
- `cap3_fsm_btl.py` — FSM, LFSM e ETS explícitas: fecho $\delta^*$, traços limitados $(n,k)$, estados acessíveis/inseguros, avaliador da BTL; Exemplos (A) e (B)

### 2.ª parte
- `cap3_fots_bmc.py` — FOTS em Z3, codificação da BTL em traços limitados e *Bounded Model Checking*; Exemplos (C) e (D)
- `cap3_sfots.py` — *Safety* FOTS: sequências $R_k$ e $U_m$ por eliminação de quantificadores, teste $R_k\land U_m$ e limites superiores indutivos (Exemplo (E))
- `cap3_inducao.py` — 0-indução, 1-indução e $k$-indução (Exemplo (E) e exemplos onde só a $k$-indução resulta ou nenhuma resulta)
- `cap3_lookahead.py` — *look aheads*: prova de propriedades de animação $F\,P$ por indução sobre $G\,P^\ast$ ($k=1$ e $k=2$)
