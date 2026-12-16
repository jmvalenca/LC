# Capítulo 4 — Verificação de Modelos baseada em SAT

Notebooks [marimo](https://marimo.io) com os algoritmos e exemplos do Capítulo 4.
Dependências: `marimo`, `z3-solver`, `pytest` (testes) e `pysmt` (opcional, para uma célula do primeiro notebook).

**MathSAT (opcional).** Os notebooks que calculam interpolantes de Craig (`cap4_1_interpolantes_invariantes`,
`cap4_1_mc_interpolantes` e `cap4_3_chc_exemplos`) verificam, com `mathsat_disponivel()`, se a máquina tem o MathSAT
acessível através do PySMT. Se tiver, aparece a opção *MathSAT (refutação)*, que calcula o interpolante a partir da
prova por refutação de $A\land B$ (`itp_mathsat`, `interpolate_mathsat`) em alternativa ao cálculo via CHCs; se não
tiver, os notebooks funcionam como antes e dizem que o MathSAT não foi encontrado. Instala-se com
`pip install pysmt` seguido de `pysmt-install --msat`.
Cada parte lista o material relevante para o respetivo texto, para que se possa estudar uma parte de cada vez; por isso alguns notebooks aparecem em mais do que uma parte.

## Organização: código reutilizável marimo

Cada notebook `nome` desta pasta está dividido em dois ficheiros, `nome_backend.py` e `nome_frontend.py`,
segundo o princípio do [código reutilizável do marimo](https://docs.marimo.io/guides/reusing_functions/):

1. **Célula *setup*.** Cada ficheiro começa por uma célula `with app.setup:` com os `import` e a restante
   informação global (constantes e variáveis partilhadas). É a única célula de que as outras dependem.
2. **Uma definição por célula.** No *backend*, cada uma das restantes células contém apenas uma definição de
   classe (`@app.class_definition`) ou de função (`@app.function`). Cada definição só refere nomes da célula
   *setup* e outras definições do mesmo ficheiro: os dados chegam por argumento, não há estado global escondido.
   Por isso é reutilizável como num módulo Python normal: `from pdr_lia_backend import PDR`.
3. **Testes em pytest.** A última célula de cada *backend* é uma classe `Test…`, também reutilizável.
   Correm-se com `pytest cap4/nome_backend.py` (ou `pytest cap4/*_backend.py` para a pasta toda); o marimo
   também os corre quando o *backend* é aberto no editor.
4. **Interface separada.** Todo o texto, os controlos `mo.ui`, os gráficos e as tabelas estão em
   `nome_frontend.py`, que importa o *backend* na sua célula *setup*. É o *frontend* que se abre para estudar:
   `marimo edit cap4/nome_frontend.py`.

Os *backends* também se importam uns aos outros: `cap4_1_mc_heuristica_backend.py` reutiliza `SFOTS`,
`itp_forte`, `itp_fraco` e `sistemas` de `cap4_1_mc_interpolantes_backend.py` e `CFA` de `pdr_lia_backend.py`
(os três ficheiros têm de estar na mesma pasta).

| notebook | definições no *backend* | classe de testes |
|---|---|---|
| `barqueiro` | 13 | `TestBarqueiro` (5 testes) |
| `cap4_1_acessibilidade` | 6 | `TestAcessibilidade` (7 testes) |
| `cap4_1_interpolantes_invariantes` | 14 | `TestInterpolantes` (7 testes) |
| `cap4_1_mc_heuristica` | 6 | `TestHeuristica` (6 testes) |
| `cap4_1_mc_interpolantes` | 14 | `TestModelCheckingInterpolantes` (9 testes) |
| `cap4_1_notacao_sat` | 8 | `TestNotacaoSAT` (6 testes) |
| `cap4_3_chc_exemplos` | 9 | `TestCHCExemplos` (7 testes) |
| `cap4_3_chc_transformadores` | 13 | `TestTransformadores` (7 testes) |
| `chc_multiplicacao_bv6` | 8 | `TestMultiplicacaoBV6` (7 testes) |
| `chc_multiplicacao_overflow_a_priori` | 6 | `TestMultiplicacaoOverflow` (4 testes) |
| `pdr_bv` | 13 | `TestPDRBV` (12 testes) |
| `pdr_lia` | 10 | `TestPDR` (7 testes) |

### 1.ª parte — SAT *model-checking*, interpolantes e invariantes
- `cap4_1_notacao_sat_{backend,frontend}.py` — $\mathsf{SAT}$ e $\mathsf{SAT}^+$, tautologias e contra-exemplos; a notação "livre de variáveis": operador $\mathsf{next}$ determinístico, $P'$, $\mathsf{top}$, potências $T^n$ e $P^n$; indução e $k$-indução só com invocações de $\mathsf{SAT}$ (*Exemplo 1*); `Symbol` *versus* `FreshSymbol`
- `cap4_1_acessibilidade_{backend,frontend}.py` — SFOTS $\langle X,I,T,E\rangle$, estados acessíveis e inseguros, o dual $\Sigma^\top$ com $B\equiv T^{-1}$; $R_n$, $U_m$ e a *query* $Q_{n,m}$ (tabela de BMC e contra-exemplos); invariantes de $T$ e de $B$
- `cap4_1_interpolantes_invariantes_{backend,frontend}.py` — interpolantes de Craig (mais forte, mais fraco e via CHC/Spacer) e a sua verificação; interpolantes de $Q_{n,m}$ como aproximações superiores; invariantes simples, $k$-invariantes, relativos e $n$-ários
- `cap4_1_mc_interpolantes_{backend,frontend}.py` — o algoritmo de *model-checking* com interpolantes e invariantes (passos 1–6 e a rotina do majorante $S$), com registo passo a passo, verificação independente do certificado e comparação dos três métodos de interpolação
- `cap4_1_mc_heuristica_{backend,frontend}.py` — escolha, em cada ciclo, entre o interpolante mais forte (para a frente, $n+1$) e o mais fraco (para trás, $m+1$): porque é que estão acoplados aos índices, uma heurística de custo-benefício (amostragem de Thompson e tendência das fronteiras), dois sistemas novos que separam as duas direções e a comparação dos resultados; comparação com o PDR de `pdr_lia` e com o Spacer (generalização dos lemas, as duas direções numa só pesquisa, custo dos contra-exemplos longos); importa as definições de `cap4_1_mc_interpolantes_backend.py` e de `pdr_lia_backend.py`

### 2.ª parte — transformadores de predicados, CFAs e PDR
- `cap4_3_chc_transformadores_{backend,frontend}.py` — as secções sobre transformadores: $wp$, $sp$, $pre$, $post$ e as conexões de Galois; formas fechadas (atribuição, guarda, escolha, *havoc*); acessibilidade e segurança via $sp^*(I)$ e $pre^*(E)$; as representações de um CFA orientadas às pré-condições ($Q_\ell$, com $wp$) e às pós-condições ($P_\ell$, com $sp$)
- `chc_multiplicacao_overflow_a_priori_{backend,frontend}.py` — o exemplo A, "Multiplicação de inteiros com erros": o CFA, as duas representações (orientadas às pré- e às pós-condições) e a verificação da correção parcial; o CFA tem o teste de *overflow* feito *a priori* (ramo `do → error`) e as representações são codificadas como sistemas de CHCs, o que só é apresentado na 3.ª parte
- `chc_multiplicacao_bv6_{backend,frontend}.py` — idem, com `BitVec` de 6 bits (o Spacer esgota o limite de tempo)
- `CHC_multiplicacao.xlsx` — folha de cálculo com o resumo dos resultados do exemplo da multiplicação
- `pdr_lia_{backend,frontend}.py` — o algoritmo PDR: frames, obrigações de prova, bloqueio de cubos e propagação; o texto apresenta o PDR proposicional, o notebook generaliza-o a inteiros (LIA) sobre CHCs
- `pdr_bv_{backend,frontend}.py` — o mesmo PDR para variáveis booleanas e *bit-vectors*, o caso proposicional do texto: cubos e lemas ao nível do *bit*, levantamento (*lifting*) dos predecessores por núcleos de insatisfazibilidade (o análogo do MBP), generalização dos lemas, propagação; sete exemplos e uma tabela que compara o custo das otimizações

O exemplo B ($\Sigma$-Protocol) não tem notebook.

### 3.ª parte — Cláusulas de Horn com Restrições (CHCs)
- `cap4_3_chc_exemplos_{backend,frontend}.py` — definição e classificação de CHCs (facto, regra, objetivo, linear); *Exemplo A* (correção parcial), *Exemplo B* (invariantes de ciclos *while*, incluindo a inicialização errada) e *Exemplo C* (interpolante de Craig por redução a CHC)
- `cap4_3_chc_transformadores_{backend,frontend}.py` — CHCs e transformadores $wp$, $sp$, $pre$, $post$ (conexões de Galois, formas fechadas); os dois sistemas de CHCs para segurança e os pontos fixos $sp^*(I)$ e $pre^*(E)$; o que uma CHC não exprime; os dois sistemas de CHCs de um CFA ($P_\ell$ e $Q_\ell$); o PDR visto pelos transformadores (MBP)
- `barqueiro_{backend,frontend}.py` — o problema do barqueiro: BMC e alcançabilidade com CHCs (Spacer)
- `chc_multiplicacao_overflow_a_priori_{backend,frontend}.py` — CHCs para a multiplicação de inteiros com erros (verificação de um modelo candidato)
- `chc_multiplicacao_bv6_{backend,frontend}.py` — idem, com `BitVec` de 6 bits
- `CHC_multiplicacao.xlsx` — tabela de apoio ao exemplo da multiplicação
- `pdr_lia_{backend,frontend}.py` — um PDR didático sobre CHCs com aritmética linear de inteiros
- `pdr_bv_{backend,frontend}.py` — o PDR didático correspondente para booleanos e *bit-vectors*

Para abrir um notebook e correr os testes:

```bash
pip install marimo z3-solver pysmt pytest
marimo edit cap4/cap4_1_mc_interpolantes_frontend.py   # interface
pytest cap4/cap4_1_mc_interpolantes_backend.py         # testes de um notebook
pytest cap4/*_backend.py                               # testes de toda a pasta
```
