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

### `cap3/` — Capítulo 3: Introdução ao SMT
Ainda sem notebooks.

### `cap4/` — Capítulo 4 (2.ª parte): verificação com CHC's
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
