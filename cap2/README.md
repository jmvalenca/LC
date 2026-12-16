# Capítulo 2 — Programação com Restrições · Capítulo 2a — Programação Cónica

Notebooks [marimo](https://marimo.io) com os exemplos dos Capítulos 2 e 2a.

## Organização: código reutilizável marimo

Cada notebook `nome` desta pasta está dividido em dois ficheiros, `nome_backend.py` e `nome_frontend.py`,
segundo o princípio do [código reutilizável do marimo](https://docs.marimo.io/guides/reusing_functions/):

1. **Célula *setup*.** Cada ficheiro começa por uma célula `with app.setup:` com os `import` e a restante
   informação global (constantes e variáveis partilhadas). É a única célula de que as outras dependem.
2. **Uma definição por célula.** No *backend*, cada uma das restantes células contém apenas uma definição de
   classe (`@app.class_definition`) ou de função (`@app.function`). Cada definição só refere nomes da célula
   *setup* e outras definições do mesmo ficheiro: os dados chegam por argumento, não há estado global escondido.
   Por isso é reutilizável como num módulo Python normal: `from cap2_tsp_backend import tsp_preguicoso`.
3. **Testes em pytest.** A última célula de cada *backend* é uma classe `Test…`, também reutilizável.
   Correm-se com `pytest cap2/nome_backend.py` (ou `pytest cap2/*_backend.py` para a pasta toda); o marimo
   também os corre quando o *backend* é aberto no editor.
4. **Interface separada.** Todo o texto, os controlos `mo.ui`, os gráficos e as tabelas estão em
   `nome_frontend.py`, que importa o *backend* na sua célula *setup*. É o *frontend* que se abre para estudar:
   `marimo edit cap2/nome_frontend.py`.
   As funções que só servem para apresentar resultados com `mo` (por exemplo `matriz`, em
   `cap2_alocacao_operadores_frontend.py`) ficam no *frontend*, também uma por célula.

| notebook | definições no *backend* | classe de testes |
|---|---|---|
| `cap2_alocacao_operadores` | 4 | `TestAlocacaoOperadores` (6 testes) |
| `cap2_dip` | 5 | `TestDIP` (5 testes) |
| `cap2_k_centros` | 7 | `TestKCentros` (4 testes) |
| `cap2_max_cut` | 8 | `TestMaxCut` (5 testes) |
| `cap2_tsp` | 5 | `TestTSP` (5 testes) |
| `cap2a_portfolio_clarabel` | 8 | `TestPortfolioClarabel` (4 testes) |
| `cap2a_risk_parity` | 4 | `TestRiskParity` (4 testes) |

### Capítulo 2 — Programação com Restrições
- `cap2_alocacao_operadores_{backend,frontend}.py` — secção «Alocação de Operadores a Máquinas»: o exemplo do capítulo com OR-Tools (`SCIP` para IP/MIP, `GLOP` para a relaxação LP)
- `cap2_max_cut_{backend,frontend}.py` — secção «Corte máximo (*max-cut*)»: modelo CP em CP-SAT e relaxação SDP (primal e dual, resolvidas com CVXPY/Clarabel)
- `cap2_tsp_{backend,frontend}.py` — secção «Problema do Caixeiro Viajante»: CP-SAT com geração preguiçosa de restrições de eliminação de subcircuitos
- `cap2_dip_{backend,frontend}.py` — secção «Programação Inteira Disjuntiva (DIP)»: a formulação de Balas em CP-SAT
- `cap2_k_centros_{backend,frontend}.py` — secção «Problemas do $k$-centros num espaço de vetores de *bits*» (1.ª e 2.ª abordagens) em CP-SAT

### Capítulo 2a — Programação Cónica
- `cap2a_portfolio_clarabel_{backend,frontend}.py` — secção «Problema do “portfolio” em KKT»: corre os dois exemplos Clarabel do texto e compara-os com uma resolução de referência em CVXPY
- `cap2a_risk_parity_{backend,frontend}.py` — secção «Problema do portfolio com partilha de risco (“risk parity portfolio”)»: verificação do RPP em CVXPY

Dependências: `marimo`, `numpy`, `ortools` (alocação, max-cut, TSP, DIP, $k$-centros),
`cvxpy` e `clarabel` (max-cut e Cap. 2a), `matplotlib` (TSP), `pytest` (testes).

Para abrir um notebook e correr os testes:

```bash
pip install marimo numpy matplotlib ortools cvxpy clarabel pytest
marimo edit cap2/cap2_tsp_frontend.py      # interface
pytest cap2/cap2_tsp_backend.py            # testes de um notebook
pytest cap2/*_backend.py                   # testes de toda a pasta
```
