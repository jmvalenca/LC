# LC — Lógica Computacional

Apontamentos da disciplina de Lógica Computacional (pasta `Textos/`) e o material de apoio que os acompanha:
notebooks [marimo](https://marimo.io), organizados por capítulo (pastas `cap1/` … `cap5/`).

## Textos

Os apontamentos em formato Markdown. As fórmulas estão em LaTeX (`$$ … $$`); algumas ligações internas
(imagens, pastas Dropbox, outros documentos Paper) apontam para o Dropbox e só funcionam com acesso a essa pasta.

| Capítulo | Texto | Notebooks |
|---|---|---|
| 1 | [Breve Revisão da Lógica](Textos/Cap1_Breve_Revisao_da_Logica.md) | — |
| 1a | [Terminologia, Decidibilidade, Satisfabilidade e Realização](Textos/Cap1a_Terminologia_Decidibilidade_Satisfabilidade_Realizacao.md) | [`cap1/`](cap1/) |
| 2 | [Programação com Restrições](Textos/Cap2_Programacao_com_Restricoes.md) | [`cap2/`](cap2/) |
| 2a | [Programação Cónica](Textos/Cap2a_Programacao_Conica.md) | [`cap2/`](cap2/) (`cap2a_*`) |
| 3 | [*Satisfiability Modulo Theories* (1.ª parte)](Textos/Cap3_SMT_parte1.md) | [`cap3/`](cap3/) |
| 3 | [*Satisfiability Modulo Theories* (2.ª parte)](Textos/Cap3_SMT_parte2.md) | [`cap3/`](cap3/) |
| 4 | [SAT — Verificação de Modelos (1.ª parte)](Textos/Cap4_Verificacao_de_Modelos_parte1.md) | [`cap4/`](cap4/) |
| 4 | [SAT — Verificação de Modelos (2.ª parte)](Textos/Cap4_Verificacao_de_Modelos_parte2.md) | [`cap4/`](cap4/) |
| 4 | [SAT — Verificação de Modelos (3.ª parte)](Textos/Cap4_Verificacao_de_Modelos_parte3.md) | [`cap4/`](cap4/) |
| 5 | [Sistemas Híbridos](Textos/Cap5_Sistemas_Hibridos.md) | [`cap5/`](cap5/) |

## Notebooks

Cada pasta tem um `README.md` com a descrição detalhada de cada notebook e as respetivas dependências.

### Organização: código reutilizável marimo

Todos os notebooks seguem o princípio do [código reutilizável do marimo](https://docs.marimo.io/guides/reusing_functions/).
Cada notebook `nome` existe em dois ficheiros, `nome_backend.py` e `nome_frontend.py`
(nas listas abaixo, `nome_{backend,frontend}.py`):

1. **Célula *setup*** — cada ficheiro começa por `with app.setup:`, com os `import` e a restante informação global;
2. **uma definição por célula** — no *backend*, cada uma das restantes células contém apenas uma classe
   (`@app.class_definition`) ou uma função (`@app.function`), que só depende da célula *setup* e de outras
   definições do mesmo ficheiro, e que por isso se importa como de um módulo normal
   (`from cap3_inducao_backend import k_inducao`);
3. **testes em pytest** — a última célula de cada *backend* é uma classe `Test…` reutilizável
   (`pytest cap3/cap3_inducao_backend.py`);
4. ***frontend* separado** — todo o texto e toda a interface (`mo.md`, `mo.ui`, gráficos) estão em
   `nome_frontend.py`, que importa o *backend*.

O `README.md` de cada pasta traduz estes princípios para os notebooks do capítulo e lista as classes de testes.

### [`cap1/`](cap1/) — Capítulo 1a: Terminologia, Decidibilidade, Satisfabilidade e Realização
- `cap1a_mip_{backend,frontend}.py` — um *solver* MIP a partir do zero (pontos interiores, *branch-and-bound*, cortes de Gomory, *cut-and-branch*)

### [`cap2/`](cap2/) — Capítulo 2: Programação com Restrições e Capítulo 2a: Programação Cónica
- `cap2_alocacao_operadores_{backend,frontend}.py` — alocação de operadores a máquinas (SCIP e GLOP)
- `cap2_max_cut_{backend,frontend}.py` — corte máximo (*max-cut*): CP-SAT e relaxação SDP
- `cap2_tsp_{backend,frontend}.py` — Problema do Caixeiro Viajante (geração preguiçosa de cortes)
- `cap2_dip_{backend,frontend}.py` — Programação Inteira Disjuntiva (formulação de Balas)
- `cap2_k_centros_{backend,frontend}.py` — problemas dos $k$-centros num espaço de vetores de *bits*
- `cap2a_portfolio_clarabel_{backend,frontend}.py` — Cap. 2a: problema do *portfolio* em Clarabel (comparado com CVXPY)
- `cap2a_risk_parity_{backend,frontend}.py` — Cap. 2a: *risk parity portfolio* (RPP)

### [`cap3/`](cap3/) — Capítulo 3: *Satisfiability Modulo Theories*
1.ª parte:
- `cap3_centroide_{backend,frontend}.py` — problema do centróide (Z3 `IntVector`, `Optimize` e PySMT `BitVec`)
- `cap3_fsm_btl_{backend,frontend}.py` — FSM, LFSM, ETS e *Bounded Temporal Logic*; Exemplos (A) e (B); equidade (*fairness*)

2.ª parte:
- `cap3_fots_bmc_{backend,frontend}.py` — FOTS e *Bounded Model Checking*; Exemplos (C) e (D)
- `cap3_sfots_{backend,frontend}.py` — *Safety* FOTS: $R_k$, $U_m$ e limites superiores indutivos
- `cap3_inducao_{backend,frontend}.py` — 0-, 1- e $k$-indução; Exemplo (E)
- `cap3_lookahead_{backend,frontend}.py` — *look aheads* e propriedades de animação (*liveness*)

### [`cap4/`](cap4/) — Capítulo 4: SAT — Verificação de Modelos
Cada parte lista o material relevante para o respetivo texto (alguns notebooks repetem-se entre partes).

1.ª parte — SAT *model-checking*, interpolantes e invariantes:
- `cap4_1_notacao_sat_{backend,frontend}.py` — SAT, SAT⁺ e a notação "livre de variáveis" (`next`, $T^n$, $P^n$); indução e $k$-indução (*Exemplo 1*)
- `cap4_1_acessibilidade_{backend,frontend}.py` — SFOTS, estados acessíveis/inseguros, o dual $\Sigma^\top$; $R_n$, $U_m$ e $Q_{n,m}$
- `cap4_1_interpolantes_invariantes_{backend,frontend}.py` — interpolantes de Craig (três métodos) e as várias noções de invariante
- `cap4_1_mc_interpolantes_{backend,frontend}.py` — o algoritmo de *model-checking* com interpolantes e invariantes

2.ª parte — transformadores de predicados, CFAs e PDR:
- `cap4_3_chc_transformadores_{backend,frontend}.py` — transformadores $wp$, $sp$, $pre$, $post$ (conexões de Galois, atribuição, guarda, escolha, *havoc*), $sp^*(I)$ e $pre^*(E)$, as duas representações de um CFA
- `chc_multiplicacao_overflow_a_priori_{backend,frontend}.py` — o exemplo A, "Multiplicação de inteiros com erros": o CFA nas abordagens orientadas às pré- e às pós-condições (codificadas como CHCs, ver 3.ª parte)
- `chc_multiplicacao_bv6_{backend,frontend}.py` — idem, com `BitVec` de 6 bits
- `CHC_multiplicacao.xlsx` — folha de cálculo com o resumo dos resultados do exemplo da multiplicação
- `pdr_lia_{backend,frontend}.py` — o algoritmo PDR (frames, obrigações de prova, bloqueio e propagação), aqui generalizado a inteiros
- `pdr_bv_{backend,frontend}.py` — o mesmo PDR para booleanos e *bit-vectors* (o caso proposicional do texto), com levantamento dos predecessores e generalização ao nível do *bit*

O exemplo B ($\Sigma$-Protocol) não tem notebook.

3.ª parte — Cláusulas de Horn com Restrições (CHCs):
- `cap4_3_chc_exemplos_{backend,frontend}.py` — CHCs: Exemplos A (correção parcial), B (invariantes de ciclos) e C (interpolantes)
- `cap4_3_chc_transformadores_{backend,frontend}.py` — CHCs e transformadores de predicados; os dois sistemas de segurança; CFAs; o PDR e o MBP
- `chc_multiplicacao_overflow_a_priori_{backend,frontend}.py`, `chc_multiplicacao_bv6_{backend,frontend}.py`, `CHC_multiplicacao.xlsx` — CHCs e CFAs: verificação de um modelo candidato
- `barqueiro_{backend,frontend}.py` — o problema do barqueiro (lobo, cordeiro e couve): BMC e alcançabilidade com CHCs (Spacer)
- `pdr_lia_{backend,frontend}.py` — um PDR didático sobre CHCs com aritmética linear de inteiros
- `pdr_bv_{backend,frontend}.py` — o PDR didático correspondente para booleanos e *bit-vectors*

### [`cap5/`](cap5/) — Capítulo 5: Sistemas Híbridos
- `cap5_discretizacao_{backend,frontend}.py` — discretização das transições contínuas (formas 1–4)
- `cap5_termostato_{backend,frontend}.py` — o autómato híbrido *Termostato*: FOTS, BMC, invariantes e Zenão
- `cap5_contador_{backend,frontend}.py` — o autómato híbrido *Contador*
- `cap5_bouncing_ball_{backend,frontend}.py` — trajetórias de Zenão: a *bouncing ball* (correções com $\rho$ e $\lambda$)
- `cap5_composicao_{backend,frontend}.py` — composição de autómatos híbridos: *Termostato* ⊗ *Contador*

## Instalação

```bash
pip install marimo numpy matplotlib networkx scipy ortools cvxpy clarabel z3-solver pysmt pytest
marimo edit cap3/cap3_inducao_frontend.py    # abre a interface de um notebook
pytest cap3/cap3_inducao_backend.py          # corre os testes desse notebook
pytest cap*/*_backend.py                     # corre todos os testes
```

Cada notebook só precisa de parte destes pacotes; ver o `README.md` da respetiva pasta.
