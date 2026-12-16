# Capítulo 5 — Sistemas Híbridos

Notebooks [marimo](https://marimo.io) com os exemplos do capítulo. Todos usam o Z3 (`z3-solver`) e `matplotlib`; os testes usam `pytest`.

## Organização: código reutilizável marimo

Cada notebook `nome` desta pasta está dividido em dois ficheiros, `nome_backend.py` e `nome_frontend.py`,
segundo o princípio do [código reutilizável do marimo](https://docs.marimo.io/guides/reusing_functions/):

1. **Célula *setup*.** Cada ficheiro começa por uma célula `with app.setup:` com os `import` e a restante
   informação global (constantes e variáveis partilhadas). É a única célula de que as outras dependem.
2. **Uma definição por célula.** No *backend*, cada uma das restantes células contém apenas uma definição de
   classe (`@app.class_definition`) ou de função (`@app.function`). Cada definição só refere nomes da célula
   *setup* e outras definições do mesmo ficheiro: os dados chegam por argumento, não há estado global escondido.
   Por isso é reutilizável como num módulo Python normal: `from cap5_termostato_backend import bmc`.
3. **Testes em pytest.** A última célula de cada *backend* é uma classe `Test…`, também reutilizável.
   Correm-se com `pytest cap5/nome_backend.py` (ou `pytest cap5/*_backend.py` para a pasta toda); o marimo
   também os corre quando o *backend* é aberto no editor.
4. **Interface separada.** Todo o texto, os controlos `mo.ui`, os gráficos e as tabelas estão em
   `nome_frontend.py`, que importa o *backend* na sua célula *setup*. É o *frontend* que se abre para estudar:
   `marimo edit cap5/nome_frontend.py`.

| notebook | definições no *backend* | classe de testes |
|---|---|---|
| `cap5_bouncing_ball` | 11 | `TestBouncingBall` (6 testes) |
| `cap5_composicao` | 13 | `TestComposicao` (8 testes) |
| `cap5_contador` | 8 | `TestContador` (5 testes) |
| `cap5_discretizacao` | 10 | `TestDiscretizacao` (5 testes) |
| `cap5_termostato` | 19 | `TestTermostato` (6 testes) |

| notebook | conteúdo |
|---|---|
| `cap5_discretizacao_{backend,frontend}.py` | as quatro formas de discretização de fluxos; sondas de lógica (LRA vs. NRA); região admitida pela forma 4 vs. solução exata; correção e perda de precisão |
| `cap5_termostato_{backend,frontend}.py` | o autómato *Termostato*: trajetória exata, FOTS com fluxos discretizados, BMC, invariante $18\le x\le 22$ por indução, traços não divergentes e latência $\lambda$ |
| `cap5_contador_{backend,frontend}.py` | o autómato *Contador*: FOTS, traços livres e invariante $0\le c\le\tau$ |
| `cap5_bouncing_ball_{backend,frontend}.py` | trajetórias de Zenão: a *bouncing ball*, limite dos instantes de impacto, BMC não linear e as correções com momento mínimo $\rho$ e latência $\lambda$ |
| `cap5_composicao_{backend,frontend}.py` | composição genérica $\mathcal A_0\otimes\mathcal A_1$ (sincronismos *untimed*, *timed* e *mixed*), aplicada ao termostato ⊗ contador: equivalência com o FOTS do capítulo, BMC, invariantes e energia consumida |

Para abrir um notebook e correr os testes:

```bash
pip install marimo z3-solver matplotlib pytest
marimo edit cap5/cap5_termostato_frontend.py   # interface
pytest cap5/cap5_termostato_backend.py         # testes de um notebook
pytest cap5/*_backend.py                       # testes de toda a pasta
```
