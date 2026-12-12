# Capítulo 4 — Verificação de Modelos baseada em SAT

Notebooks [marimo](https://marimo.io) com os algoritmos e exemplos do Capítulo 4.
Dependências: `marimo`, `z3-solver` (e `pysmt`, opcional, para uma célula do primeiro notebook).
Cada parte lista o material relevante para o respetivo texto, para que se possa estudar uma parte de cada vez; por isso alguns notebooks aparecem em mais do que uma parte.

### 1.ª parte — SAT *model-checking*, interpolantes e invariantes
- `cap4_1_notacao_sat.py` — $\mathsf{SAT}$ e $\mathsf{SAT}^+$, tautologias e contra-exemplos; a notação "livre de variáveis": operador $\mathsf{next}$ determinístico, $P'$, $\mathsf{top}$, potências $T^n$ e $P^n$; indução e $k$-indução só com invocações de $\mathsf{SAT}$ (*Exemplo 1*); `Symbol` *versus* `FreshSymbol`
- `cap4_1_acessibilidade.py` — SFOTS $\langle X,I,T,E\rangle$, estados acessíveis e inseguros, o dual $\Sigma^\top$ com $B\equiv T^{-1}$; $R_n$, $U_m$ e a *query* $Q_{n,m}$ (tabela de BMC e contra-exemplos); invariantes de $T$ e de $B$
- `cap4_1_interpolantes_invariantes.py` — interpolantes de Craig (mais forte, mais fraco e via CHC/Spacer) e a sua verificação; interpolantes de $Q_{n,m}$ como aproximações superiores; invariantes simples, $k$-invariantes, relativos e $n$-ários
- `cap4_1_mc_interpolantes.py` — o algoritmo de *model-checking* com interpolantes e invariantes (passos 1–6 e a rotina do majorante $S$), com registo passo a passo, verificação independente do certificado e comparação dos três métodos de interpolação
- `cap4_1_mc_heuristica.py` — escolha, em cada ciclo, entre o interpolante mais forte (para a frente, $n+1$) e o mais fraco (para trás, $m+1$): porque é que estão acoplados aos índices, uma heurística de custo-benefício (amostragem de Thompson e tendência das fronteiras), dois sistemas novos que separam as duas direções e a comparação dos resultados; comparação com o PDR de `pdr_lia.py` e com o Spacer (generalização dos lemas, as duas direções numa só pesquisa, custo dos contra-exemplos longos); importa as definições de `cap4_1_mc_interpolantes.py` e de `pdr_lia.py`

### 2.ª parte — transformadores de predicados, CFAs e PDR
- `cap4_3_chc_transformadores.py` — as secções sobre transformadores: $wp$, $sp$, $pre$, $post$ e as conexões de Galois; formas fechadas (atribuição, guarda, escolha, *havoc*); acessibilidade e segurança via $sp^*(I)$ e $pre^*(E)$; as representações de um CFA orientadas às pré-condições ($Q_\ell$, com $wp$) e às pós-condições ($P_\ell$, com $sp$)
- `chc_multiplicacao_overflow_a_priori.py` — o exemplo A, "Multiplicação de inteiros com erros": o CFA, as duas representações (orientadas às pré- e às pós-condições) e a verificação da correção parcial; o CFA tem o teste de *overflow* feito *a priori* (ramo `do → error`) e as representações são codificadas como sistemas de CHCs, o que só é apresentado na 3.ª parte
- `chc_multiplicacao_bv6.py` — idem, com `BitVec` de 6 bits (o Spacer esgota o limite de tempo)
- `CHC_multiplicacao.xlsx` — folha de cálculo com o resumo dos resultados do exemplo da multiplicação
- `pdr_lia.py` — o algoritmo PDR: frames, obrigações de prova, bloqueio de cubos e propagação; o texto apresenta o PDR proposicional, o notebook generaliza-o a inteiros (LIA) sobre CHCs

O exemplo B ($\Sigma$-Protocol) não tem notebook.

### 3.ª parte — Cláusulas de Horn com Restrições (CHCs)
- `cap4_3_chc_exemplos.py` — definição e classificação de CHCs (facto, regra, objetivo, linear); *Exemplo A* (correção parcial), *Exemplo B* (invariantes de ciclos *while*, incluindo a inicialização errada) e *Exemplo C* (interpolante de Craig por redução a CHC)
- `cap4_3_chc_transformadores.py` — CHCs e transformadores $wp$, $sp$, $pre$, $post$ (conexões de Galois, formas fechadas); os dois sistemas de CHCs para segurança e os pontos fixos $sp^*(I)$ e $pre^*(E)$; o que uma CHC não exprime; os dois sistemas de CHCs de um CFA ($P_\ell$ e $Q_\ell$); o PDR visto pelos transformadores (MBP)
- `barqueiro.py` — o problema do barqueiro: BMC e alcançabilidade com CHCs (Spacer)
- `chc_multiplicacao_overflow_a_priori.py` — CHCs para a multiplicação de inteiros com erros (verificação de um modelo candidato)
- `chc_multiplicacao_bv6.py` — idem, com `BitVec` de 6 bits
- `CHC_multiplicacao.xlsx` — tabela de apoio ao exemplo da multiplicação
- `pdr_lia.py` — um PDR didático sobre CHCs com aritmética linear de inteiros

Para abrir um notebook:

```bash
pip install marimo z3-solver pysmt
marimo edit cap4/cap4_1_mc_interpolantes.py
```
