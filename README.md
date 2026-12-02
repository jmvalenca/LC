# LC — Lógica Computacional

Apontamentos da disciplina de Lógica Computacional (pasta `Textos/`) e o material de apoio que os acompanha:
notebooks [marimo](https://marimo.io), organizados por capítulo (pastas `cap1/` … `cap5/`).

## Textos

Os apontamentos em formato Markdown. As fórmulas estão em LaTeX (`$$ … $$`); algumas ligações internas
(imagens, pastas Dropbox, outros documentos Paper) apontam para o Dropbox e só funcionam com acesso a essa pasta.

| Capítulo | Texto | Notebooks |
|---|---|---|
| 1 | [Breve Revisão da Lógica](Textos/Cap%C3%ADtulo_1_Breve_Revis%C3%A3o_da_L%C3%B3gica.md) | — |
| 1a | [Terminologia, Decidibilidade, Satisfabilidade e Realização](Textos/Cap%C3%ADtulo_1a_Terminologia%2C_Decidibilidade%2C_Satisfa.md) | [`cap1/`](cap1/) |
| 2 | [Programação com Restrições](Textos/Cap%C3%ADtulo_2_Programa%C3%A7%C3%A3o_com_Restri%C3%A7%C3%B5es.md) | [`cap2/`](cap2/) |
| 2a | [Programação Cónica](Textos/Cap%C3%ADtulo_2a_Programa%C3%A7%C3%A3o_C%C3%B3nica.md) | [`cap2/`](cap2/) (`cap2a_*`) |
| 3 | [*Satisfiability Modulo Theories* (1.ª parte)](Textos/Cap%C3%ADtulo_3_%E2%80%9CSatisfiability_Modulo_Theories%E2%80%9D_%281%C2%AA_P.md) | [`cap3/`](cap3/) |
| 3 | [*Satisfiability Modulo Theories* (2.ª parte)](Textos/Cap%C3%ADtulo_3_%E2%80%9CSatisfiability_Modulo_Theories%E2%80%9D_%282.md) | [`cap3/`](cap3/) |
| 4 | [SAT — Verificação de Modelos (1.ª parte)](Textos/Cap%C3%ADtulo_4_SAT_-_Verifica%C3%A7%C3%A3o_de_Modelos_%281%C2%AA_par.md) | [`cap4/`](cap4/) |
| 4 | [SAT — Verificação de Modelos (2.ª parte)](Textos/Cap%C3%ADtulo_4_SAT_-_Verifica%C3%A7%C3%A3o_de_Modelos_%282%C2%AA_parte.md) | [`cap4/`](cap4/) |
| 4 | [SAT — Verificação de Modelos (3.ª parte)](Textos/Cap%C3%ADtulo_4_SAT_-_Verifica%C3%A7%C3%A3o_de_Modelos_3%C2%AA_parte.md) | [`cap4/`](cap4/) |
| 5 | [Sistemas Híbridos](Textos/Cap%C3%ADtulo_5_Sistemas_H%C3%ADbridos.md) | [`cap5/`](cap5/) |

## Notebooks

Cada pasta tem um `README.md` com a descrição detalhada de cada notebook e as respetivas dependências.
As subpastas `__marimo__/session/` são estado de sessão gerado pelo marimo e não precisam de ser abertas.

### [`cap1/`](cap1/) — Capítulo 1a: Terminologia, Decidibilidade, Satisfabilidade e Realização
- `cap1a_mip.py` — um *solver* MIP a partir do zero (pontos interiores, *branch-and-bound*, cortes de Gomory, *cut-and-branch*)

### [`cap2/`](cap2/) — Capítulo 2: Programação com Restrições e Capítulo 2a: Programação Cónica
- `cap2_alocacao_operadores.py` — alocação de operadores a máquinas (SCIP e GLOP)
- `cap2_max_cut.py` — corte máximo (*max-cut*): CP-SAT e relaxação SDP
- `cap2_tsp.py` — Problema do Caixeiro Viajante (geração preguiçosa de cortes)
- `cap2_dip.py` — Programação Inteira Disjuntiva (formulação de Balas)
- `cap2_k_centros.py` — problemas dos $k$-centros num espaço de vetores de *bits*
- `cap2a_portfolio_clarabel.py` — Cap. 2a: problema do *portfolio* em Clarabel (comparado com CVXPY)
- `cap2a_risk_parity.py` — Cap. 2a: *risk parity portfolio* (RPP)

### [`cap3/`](cap3/) — Capítulo 3: *Satisfiability Modulo Theories*
1.ª parte:
- `cap3_centroide.py` — problema do centróide (Z3 `IntVector`, `Optimize` e PySMT `BitVec`)
- `cap3_fsm_btl.py` — FSM, LFSM, ETS e *Bounded Temporal Logic*; Exemplos (A) e (B)

2.ª parte:
- `cap3_fots_bmc.py` — FOTS e *Bounded Model Checking*; Exemplos (C) e (D)
- `cap3_sfots.py` — *Safety* FOTS: $R_k$, $U_m$ e limites superiores indutivos
- `cap3_inducao.py` — 0-, 1- e $k$-indução; Exemplo (E)
- `cap3_lookahead.py` — *look aheads* e propriedades de animação (*liveness*)

### [`cap4/`](cap4/) — Capítulo 4: SAT — Verificação de Modelos
Cada parte lista o material relevante para o respetivo texto (alguns notebooks repetem-se entre partes).

1.ª parte — SAT *model-checking*, interpolantes e invariantes:
- `cap4_1_notacao_sat.py` — SAT, SAT⁺ e a notação "livre de variáveis" (`next`, $T^n$, $P^n$); indução e $k$-indução (*Exemplo 1*)
- `cap4_1_acessibilidade.py` — SFOTS, estados acessíveis/inseguros, o dual $\Sigma^\top$; $R_n$, $U_m$ e $Q_{n,m}$
- `cap4_1_interpolantes_invariantes.py` — interpolantes de Craig (três métodos) e as várias noções de invariante
- `cap4_1_mc_interpolantes.py` — o algoritmo de *model-checking* com interpolantes e invariantes

2.ª parte — transformadores de predicados, CFAs e PDR:
- `cap4_3_chc_transformadores.py` — transformadores $wp$, $sp$, $pre$, $post$ (conexões de Galois, atribuição, guarda, escolha, *havoc*), $sp^*(I)$ e $pre^*(E)$, as duas representações de um CFA
- `chc_multiplicacao_overflow_a_priori.py` — o exemplo A, "Multiplicação de inteiros com erros": o CFA nas abordagens orientadas às pré- e às pós-condições (codificadas como CHCs, ver 3.ª parte)
- `chc_multiplicacao_bv6.py` — idem, com `BitVec` de 6 bits
- `CHC_multiplicacao.xlsx` — folha de cálculo com o resumo dos resultados do exemplo da multiplicação
- `pdr_lia.py` — o algoritmo PDR (frames, obrigações de prova, bloqueio e propagação), aqui generalizado a inteiros

O exemplo B ($\Sigma$-Protocol) não tem notebook.

3.ª parte — Cláusulas de Horn com Restrições (CHCs):
- `cap4_3_chc_exemplos.py` — CHCs: Exemplos A (correção parcial), B (invariantes de ciclos) e C (interpolantes)
- `cap4_3_chc_transformadores.py` — CHCs e transformadores de predicados; os dois sistemas de segurança; CFAs; o PDR e o MBP
- `chc_multiplicacao_overflow_a_priori.py`, `chc_multiplicacao_bv6.py`, `CHC_multiplicacao.xlsx` — CHCs e CFAs: verificação de um modelo candidato
- `barqueiro.py` — o problema do barqueiro (lobo, cordeiro e couve): BMC e alcançabilidade com CHCs (Spacer)
- `pdr_lia.py` — um PDR didático sobre CHCs com aritmética linear de inteiros

### [`cap5/`](cap5/) — Capítulo 5: Sistemas Híbridos
- `cap5_discretizacao.py` — discretização das transições contínuas (formas 1–4)
- `cap5_termostato.py` — o autómato híbrido *Termostato*: FOTS, BMC, invariantes e Zenão
- `cap5_contador.py` — o autómato híbrido *Contador*
- `cap5_bouncing_ball.py` — trajetórias de Zenão: a *bouncing ball* (correções com $\rho$ e $\lambda$)
- `cap5_composicao.py` — composição de autómatos híbridos: *Termostato* ⊗ *Contador*

## Instalação

```bash
pip install marimo numpy matplotlib networkx scipy ortools cvxpy clarabel z3-solver pysmt
marimo edit cap3/cap3_inducao.py
```

Cada notebook só precisa de parte destes pacotes; ver o `README.md` da respetiva pasta.
