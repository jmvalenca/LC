# Capítulo 1a — Terminologia, Decidibilidade, Satisfabilidade e Realização

O Capítulo 1 (*Breve Revisão da Lógica*) não tem notebooks; o material desta pasta acompanha o Capítulo 1a.

## Organização: código reutilizável marimo

Cada notebook `nome` desta pasta está dividido em dois ficheiros, `nome_backend.py` e `nome_frontend.py`,
segundo o princípio do [código reutilizável do marimo](https://docs.marimo.io/guides/reusing_functions/):

1. **Célula *setup*.** Cada ficheiro começa por uma célula `with app.setup:` com os `import` e a restante
   informação global (constantes e variáveis partilhadas). É a única célula de que as outras dependem.
2. **Uma definição por célula.** No *backend*, cada uma das restantes células contém apenas uma definição de
   classe (`@app.class_definition`) ou de função (`@app.function`). Cada definição só refere nomes da célula
   *setup* e outras definições do mesmo ficheiro: os dados chegam por argumento, não há estado global escondido.
   Por isso é reutilizável como num módulo Python normal: `from cap1a_mip_backend import mip_solve`.
3. **Testes em pytest.** A última célula de cada *backend* é uma classe `Test…`, também reutilizável.
   Correm-se com `pytest cap1/nome_backend.py` (ou `pytest cap1/*_backend.py` para a pasta toda); o marimo
   também os corre quando o *backend* é aberto no editor.
4. **Interface separada.** Todo o texto, os controlos `mo.ui`, os gráficos e as tabelas estão em
   `nome_frontend.py`, que importa o *backend* na sua célula *setup*. É o *frontend* que se abre para estudar:
   `marimo edit cap1/nome_frontend.py`.

| notebook | definições no *backend* | classe de testes |
|---|---|---|
| `cap1a_mip` | 16 | `TestMIP` (7 testes) |

- `cap1a_mip_{backend,frontend}.py` — secções «Problemas de Programação», «Algoritmos para a Programação Inteira Binária»,
  «Algoritmo *branch-and-bound*» e «Algoritmo do plano de corte»: um *solver* MIP a partir do zero
  (variáveis inteiras e reais em $[0,1]$):
  LP pelo método dos pontos interiores (Mehrotra), purificação até um vértice, *branch-and-bound*
  (o *split-and-bound* do texto), plano de corte com cortes de Gomory (inteiros mistos) e *cut-and-branch*;
  inclui um contra-exemplo à regra de corte usada numa versão anterior do texto e uma validação
  contra o `scipy.optimize.milp` (HiGHS).

Dependências: `marimo`, `numpy`, `matplotlib` e `pytest` (testes); `scipy` é opcional (só para a validação).

```bash
pip install marimo numpy matplotlib pytest
marimo edit cap1/cap1a_mip_frontend.py     # interface
pytest cap1/cap1a_mip_backend.py           # testes
```
