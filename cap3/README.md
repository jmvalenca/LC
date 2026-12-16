# Capítulo 3 — *Satisfiability Modulo Theories*

Notebooks [marimo](https://marimo.io) com os exemplos e algoritmos do Capítulo 3.
Dependências: `marimo`, `z3-solver`, `pysmt`, `networkx`, `matplotlib` e `pytest` (testes).

```bash
pip install marimo z3-solver pysmt networkx matplotlib pytest
marimo edit cap3/cap3_inducao_frontend.py  # interface
pytest cap3/cap3_inducao_backend.py        # testes de um notebook
pytest cap3/*_backend.py                   # testes de toda a pasta
```

## Organização: código reutilizável marimo

Cada notebook `nome` desta pasta está dividido em dois ficheiros, `nome_backend.py` e `nome_frontend.py`,
segundo o princípio do [código reutilizável do marimo](https://docs.marimo.io/guides/reusing_functions/):

1. **Célula *setup*.** Cada ficheiro começa por uma célula `with app.setup:` com os `import` e a restante
   informação global (constantes e variáveis partilhadas). É a única célula de que as outras dependem.
2. **Uma definição por célula.** No *backend*, cada uma das restantes células contém apenas uma definição de
   classe (`@app.class_definition`) ou de função (`@app.function`). Cada definição só refere nomes da célula
   *setup* e outras definições do mesmo ficheiro: os dados chegam por argumento, não há estado global escondido.
   Por isso é reutilizável como num módulo Python normal: `from cap3_inducao_backend import k_inducao`.
3. **Testes em pytest.** A última célula de cada *backend* é uma classe `Test…`, também reutilizável.
   Correm-se com `pytest cap3/nome_backend.py` (ou `pytest cap3/*_backend.py` para a pasta toda); o marimo
   também os corre quando o *backend* é aberto no editor.
4. **Interface separada.** Todo o texto, os controlos `mo.ui`, os gráficos e as tabelas estão em
   `nome_frontend.py`, que importa o *backend* na sua célula *setup*. É o *frontend* que se abre para estudar:
   `marimo edit cap3/nome_frontend.py`.
   As funções que só servem para desenhar (por exemplo `desenha`, em `cap3_fsm_btl_frontend.py`) ficam no
   *frontend*, também uma por célula.

| notebook | definições no *backend* | classe de testes |
|---|---|---|
| `cap3_centroide` | 10 | `TestCentroide` (6 testes) |
| `cap3_fots_bmc` | 10 | `TestFotsBmc` (7 testes) |
| `cap3_fsm_btl` | 7 | `TestFSM` (10 testes) |
| `cap3_inducao` | 11 | `TestInducao` (5 testes) |
| `cap3_lookahead` | 10 | `TestLookAhead` (5 testes) |
| `cap3_sfots` | 11 | `TestSFOTS` (6 testes) |

### 1.ª parte
- `cap3_centroide_{backend,frontend}.py` — problema do centróide: Z3 com `IntVector` e pseudo-otimização, `Optimize`, e PySMT com `BitVec` (comparação de *solvers*)
- `cap3_fsm_btl_{backend,frontend}.py` — FSM, LFSM e ETS explícitas: fecho $\delta^*$, traços limitados $(n,k)$, estados acessíveis/inseguros, avaliador da BTL; Exemplos (A) e (B); hipóteses de equidade (*fairness*) fraca e forte sobre as transições (`equitativo`, `valida_equitativa`)

### 2.ª parte
- `cap3_fots_bmc_{backend,frontend}.py` — FOTS em Z3, codificação da BTL em traços limitados e *Bounded Model Checking*; Exemplos (C) e (D)
- `cap3_sfots_{backend,frontend}.py` — *Safety* FOTS: sequências $R_k$ e $U_m$ por eliminação de quantificadores, teste $R_k\land U_m$ e limites superiores indutivos (Exemplo (E))
- `cap3_inducao_{backend,frontend}.py` — 0-indução, 1-indução e $k$-indução (Exemplo (E) e exemplos onde só a $k$-indução resulta ou nenhuma resulta)
- `cap3_lookahead_{backend,frontend}.py` — *look aheads*: prova de propriedades de animação $F\,P$ por indução sobre $G\,P^\ast$ ($k=1$ e $k=2$)
