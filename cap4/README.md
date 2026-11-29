# Capítulo 4 — Verificação de Modelos baseada em SAT

Notebooks [marimo](https://marimo.io) com os algoritmos e exemplos do Capítulo 4.
Dependências: `marimo`, `z3-solver` (e `pysmt`, opcional, para uma célula do primeiro notebook).

### 1.ª parte — SAT *model-checking*, interpolantes e invariantes
- `cap4_1_notacao_sat.py` — $\mathsf{SAT}$ e $\mathsf{SAT}^+$, tautologias e contra-exemplos; a notação "livre de variáveis": operador $\mathsf{next}$ determinístico, $P'$, $\mathsf{top}$, potências $T^n$ e $P^n$; indução e $k$-indução só com invocações de $\mathsf{SAT}$ (*Exemplo 1*); `Symbol` *versus* `FreshSymbol`
- `cap4_1_acessibilidade.py` — SFOTS $\langle X,I,T,E\rangle$, estados acessíveis e inseguros, o dual $\Sigma^\top$ com $B\equiv T^{-1}$; $R_n$, $U_m$ e a *query* $Q_{n,m}$ (tabela de BMC e contra-exemplos); invariantes de $T$ e de $B$
- `cap4_1_interpolantes_invariantes.py` — interpolantes de Craig (mais forte, mais fraco e via CHC/Spacer) e a sua verificação; interpolantes de $Q_{n,m}$ como aproximações superiores; invariantes simples, $k$-invariantes, relativos e $n$-ários
- `cap4_1_mc_interpolantes.py` — o algoritmo de *model-checking* com interpolantes e invariantes (passos 1–6 e a rotina do majorante $S$), com registo passo a passo, verificação independente do certificado e comparação dos três métodos de interpolação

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
