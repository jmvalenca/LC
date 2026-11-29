## Anexos
Material para incluir nos apontamentos de Lógica Computacional

Os notebooks [marimo](https://marimo.io) estão organizados por capítulo:

### `cap1/` — Capítulo 1: terminologia e introdução
- `cap1a_mip.py` — Cap. 1a: *solver* MIP a partir do zero (pontos interiores, branch-and-bound, cortes de Gomory)

### `cap2/` — Capítulo 2: Programação com Restrições
- `cap2_alocacao_operadores.py` — alocação de operadores a máquinas (SCIP e GLOP)
- `cap2_max_cut.py` — corte máximo (*max-cut*): CP-SAT e relaxação SDP
- `cap2_tsp.py` — Problema do Caixeiro Viajante (geração preguiçosa de cortes)
- `cap2_dip.py` — Programação Inteira Disjuntiva (formulação de Balas)
- `cap2_k_centros.py` — problemas dos $K$-centros em vetores de *bits*
- `cap2a_portfolio_clarabel.py` — Cap. 2a: problema do *portfolio* em Clarabel
- `cap2a_risk_parity.py` — Cap. 2a: *risk parity portfolio* (RPP)

### `cap3/` — Capítulo 3: *Satisfiability Modulo Theories*
- `cap3_centroide.py` — problema do centróide (Z3 `IntVector`, `Optimize` e PySMT `BitVec`)
- `cap3_fsm_btl.py` — FSM, LFSM, ETS e *Bounded Temporal Logic*; Exemplos (A) e (B)
- `cap3_fots_bmc.py` — FOTS e *Bounded Model Checking*; Exemplos (C) e (D)
- `cap3_sfots.py` — *Safety* FOTS: $R_k$, $U_m$ e limites superiores indutivos
- `cap3_inducao.py` — 0-, 1- e $k$-indução; Exemplo (E)
- `cap3_lookahead.py` — *look aheads* e propriedades de animação (*liveness*)

### `cap4/` — Capítulo 4: Verificação de Modelos baseada em SAT
1.ª parte — SAT *model-checking*, interpolantes e invariantes:
- `cap4_1_notacao_sat.py` — SAT, SAT⁺ e a notação "livre de variáveis" (`next`, $T^n$, $P^n$); indução e $k$-indução (*Exemplo 1*)
- `cap4_1_acessibilidade.py` — SFOTS, estados acessíveis/inseguros, o dual $\Sigma^\top$; $R_n$, $U_m$ e $Q_{n,m}$
- `cap4_1_interpolantes_invariantes.py` — interpolantes de Craig (três métodos) e as várias noções de invariante
- `cap4_1_mc_interpolantes.py` — o algoritmo de *model-checking* com interpolantes e invariantes

3.ª parte — Cláusulas de Horn com Restrições (CHCs):
- `cap4_3_chc_exemplos.py` — CHCs: Exemplos A (correção parcial), B (invariantes de ciclos) e C (interpolantes)
- `cap4_3_chc_transformadores.py` — CHCs e transformadores de predicados; os dois sistemas de segurança; CFAs; o PDR e o MBP
- `barqueiro.py` — o problema do barqueiro: BMC e alcançabilidade com CHC's (Spacer)
- `pdr_lia.py` — um PDR didático sobre CHC's com aritmética linear de inteiros
- `chc_multiplicacao_overflow_a_priori.py` — CHC's para a multiplicação de inteiros com erros
- `chc_multiplicacao_bv6.py` — idem, com `BitVec` de 6 bits
- `CHC_multiplicacao.xlsx` — tabela de apoio ao exemplo da multiplicação

### `cap5/` — Capítulo 5: Sistemas Híbridos
- `cap5_discretizacao.py` — discretização das transições contínuas (formas 1–4)
- `cap5_termostato.py` — o autómato híbrido *Termostato*: FOTS, BMC, invariantes e Zenão
- `cap5_contador.py` — o autómato híbrido *Contador*
- `cap5_bouncing_ball.py` — trajetórias de Zenão: a *bouncing ball* (correções com $\rho$ e $\lambda$)
- `cap5_composicao.py` — composição de autómatos híbridos: *Termostato* ⊗ *Contador*
