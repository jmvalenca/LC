# Capítulo 4: SAT - Verificação de Modelos 3ª parte

# Cláusulas de Horn com Restrições (CHCs)
| Esta secção é baseada nos textos *The Science, Art and Magic of Constrained Horn Clauses* , de Arie Gurfinkel e Nikolaj Bjorner, e *Inductive Approach to Spacer* , de ** Takeshi Tsukada e Hiroshi Unno*.* <br>[*Ver os manuscritos aqui.*](/scl/fo/u1a7creidg5weq4iylksj/ANJTg7_45lxQzC3t7aiX1AI?rlkey=9zntx87t58rj77dr9o444psgh&st=oj9h9dql&dl=0) |


“Constrained Horn Clauses” (CHCs) são uma extensão de SMTs da Lógica de 1ª Ordem que, 

    - para além das variáveis que são entidades de ordem zero (isto é, variáveis que tomam valores nas teorias de base como `Bool`, `Int`, `BitVec`, `Arrays` …) , usam também variáveis que tomam valores em predicados: por simplicidade vamos designar estas entidades como “variáveis de predicado”.
    - permitem certas formas de quantificação sobre variáveis de ordem zero.

Sintaticamente formam-se CHCs a partir dos seguintes elementos sintáticos

    - Uma teoria base $$\,\mathcal{T}\,$$  (inteiros, booleanos, vetores de bits, etc…)
    - Variáveis $$\,\upsilon\,$$ de ordem zero que tomam valores em $$\,\mathcal{T}\,$$
    - Termos de base  $$\,t(\upsilon)\,,\,s(\upsilon)\,$$  e predicados de base não quantificados $$\,\varphi(\upsilon)\;$$ na teoria $$\,\mathcal{T}\,$$ 
    - Variáveis $$\,\mathsf{p},\mathsf{q},\cdots$$  instanciáveis com predicados  que se aplicam a  termos  $$\,t(\upsilon)\,$$. 
        A aplicação do predicado $$\,\mathsf{p}\,$$ a  termos $$\,t(\upsilon)\,$$ é aqui representada por
                                                     $$\mathsf{p}[\,t(\upsilon)\,]$$


----------
              

Uma  **Constrained Horn Clause (**CHC) de ordem$$\,n\geq 0\,$$ é a entidade sintática 

                    $$\; \forall\,\upsilon\,\centerdot\,\left(\varphi(\upsilon)\,\land\,\mathsf{p}_{n-1}[t_{n-1}(\upsilon)]\,\land\cdots\land\,\mathsf{p}_{0}[t_{0}(\upsilon)]\;\rightarrow\; \mathsf{h} \right)\;$$

em que:

    - $$\quad\mathsf{h}\;$$ tem a forma $$\;\bot\;$$ ou então  a forma $$\;\mathsf{q}[s(\upsilon)]\;$$
    - $$\quad\mathsf{p_{n-1},\cdots,p_0}\;\text{e}\;\mathsf{q}\;$$  são  variáveis instanciáveis com predicados não quantificados
    - $$\quad t_{n-1}(\upsilon),\cdots,t_0(\upsilon),s(\upsilon)\;$$são termos de base,
    - $$\quad\varphi(\upsilon)\;$$é um predicado não quantificado.
    

Em particular:

    - Quando  $$\,\mathsf{h}\,\neq\,\bot\;$$, a  CHC designa-se por **regra**.
    - Quando   $$\,\mathsf{h}\,=\,\bot\,$$, a CHC designa-se por **objetivo** (“goal”).
    - Quando $$\,n = 0\,$$ e $$\,h\neq\bot\;$$, a CHC designa-se por **facto**.
    - Quando $$\,n\leq 1\,$$  , a CHC diz-se **linear** .  Uma CHC linear pode ser tanto uma regra como um objetivo e assume uma das formas
                     $$\forall\,\upsilon\,\centerdot\,(\varphi(\upsilon)\,\land\,\mathsf{p}[t(\upsilon)]\;\rightarrow\; \mathsf{h})\qquad\text{ou}\qquad\forall\,\upsilon\,\centerdot\,(\varphi(\upsilon)\;\rightarrow\; \mathsf{h})$$
        com $$\;\mathsf{h}\,\equiv\,\mathbf{\bot}$$  ou então  $$\;\mathsf{h}\;\equiv\;\mathsf{q}[s(\upsilon)]$$ .
----------

       
Usando exclusivamente CHCs lineares é possível, como veremos nesta secção, estender o algoritmo PDR (“Property Directed Reachability”) definido originalmente para máquinas com espaço de estados finitos para espaços de estado infinitos.


> O problema SAT em CHCs consiste em decidir se, dado um conjunto finito $$\,\Gamma\,$$  destas cláusulas, existe uma interpretação das  variáveis de predicado tal que todas as cláusulas $$\,f\in\Gamma\,$$ são  válidas em $$\;\mathcal{T}\;$$.

O tipo de aplicações onde o problema SAT em CHCs é diretamente usado inclui a verificação das *propriedades de segurança* em programas imperativos com ciclos *while* ou  *propriedades de animação* neste tipo de programas usando funções de “ranking”. Esta abordagem pode ser estendida para verificação do mesmo tipo de propriedades em outros autómatos. 

Dada a importância deste tipo de aplicações existe um grande esforço para construção de algoritmos de SAT CHC eficientes. O algoritmo que correntemente é mais usado é o  “Spacer” que está implementado como um “solver” específico dentro do Z3. 


### Exemplo A: Correção parcial

O seguinte exemplo ilustra o uso do algoritmo Spacer em Z3 para verificar a condição: ao longo do programa a variável $$\,\mathsf{x}\,$$ é sempre não-negativa; no fim $$\,\mathsf{x}\,$$ é nulo.


    assume x > 0
    on  : while x > 0 
            x = x - 1
    ~on : stop 


    from z3 import *
    
    # variáveis e constante de ordem zero
    x , x_   = Ints('x x_')         
    on , on_ = Bools('on on_')
    xs   = [x , on]
    xs_  = [x_ , on_]
    absurd = BoolVal(False)
    
    # SFOTS
    init   = And(0 < x, on)
    t0     = And(on , x > 0  , x_ == x - 1 , on_ == on)
    t1     = And(on , x == 0 , x_ == x , on_ == Not(on))
    trans  = Or(t0 , t1)
    error  = And( x != 0 , Not(on))
    
    # Variável de predicado e suas instanciações 'antes' e 'depois' das transições
    Inv   = Function('inv', IntSort(), BoolSort(), BoolSort())   
    pre   = Inv(*xs)
    pos   = Inv(*xs_)
    
    # CHCs
    chc0 = ForAll(xs , Implies(init , pre))
    chc1 = ForAll(xs + xs_ , Implies(And(pre, trans), pos))
    chc2 = ForAll(xs , Implies(And(pre , error), absurd))
    
    # Solver 
    s   = SolverFor('HORN')         # novo solver para usar o algoritmo Spacer
    s.add([chc0, chc1, chc2])       # adicionar as restrições ao solver
    if s.check() == sat:            # SAT e imprimir resultado
        print(s.model().eval(pre))
    


    # resultado
    And(Not(x <= -1), Or(on, Not(x >= 1)))



### Exemplo B:  Invariantes de ciclos *while*

Uma das aplicações mais simples das CHCs é a procura de invariantes de ciclos. Considere-se um programa imperativo cíclico da forma


                           $$\mathit{W}\;\equiv\;\mathsf{assume}\,\phi\;\;;\;\;\mathsf{while}\;\,b\;\,\mathsf{do}\,\;S\;\,\mathsf{od}\;;\;\mathsf{assert}\;\varphi$$

Este programa é parcialmente correto se existir um predicado $$\,\theta\,$$ que verifique as três condições seguintes.

1. **Inicialização:** $$\;\phi \,\to\, \theta\;$$  é tautologia. 
    O invariante tem de valer à entrada do ciclo, quer o ciclo execute ou não.
2. **Preservação:** $$\;\theta \,\land\, b\,\land\,\mathsf{T}_S\;\to\;\theta'$$   é tautologia. 

    Aqui  $$\;\mathsf{T}_S\;$$ é a relação de transição associada ao corpo do ciclo. 

3. **Utilidade:** $$\;\theta \,\land\,\neg\,b  \;\to\;\varphi\;$$ é tautologia.
     À saída do ciclo, o invariante garante a pós-condição.

Um predicado $$\;\theta\;$$ nestas condições designa-se por **invariante do ciclo**.

Seja $$\,x\,$$ o vetor das variáveis de estado e trate-se $$\,\theta\,$$ como variável de predicado. As condições escrevem-se então como um sistema linear de CHCs:

-  $$\;\forall\,x\,\centerdot\,\phi(x)\;\to\;\theta(x)$$
-  $$\;\forall\,x,x'\,\centerdot\,\theta(x)\,\land\, b(x)\,\land\, \mathsf{T}_S(x,x')\;\to\;\theta(x')\;$$
- $$\;\forall\,x\,\centerdot\,\theta(x)\,\land\, \neg\,b(x)\,\land\,\neg\,\varphi(x)\;\to\;\bot$$

Se a teoria base onde estão escritos $$\;\varphi\,,\,\phi\,,\,b\,,\,\mathsf{T}_S\;$$ for suportada pelo Spacer, o Z3 procura decidir se existe um invariante. Quando existe, devolve-o.

| *Condição de inicialização***.** Pode parecer natural escrever $$\;\phi\land b\,\to\,\theta\;$$, isto é, exigir o invariante apenas quando se entra no corpo. Essa versão não é correta. Se $$\;\phi\,\land\,\neg\,b\;$$ for satisfazível, o ciclo pode não executar nenhuma vez, e nenhuma das condições garante $$\,\varphi\,$$ nesse caso. O último teste do código abaixo mostra um programa errado que essa versão aceitaria como correto. |


**Exemplo concreto:**

    assume n ≥ 0 ∧ i = 0 ∧ s = 0
    while i < n do
        s := s + 2 ; i := i + 1
    od
    assert s = 2·n

O invariante esperado é s = 2·i ∧ i ≤ n.

O exemplo em  Spacer/Z3


    from z3 import *
    
    def invariante(phi, b, T, post, xs, xs_):
        """Procura um invariante para: assume phi; while b do S od; assert post.
           T é a relação de transição do corpo S sobre (xs, xs_)."""
        Inv = Function('inv', *[v.sort() for v in xs], BoolSort())
        pre, pos = Inv(*xs), Inv(*xs_)
        chc0 = ForAll(xs, Implies(phi, pre))                         # inicialização
        chc1 = ForAll(xs + xs_, Implies(And(pre, b, T), pos))        # preservação
        chc2 = ForAll(xs, Implies(And(pre, Not(b), Not(post)),
                                  BoolVal(False)))                   # utilidade
        s = SolverFor('HORN')
        s.add(chc0, chc1, chc2)
        r = s.check()
        return r, (s.model().eval(pre) if r == sat else None)
    
    # variáveis de estado
    n, i, s    = Ints('n i s')
    n_, i_, s_ = Ints('n_ i_ s_')
    xs, xs_ = [n, i, s], [n_, i_, s_]
    
    # o programa
    phi = And(n >= 0, i == 0, s == 0)
    b   = i < n
    T   = And(s_ == s + 2, i_ == i + 1, n_ == n)
    
    # 1. programa correto: sat, com um invariante equivalente a s = 2i ∧ i ≤ n
    print(invariante(phi, b, T, s == 2*n, xs, xs_))
    
    # 2. pós-condição falsa: unsat (não existe invariante)
    print(invariante(phi, b, T, s == 2*n + 1, xs, xs_))
    
    # 3. pré-condição n ≤ 0: com n < 0 o ciclo não executa e s = 0 ≠ 2n
    #    a formulação correta responde unsat;
    #    com a formulação errada (phi ∧ b → inv) basta inv = False e a resposta seria sat
    phi2 = And(n <= 0, i == 0, s == 0)
    print(invariante(phi2, b, T, s == 2*n, xs, xs_))
----------
### Exemplo C:  **Interpolante de Craig**

Outra aplicação simples das CHCs, em SMTs adequadas, é a procura de um *interpolante de Craig*  para dois predicados $$\;A(x,w)\;$$ e $$\;B(y,w)\;$$ que verifiquem

                        $$\forall\,x,w,y\,\centerdot\,A(x,w)\,\land\,B(y,w)\;\rightarrow\;\bot$$

O interpolante de Craig é um predicado  $$\;C(w)\;$$ que depende apenas das variáveis que são comuns a $$\,A\,$$ e a $$\,B\,$$ e que verifica duas condições definidoras

    - $$\quad\forall\,x,w\,\centerdot A(x,w)\;\rightarrow\;C(w)\,$$
    - $$\quad\forall\,y,w\,\centerdot\,C(w)\,\land\,B(y,w)\;\rightarrow\;\bot$$

Estas condições têm a forma de CHCs que podem ser codificadas em Z3 se a teoria de base for adequada.

O seguinte código ilustra a utilização do algoritmo Z3 Spacer na procura dos interpolantes. O programa usa a função auxiliar  `free_vars` para extrair as variáveis livres de um termo Z3 qualquer.


    from z3 import *
    
    #Returns the set of all  uninterpreted constants in a formula
    
    def free_vars(fml):
        seen, vars = set(), set()
        def fv(f):
            if f in seen:
                return
            seen.add(f)
            if is_app(f):
                if f.num_args() == 0 and f.decl().kind() == Z3_OP_UNINTERPRETED:
                    vars.add(f)          # constante não interpretada: x, a, ...
                for ch in f.children():  # desce sempre, mesmo em f(x)
                    fv(ch)
            elif is_quantifier(f):
                fv(f.body())
        fv(fml)
        return vars
    
    #Binary Craig Interpolation by reduction to CHC
    def interpolate(A, B):
        As = free_vars(A)
        Bs = free_vars(B)
        shared = [s for s in As & Bs ]
        
        Itp = Function('Itp', [s.sort() for s in shared] + [BoolSort()])
        C  = Itp(shared)
        # rules defining the interpolant
        chc0 = ForAll([a for a in As], Implies(A, C))
        chc1 = ForAll([b for b in Bs], Implies(And(C, B), BoolVal(False)))
        
        solver = SolverFor('HORN')
        solver.add([chc0, chc1])
        r = solver.check()
        return r, (solver.model().eval(C) if r == sat else None)
    

O interpolante assim construído pode ser uma fórmula quantificada. Por exemplo `interpolate(And(x<a, a<y), And(y<b, b<x))` devolve o par  `(sat,∃k·(x < k ∧ k < y))`.
Por vezes isto é uma limitação. 
É preciso ter em atenção que, se algum dos “inputs” da função `interpolate` contiver funções não-interpretadas, o resultado é quase sempre `unknown`.

## CHCs e Verificação de Programas

O uso  das CHCs na verificação de propriedades de correção e de segurança de programas é a sua aplicação por excelência. A pasta [CHC](/scl/fo/elu5trdg9t5pwzfpoa1xv/AK9aIKx1UYBg9npynmGf4fQ?rlkey=54u0g7ll72bb6ucrc5bpd8jfg&st=n2y4h70b&dl=0) contém o conjunto de documentos de referência que discutem este tipo de aplicações. De destacar os artigos

    - “Horn Clause Solvers for Program Verification” *N. Bjorner et al*
    - “Interpolating Strong Induction” *H. Govind et al* 
    - “SMT-based Model Checking for Recursive Programs” *A. Komuravelli et al*

Nesta secção vamos apresentar algumas abordagens.


## CHCs e CFAs

Na 2ª parte deste capítulo ([+Capítulo 4: Verificação de Modelos baseada em SAT (2ª parte)](https://paper.dropbox.com/doc/Capitulo-4-Verificacao-de-Modelos-baseada-em-SAT-2-parte-6b6dEjvpaKIYLiRHZ80M7) ) apresentámos uma formalização genérica para a representação de um CFA. Vimos  nesse documento três variantes de uma mesma abordagem baseada na definição do comportamento dos locais como relações de transição, alocação a cada local de uma pré-condição e de uma pós-condição.
No [repositório seguinte](https://github.com/jmvalenca/LC.git) estão colocadas as duas últimas variantes desta implementação e no arquivo `CHC_multiplicacao.xlsx`  está uma folha de cálculo com o resumo dos resultados alcançados. Convém destacar 

    - O CFA está alterado para ter uma verificação *a priori* da eventualidade de ‘overflow’. Por isso se removeu o teste do overflow dos ramos `even → error` e `odd → error` transferindo-o para um ramo `do → error`.
    - Porque a SMT com `BitVec` é decidível, tentou-se uma solução `BitVec` com 6 bits (equiv. a  $$\,L=2^6-1\,$$). No entanto não se consegue chegar a uma solução porque os limites de tempo são ultrapassados.
    - Para usar maiores limites, nomeadamente $$\,L=2^{16}-1\,$$, temos de usar variáveis inteiras e suporte para algumas operações não-lineares. Dado que a SMT  “Non-linear Integer Arithmetic” (NIA) não é decidível há necessidade de verificar cada uma das CHCs com um invariante reforçado: é proposto um modelo que é depois verificado pelo Z3. O seguinte texto é extraído diretamente do Claude e explica este mecanismo.

A verificação do modelo candidato substitui a pesquisa do Spacer por uma prova direta. Em vez de pedir ao solver que encontre uma interpretação das incógnitas `P_ℓ` (ou `Q_ℓ`),  dá-se essa interpretação. Depois o Z3 prova que, com ela, cada CHC é uma fórmula válida. Se todas forem válidas, a interpretação é um modelo do sistema, i.e.  o CFA é parcialmente correto e seguro.

### A interpretação candidata

Um sistema de CHCs é satisfazível se existir uma interpretação das variáveis de predicado (P_ℓ ou Q_ℓ) que torne cada cláusula válida na teoria T. Tal interpretação chama-se **modelo**. Num CFA, um modelo atribui a cada local ℓ uma asserção P_ℓ sobre o estado, e essa família é uma anotação indutiva no sentido de Floyd–Hoare. O Spacer constrói essa anotação por pesquisa, acumulando lemas.
Quando a teoria é indecidível, como NIA, a pesquisa pode não terminar. A alternativa é **propor** a interpretação e pedir ao solver apenas que a **verifique**. Uma **interpretação candidata** M é uma escolha concreta de fórmulas M(P_ℓ) para cada local.
**Verificação.** Substitui-se cada P_ℓ por M(P_ℓ) em todas as CHCs. Cada cláusula passa a ser uma fórmula sem incógnitas, ∀v · C_M(v), e é válida sse ¬C_M(v) for insatisfazível. Isto é um problema SMT sem quantificadores, muito mais simples para o Z3 do que a pesquisa do Spacer. Mesmo em NIA, onde o Z3 não é completo, resolve-se em geral depressa.

**Interpretação dos resultados:**
Duas situações são possíveis

- **Todas as cláusulas válidas:** M é um modelo, logo o CFA é parcialmente correto e seguro. O local `error` fica com P_error := False, o que diz que é inalcançável.
- **Alguma cláusula falha:** o Z3 devolve um contraexemplo à indução, ou seja, um estado que satisfaz a hipótese da cláusula mas não a conclusão. Isto **não** prova que o programa está errado. Mostra apenas que M não serve: ou é demasiado fraco e falta reforçá-lo, ou o contraexemplo é alcançável e o erro é real. Decidir entre os dois exige análise adicional, por exemplo BMC a partir do estado inicial.

**Construção de M.** Parte-se do invariante do ciclo, aqui z + x·y = a·b. A cada local junta-se o que se sabe à entrada: as guardas das transições que lá chegam e as condições necessárias para excluir o erro.

    base     := a·b ≤ L ∧ x ≥ 0 ∧ y ≥ 0 ∧ z ≥ 0 ∧ z + x·y = a·b
    P_system := True
    P_do     := base
    P_even   := base ∧ y ≠ 0 ∧ even(y) ∧ 2x ≤ L
    P_odd    := base ∧ odd(y) ∧ x + z ≤ L
    P_stop   := base ∧ y = 0          (logo z = a·b)
    P_error  := False

As condições de não-negatividade são essenciais. Sem elas, a cláusula do → error falha: por exemplo, com y = 3, x = −5 e z = a·b + 15, tem-se x + z > L.

**Código.** As CHCs geram-se uma única vez, parametrizadas pela interpretação dos predicados. A mesma função serve o Spacer e a verificação.


    from z3 import *
    
    L = 2**16 - 1
    a, b, x, y, z = Ints('a b x y z')
    a_, b_, x_, y_, z_ = Ints('a_ b_ x_ y_ z_')
    V, V_ = [a, b, x, y, z], [a_, b_, x_, y_, z_]
    LOCS = ['system', 'do', 'even', 'odd', 'stop', 'error']
    even = lambda t: t % 2 == 0
    odd  = lambda t: t % 2 == 1
    
    def frame(*mudam):            # variáveis que não mudam ficam iguais
        return And([v_ == v for v, v_ in zip(V, V_) if v not in mudam])
    
    # arestas do CFA: (origem, destino, relação de transição)
    ARESTAS = [
      ('system','do',   And(a >= 0, b >= 0, a*b <= L,
                            x_ == a, y_ == b, z_ == 0, a_ == a, b_ == b)),
      ('do','stop',     And(y == 0, frame())),
      ('do','even',     And(y != 0, even(y), 2*x <= L, frame())),
      ('do','odd',      And(odd(y), x + z <= L, frame())),
      ('do','error',    And(Or(And(y != 0, even(y), 2*x > L),
                               And(odd(y), x + z > L)), frame())),
      ('even','do',     And(x_ == 2*x, y_ == y / 2, frame(x, y))),
      ('odd','do',      And(z_ == z + x, y_ == y - 1, frame(y, z))),
    ]
    
    def chcs(P):
        """P: local -> função (lista de variáveis) -> BoolRef.
           Devolve os corpos das CHCs, sem quantificadores."""
        cs = \[(f'init→system', P['system'\](V))]
        for o, d, T in ARESTAS:
            cs.append((f'{o}→{d}', Implies(And(P\[o\](V), T), P\[d\](V_))))
        cs.append(('error→⊥', Not(P\['error'\](V))))
        cs.append(('stop→post', Implies(P\['stop'\](V), z == a*b)))
        return cs
    
    # (a) pesquisa com o Spacer
    def spacer():
        F = {l: Function('P_'+l, *[IntSort()]*5, BoolSort()) for l in LOCS}
        P = {l: (lambda f: lambda vs: f(*vs))(F[l]) for l in LOCS}
        s = SolverFor('HORN')
        for _, c in chcs(P):
            s.add(ForAll(V + V_, c))
        return s.check()
    
    # (b) verificação de uma interpretação candidata
    def modelo_candidato():
        def base(vs):
            a, b, x, y, z = vs
            return And(a*b <= L, x >= 0, y >= 0, z >= 0, z + x*y == a*b)
        return {
          'system': lambda vs: BoolVal(True),
          'do':     base,
          'even':   lambda vs: And(base(vs), vs[3] != 0, even(vs[3]), 2*vs[2] <= L),
          'odd':    lambda vs: And(base(vs), odd(vs[3]), vs[2] + vs[4] <= L),
          'stop':   lambda vs: And(base(vs), vs[3] == 0),
          'error':  lambda vs: BoolVal(False),
        }
    
    def verifica(P, timeout_ms=60000):
        ok = True
        for nome, c in chcs(P):
            s = Solver(); s.set('timeout', timeout_ms)
            s.add(Not(c))
            r = s.check()
            if r == unsat:
                print(f'{nome:12} válida')
            else:
                ok = False
                print(f'{nome:12} {r}', s.model() if r == sat else '')
        return ok
    
    print('modelo' if verifica(modelo_candidato()) else 'não é modelo')




## CHCs e Transformadores de Predicados

Na 2ª parte deste capítulo o comportamento de um SFOTS  

                        $$\;\Sigma\,\equiv\,\langle\,\mathsf{X}\,,\,\mathsf{I}\,,\,\mathsf{T}\,,\,\mathsf{E}\,\rangle\;$$ 

foi descrito por quatro transformadores de predicados: $$\, \,\mathsf{wp}_\Sigma\,\,$$, $$\,\mathsf{sp}_\Sigma \,$$ e os duais $$\,\mathsf{pre}_\Sigma\,$$, $$\,\mathsf{post}_\Sigma\ \,$$. Nesta secção mostra-se que as CHCs lineares são outra forma de escrever as mesmas condições: uma CHC é uma desigualdade entre transformadores de predicados em que o quantificador escondido no transformador passou para o prefixo da cláusula.

**A cláusula de transição**
Recorde-se a propriedade que define $$\,\mathsf{wp}_\Sigma\;$$ e $$\; \mathsf{sp}_\Sigma\;$$.  Para todos os predicados $$\;\mathsf{P}\,,\,\mathsf{Q} \;$$as três asserções seguintes são equivalentes:

1. $$\;\mathsf{P}\,\to\,\mathsf{wp}_\Sigma(\mathsf{Q})\;$$é tautologia;
2. $$\; \mathsf{sp}_\Sigma(\mathsf{P})\,\to\,\mathsf{Q}\;$$ é tautologia;
3. $$\;\forall\,\mathsf{X},\mathsf{X}'\,\centerdot\,\left(\mathsf{T}(\mathsf{X},\mathsf{X}')\,\land\,\mathsf{P}(\mathsf{X})\;\rightarrow\;\mathsf{Q}(\mathsf{X}')\right)\;$$é válida.

Se $$\;\mathsf{P}\;$$ e $$\;\mathsf{Q} \;$$ forem substituídos por variáveis de predicado $$\;\mathsf{p}\,,\,\mathsf{q} \;$$, a asserção 3. é uma CHC linear, com restrição  $$\;\varphi\equiv\mathsf{T}\;$$;  i.e. tem a forma $$\;\forall\,\mathsf{X},\mathsf{X}'\,\centerdot\,\left(\mathsf{T}(\mathsf{X},\mathsf{X}')\,\land\,\mathsf{p}[\mathsf{X}]\;\rightarrow\;\mathsf{q}[\mathsf{X}']\right) \;$$.

As asserções 1. e 2. não são CHCs, porque a incógnita aparece dentro de um quantificador

    - $$\;\mathsf{wp}_\Sigma(\mathsf{q})\equiv\forall Z\centerdot\mathsf{T}[\mathsf{X}'/Z]\to\mathsf{q}[Z]\quad$$   ,   
    - $$\; \mathsf{sp}_\Sigma(\mathsf{p})\equiv\exists Z\centerdot\mathsf{T}^{-1}[\mathsf{X}'/Z]\land\mathsf{p}[Z]\;$$ 

A cláusula 3. diz o mesmo sem esse quantificador interno: um  $$\,\exists\,$$ no antecedente de uma implicação, ou um $$\;\forall\;$$no consequente, é um  $$\;\forall\;$$ no prefixo.
O mesmo vale para os duais. As três asserções seguintes são equivalentes:

1. $$\;\mathsf{pre}_\Sigma(\mathsf{Q})\,\to\,\mathsf{P}\;$$ é tautologia;
2. $$\;\mathsf{Q}\,\to\,\mathsf{post}_\Sigma(\mathsf{P})\;$$é tautologia;
3. $$\;\forall\,\mathsf{X},\mathsf{X}'\,\centerdot\,\left(\mathsf{T}(\mathsf{X},\mathsf{X}')\,\land\,\mathsf{Q}(\mathsf{X}')\;\rightarrow\;\mathsf{P}(\mathsf{X})\right)\;$$ é válida.

A cláusula é a anterior com os papéis de $$\,\mathsf{X}\,$$  e $$\,\mathsf{X}'\,$$ trocados. Isto é a cláusula de transição do sistema dual $$\;\Sigma^\top\,$$. Resumindo:

| cláusula de Horn                                                            | com $$\mathsf{sp}$$ /$$\mathsf{pre}$$            | com $$\,\mathsf{wp}\,$$ / $$\mathsf{post}$$       |
| --------------------------------------------------------------------------- | ------------------------------------------------ | ------------------------------------------------- |
| $$\mathsf{T}\land\mathsf{p}[\mathsf{X}]\rightarrow\mathsf{q}[\mathsf{X}']$$ | $$\mathsf{sp}_\Sigma(\mathsf{p})\to\mathsf{q}$$  | $$\mathsf{p}\to\mathsf{wp}_\Sigma(\mathsf{q})$$   |
| $$\mathsf{T}\land\mathsf{q}[\mathsf{X}']\rightarrow\mathsf{p}[\mathsf{X}]$$ | $$\mathsf{pre}_\Sigma(\mathsf{q})\to\mathsf{p}$$ | $$\mathsf{q}\to\mathsf{post}_\Sigma(\mathsf{p})$$ |

Cada linha é uma conexão de Galois da 2ª parte. A cláusula de Horn não escolhe um sentido: a mesma cláusula lê-se "para a frente", com $$\,\mathsf{sp}\,$$ , ou "para trás", com $$\,\mathsf{wp} \,$$.

Quando o transformador tem uma forma fechada, a cláusula simplifica-se e aparece a aplicação de predicados a termos, $$\,\mathsf{q}[t(\upsilon)]\,$$ , prevista na definição de CHC:


- **Atribuição** ****$$\;\,\mathsf{X}\gets e(\mathsf{X})\,$$: como $$\,\mathsf{wp}(\mathsf{Q})\equiv\mathsf{Q}[\mathsf{X}/e(\mathsf{X})]\,$$ ,  a cláusula é
                                 $$\;\forall\,\mathsf{X}\,\centerdot\,\left(\mathsf{p}[\mathsf{X}]\,\rightarrow\,\mathsf{q}[e(\mathsf{X})]\right)$$
- **Guarda** $$\;\mathsf{G}\land\mathsf{S}\;$$: a guarda junta-se à restrição, 
                              $$\;\;\mathsf{G}(\mathsf{X})\land\mathsf{S}(\mathsf{X},\mathsf{X}')\land\mathsf{p}[\mathsf{X}]\rightarrow\mathsf{q}[\mathsf{X}']$$ 
- **Escolha** ****$$\;\,\mathsf{T}_0\,\|\,\mathsf{T}_1\,$$: uma cláusula para cada $$\;\,\mathsf{T}_i\,$$ , com a mesma cabeça. É a regra 
                                $$\;\,\mathsf{sp}_\mathsf{T}\equiv\mathsf{sp}_{\mathsf{T}_0}\lor\mathsf{sp}_{\mathsf{T}_1}$$
- **Havoc**: $$\;\;\forall\,\mathsf{X},a\,\centerdot\,\left(\mathsf{p}[\mathsf{X}]\,\rightarrow\,\mathsf{q}[a]\right)$$ , que é  $$\;\,\mathsf{p}\to\forall a\centerdot\mathsf{q}[\mathsf{X}/a]$$

**Segurança: os dois sistemas de CHCs**

Na 2ª parte viu-se que $$\,\Sigma\,$$ é seguro se existir um predicado $$\,\,\mathsf{R}\,$$ que sobre-aproxima $$\,\,\mathsf{sp}^\ast_\Sigma(\mathsf{I})\,$$, é indutivo e não interseta $$\,\,\mathsf{E}\,$$ . Com $$\,\,\mathsf{R}\,$$  como incógnita, as três condições são um sistema linear de CHCs: um facto, uma regra e um objetivo.

| condição da 2ª parte                             | CHC                                                                                                                                                       |
| ------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| $$\mathsf{I}\to\mathsf{R}$$                      | $$\forall\,\mathsf{X}\centerdot\left(\mathsf{I}(\mathsf{X})\rightarrow\mathsf{R}[\mathsf{X}]\right)$$                                                     |
| $$\mathsf{sp}_\Sigma(\mathsf{R})\to\mathsf{R}$$  | $$\forall\,\mathsf{X},\mathsf{X}'\centerdot\left(\mathsf{T}(\mathsf{X},\mathsf{X}')\land\mathsf{R}[\mathsf{X}]\rightarrow\mathsf{R}[\mathsf{X}']\right)$$ |
| $$\mathsf{R}\land\mathsf{E}\;$$ é insatisfazível | $$\forall\,\mathsf{X}\centerdot\left(\mathsf{R}[\mathsf{X}]\land\mathsf{E}(\mathsf{X})\rightarrow\bot\right)$$                                            |

É o sistema usado nos exemplos A e B e no problema do barqueiro que veremos na secção seguinte. 

Em alternativa pode usar-se $$\;\,\mathsf{U}\,\;$$  uma sobre-aproximação indutiva de $$\;\,\mathsf{pre}^\ast_\Sigma(\mathsf{E})\,\;$$ que não interseta $$\,\mathsf{I}\,$$ :

| condição da 2ª parte                               | CHC                                                                                                                                                       |
| -------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| $$\,\mathsf{E}\to\mathsf{U}\,$$                    | $$\forall\,\mathsf{X}\centerdot\left(\mathsf{E}(\mathsf{X})\rightarrow\mathsf{U}[\mathsf{X}]\right)$$                                                     |
| $$\mathsf{pre}_\Sigma(\mathsf{U})\to\mathsf{U}$$   | $$\forall\,\mathsf{X},\mathsf{X}'\centerdot\left(\mathsf{T}(\mathsf{X},\mathsf{X}')\land\mathsf{U}[\mathsf{X}']\rightarrow\mathsf{U}[\mathsf{X}]\right)$$ |
| $$\mathsf{U}\land\mathsf{I}\;\,$$ é insatisfazível | $$\,\forall\,\mathsf{X}\centerdot\left(\mathsf{U}[\mathsf{X}]\land\mathsf{I}(\mathsf{X})\rightarrow\bot\right)$$                                          |

Este segundo sistema é o primeiro escrito para o dual $$\,\,\Sigma^\top\,$$. Os dois têm os mesmos modelos, a menos de uma negação:

> $$\mathsf{U}\,$$ é modelo do segundo sistema se e só se $$\,\,\neg\,\mathsf{U}\,\,$$ é modelo do primeiro.


| Para justificar esta afirmação basta considerar o contrarrecíproco de cada cláusula: note-se que a regra $$\;\,\mathsf{T}\land\mathsf{U}[\mathsf{X}']\rightarrow\mathsf{U}[\mathsf{X}]\,\;$$  equivale a $$\;\,\mathsf{T}\land\neg\mathsf{U}[\mathsf{X}]\rightarrow\neg\mathsf{U}[\mathsf{X}']\,$$, e o facto de um sistema é o objetivo do outro. |


Os modelos destes dois sistemas de CHCs podem também ser situados em relação aos pontos fixos da 2ª parte. Olhando para os predicados como conjuntos de estados observamos que

- o **menor** conjunto que satisfaz o facto e a regra do primeiro sistema é $$\;\,\mathsf{sp}^\ast_\Sigma(\mathsf{I})\,\;$$, o conjunto dos estados acessíveis;
- o **maior** conjunto que satisfaz a regra e o objetivo é $$\; \,\neg\,\mathsf{pre}^\ast_\Sigma(\mathsf{E})\,\;$$, o conjunto dos estados seguros;
- todo o modelo $$\;\,\mathsf{R}\,\;$$ fica entre os dois: $$\;\;\mathsf{sp}^\ast_\Sigma(\mathsf{I})\,\to\,\mathsf{R}\,\to\,\neg\,\mathsf{pre}^\ast_\Sigma(\mathsf{E})$$ .

Portanto existe  um conjunto que satisfaz as três cláusulas se e só se 

                                              $$\;\mathsf{sp}^\ast_\Sigma(\mathsf{I})\land\mathsf{pre}^\ast_\Sigma(\mathsf{E})\;$$ é insatisfazível, 

que é o critério de segurança  definido na 2ª parte. 

Um "solver" de CHCs não calcula nenhum dos dois pontos fixos. Procura um predicado **definível na teoria** ****$$\;\,\mathcal{T}\,\;$$  que fique entre eles e seja indutivo. Tal predicado pode não existir mesmo quando $$\,\,\Sigma\,\,$$ é seguro.  Essa é uma das razões (talvez a principal) para a resposta `unknown`.

**O que uma CHC não exprime**
Na tabela das cláusulas de transição os transformadores existenciais (em $$\mathsf{sp}$$ e $$\mathsf{pre}$$) aparecem sempre à **esquerda** da implicação e os universais ($$\,\mathsf{wp}\,$$ e  $$\,\mathsf{post}\,$$) sempre à **direita**. Por isso as implicações contrárias não são cláusulas de Horn. 
Por exemplo,

                    $$\mathsf{q}\,\to\,\mathsf{sp}_\Sigma(\mathsf{p})\qquad\equiv\qquad\forall\,\mathsf{X}'\,\centerdot\,\left(\mathsf{q}[\mathsf{X}']\;\rightarrow\;\exists\,\mathsf{X}\,\centerdot\,\mathsf{T}(\mathsf{X},\mathsf{X}')\land\mathsf{p}[\mathsf{X}]\right)$$

e o quantificador existencial fica na cabeça da cláusula. As CHCs exprimem **sobre-aproximações** e servem para propriedades de segurança. Uma igualdade como $$\,\mathsf{R}\equiv\mathsf{I}\lor\mathsf{sp}_\Sigma(\mathsf{R})\,$$ fica reduzida à metade $$\;\,\mathsf{I}\lor\mathsf{sp}_\Sigma(\mathsf{R})\to\mathsf{R}\,\;$$. Para segurança isso basta, porque o objetivo $$\;\,\mathsf{R}\land\mathsf{E}\rightarrow\bot\,\;$$ só pede um majorante.

**CFAs**
As duas representações de um CFA na 2ª parte são sistemas de **equações** entre predicados. Ficando só com a metade de cada equação que é uma cláusula de Horn obtêm-se os dois sistemas de CHCs dos CFAs.

**Incógnitas** ****$$\;\,P_\ell\,\;$$  **(equações com** $$\,\,\mathsf{sp}\,$$**).** 
A equação de cada local $$\,\ell'\,$$  é

                        $$P_{\ell'}\;\equiv\;\bigvee_{\ell\in\mathsf{pred}(\ell')}\,\mathsf{sw}_{\ell,\ell'}\,\land\,\mathsf{sp}_\ell(P_\ell)$$

Fica-se com a implicação da direita para a esquerda. A disjunção no antecedente dá uma cláusula por ramo, e $$\,\mathsf{sp}_\ell\,$$ desdobra-se com a relação de transição $$\;\,\mathsf{T}_\ell\,\;$$ do local:

                    $$\forall\,\mathsf{X},\mathsf{X}'\,\centerdot\,\left(\mathsf{T}_\ell(\mathsf{X},\mathsf{X}')\,\land\,\mathsf{sw}_{\ell,\ell'}(\mathsf{X}')\,\land\,P_\ell[\mathsf{X}]\;\rightarrow\;P_{\ell'}[\mathsf{X}']\right)$$

A guarda é avaliada em $$\;\mathsf{X}'\;$$ porque, na equação, está ao lado de $$\;\,\mathsf{sp}_\ell(P_\ell)\,\;$$, que é um predicado sobre o estado à saída de $$\;\ell\;$$.
Juntam-se o facto $$\;\,P_\mathsf{system}[\mathsf{X}]\,\;$$e os objetivos $$\,\;P_\mathsf{stop}[\mathsf{X}]\land\neg\varphi(\mathsf{X})\rightarrow\bot\;\,$$ e $$\;\;P_\mathsf{error}[\mathsf{X}]\rightarrow\bot$$ .
 
**Incógnitas** ****$$\;Q_\ell\;$$  **(equações com** $$\,\,\mathsf{wp}\,$$**).** 

A equação de cada local $$\,\ell\,$$ é

                        $$Q_\ell\;\equiv\;\bigwedge_{\ell'\in\mathsf{succ}(\ell)}\,\mathsf{sw}_{\ell,\ell'}\,\to\,\mathsf{wp}_{\ell'}(Q_{\ell'})$$

Fica-se com a implicação da esquerda para a direita. A conjunção no consequente dá uma cláusula por ramo:

                    $$\;\forall\,\mathsf{X},\mathsf{X}'\,\centerdot\,\left(\mathsf{T}_{\ell'}(\mathsf{X},\mathsf{X}')\,\land\,\mathsf{sw}_{\ell,\ell'}(\mathsf{X})\,\land\,Q_\ell[\mathsf{X}]\;\rightarrow\;Q_{\ell'}[\mathsf{X}']\right)\;$$

Aqui a guarda é avaliada em $$\;\,\mathsf{X}\,\;$$  e a transição é a do local de **destino**. A condição inicial $$\;\,\mathsf{wp}_\mathsf{system}(Q_\mathsf{system})\,\;$$ é o facto $$\;\;\mathsf{T}_\mathsf{system}(\mathsf{X},\mathsf{X}')\rightarrow Q_\mathsf{system}[\mathsf{X}']\;$$ , e as condições $$\;\,Q_\mathsf{stop}\equiv\varphi\,\;$$  e $$\,\,Q_\mathsf{error}\equiv\mathtt{False}\,\,$$ passam a objetivos.

Nos dois casos passa-se de um **ponto fixo** para um **pré- ou pós-ponto fixo**. Com as equações é preciso calcular a solução, como no exemplo da multiplicação, onde se iterava $$\;\,\mathsf{do}_n\,\;$$ até ao maior ponto fixo. Com as CHCs qualquer anotação indutiva serve, e o maior ponto fixo das equações em $$\;Q_\ell\;$$ é só o maior dos modelos. O resultado é o mesmo, porque as condições a verificar são monótonas: se o ponto fixo exato as satisfaz é ele próprio um modelo, e se algum modelo as satisfaz o ponto fixo exato também.


**Exemplo**
O código seguinte usa o SFOTS do Exemplo A. Resolve os dois sistemas de CHCs, e confirma que

    1. a negação do modelo de $$\,\,\mathsf{U}\,\,$$ é modelo do primeiro sistema, 
    2. o modelo $$\,\,\mathsf{R}\,\,$$ satisfaz as duas leituras da regra, $$\,\mathsf{R}\to\mathsf{wp}_\Sigma(\mathsf{R})\,$$   e $$\;\,\mathsf{sp}_\Sigma(\mathsf{R})\to\mathsf{R}\,\;$$, escritas com os quantificadores explícitos.
    
    from z3 import *
    
    # SFOTS do Exemplo A:  Σ = <X, I, T, E>
    x, x_   = Ints('x x_')
    on, on_ = Bools('on on_')
    X, X_   = [x, on], [x_, on_]
    I = And(x > 0, on)
    T = Or(And(on, x > 0,  x_ == x - 1, on_ == on),
           And(on, x == 0, x_ == x,     on_ == Not(on)))
    E = And(x != 0, Not(on))
    
    def resolve(*chcs):
        s = SolverFor('HORN')
        s.add(*chcs)
        return s.check(), s
    
    # (1) sistema "para a frente":  I → R ,  sp(R) → R ,  R ∧ E → ⊥
    R = Function('R', IntSort(), BoolSort(), BoolSort())
    r1, s1 = resolve(ForAll(X,      Implies(I, R(*X))),
                     ForAll(X + X_, Implies(And(T, R(x, on)), R(x_, on_))),
                     ForAll(X,      Implies(And(R(*X), E), False)))
    mR = s1.model().eval(R(*X))
    print("frente:", r1, mR)
    
    # (2) sistema "para trás":  E → U ,  pre(U) → U ,  U ∧ I → ⊥
    U = Function('U', IntSort(), BoolSort(), BoolSort())
    r2, s2 = resolve(ForAll(X,      Implies(E, U(*X))),
                     ForAll(X + X_, Implies(And(T, U(x_, on_)), U(x, on))),
                     ForAll(X,      Implies(And(U(*X), I), False)))
    mU = s2.model().eval(U(*X))
    print("trás:  ", r2, mU)
    
    # (3) ¬U é modelo do sistema (1)?  Cada cláusula, já sem incógnitas, tem de ser válida.
    def valida(f):
        s = Solver(); s.add(Not(f)); return s.check() == unsat
    nU  = Not(mU)
    nU_ = substitute(nU, *zip(X, X_))
    print("¬U é modelo de (1):",
          valida(Implies(I, nU)), valida(Implies(And(T, nU), nU_)), valida(Implies(And(nU, E), False)))
    
    # (4) a mesma regra lida como  R → wp(R)  e como  sp(R) → R
    wpR = ForAll(X_, Implies(T, substitute(mR, *zip(X, X_))))     # wp(R), predicado em X
    spR = Exists(X,  And(T, mR))                                  # sp(R), predicado em X'
    print("R → wp(R):", valida(Implies(mR, wpR)),
          "  sp(R) → R:", valida(Implies(spR, substitute(mR, *zip(X, X_)))))

O resultado é:

    frente: sat And(Not(x <= -1), Or(on, Not(x >= 1)))
    trás:   sat And(Not(x == 0), Not(on))
    ¬U é modelo de (1): True True True
    R → wp(R): True   sp(R) → R: True

Os dois modelos são diferentes e $$\,\mathsf{R}\,$$ (modelo do 1º sistema) não coincide com a negação de $$\,\mathsf{U}\,$$(modelo do 2º sistema) ;  de facto 
                  $$\,\,\mathsf{R}\,\,$$ $$\;\equiv\;x\geq 0\land(\mathit{on}\lor x\leq 0)\;\quad$$ e $$\quad\neg\,\mathsf{U}\;\equiv\;\mathit{on}\lor x=0$$ 
Ambos são modelos do primeiro sistema e ficam entre $$\;\,\mathsf{sp}^\ast_\Sigma(\mathsf{I})\,\;$$ e $$\;\,\neg\,\mathsf{pre}^\ast_\Sigma(\mathsf{E})\;$$. 
Neste exemplo $$\;\,\neg\mathsf{U}\,\;$$ é mesmo o maior modelo, porque $$\;\mathsf{E}\;$$  não tem predecessores e $$\;\,\mathsf{pre}^\ast_\Sigma(\mathsf{E})\equiv\mathsf{E}\;$$ .

# O problema do barqueiro: lobo, cordeiro e couve

Um barqueiro está na margem esquerda de um rio com um **lobo**, um **cordeiro** e uma **couve**. O barco leva o barqueiro e, no máximo, mais um item. Sem o barqueiro presente:

- o lobo come o cordeiro;
- o cordeiro come a couve.

Pretende-se levar tudo para a margem direita.

### Modelação como sistema de transição (SFOTS)
- **Estado:** quatro variáveis booleanas $$\,b, l, c, v\,$$  (barqueiro, lobo, cordeiro, couve). `False` é a margem esquerda e `True` a direita. São $$\,2^4 = 16\,$$ estados distintos.
- **Estado inicial:**  $$\,\neg b \wedge \neg l \wedge \neg c \wedge \neg v \,$$.
- **Transição:** o barqueiro muda sempre de margem  $$\,b' = \neg b \,$$. Cada item ou fica onde está, ou estava com o barqueiro e acompanha-o. Muda no máximo um item.
- **Estados seguros:** $$\;\neg(l = c \wedge c \neq b) \wedge \neg(c = v \wedge c \neq b) \;$$.
- **Objetivo:** $$\;b \wedge l \wedge c \wedge v \;$$.

Procurar uma solução é procurar um caminho, só por estados seguros, do estado inicial até ao objetivo.


    from z3 import *
    NOMES = ["barqueiro", "lobo", "cordeiro", "couve"]
    
    def estado(k):
        """Variáveis de estado na cópia k."""
        return [Bool(f"{n}_{k}") for n in NOMES]
    
    def init(s):
        return And([Not(x) for x in s])
    
    def objetivo(s):
        return And(s)
    
    def seguro(s):
        b, l, c, v = s
        return And(Not(And(l == c, c != b)),   # lobo sozinho com o cordeiro
                   Not(And(c == v, c != b)))   # cordeiro sozinho com a couve
    
    def trans(s, t, pode_trazer=True):
        """Relação de transição entre os estados s e t.
        Com pode_trazer=False os itens só podem ir para a margem direita."""
        b, b_ = s[0], t[0]
        conds = [b_ == Not(b)]
        for i in range(1, 4):
            # o item fica, ou estava com o barqueiro e vai com ele
            conds.append(Or(t[i] == s[i], And(s[i] == b, t[i] == b_)))
            if not pode_trazer:
                conds.append(Implies(s[i], t[i]))
        # o barco leva no máximo um item
        conds.append(Sum([If(t[i] != s[i], 1, 0) for i in range(1, 4)]) <= 1)
        return And(conds)
    


### Bounded Model Checking

Para $$\,k = 0, 1, 2, \cdots\,$$ desenrola-se a transição $$\,k\,$$vezes e pergunta-se ao Z3 se


                $$\mathsf{init}(s_0) \wedge \bigwedge_{j<k} \mathsf{trans}(s_j, s_{j+1}) \wedge \bigwedge_{j \le k} \mathsf{seguro}(s_j) \wedge \mathsf{objetivo}(s_k)$$
                

é satisfazível. O primeiro $$\,k\,$$ com resposta `sat` é o comprimento da solução mínima. 
Cada resposta `unsat` anterior prova que não há solução mais curta.


    def avalia(m, S):
        return [[is_true(m.eval(x, model_completion=True)) for x in st] for st in S]
    
    def bmc(K, pode_trazer=True):
        """Devolve (k, traço, registo) para o menor k <= K, ou (None, None, registo)."""
        registo = []
        S = [estado(0)]
        s = Solver()
        s.add(init(S[0]), seguro(S[0]))
        for k in range(K + 1):
            s.push()
            s.add(objetivo(S[k]))
            r = s.check()
            registo.append((k, str(r)))
            if r == sat:
                return k, avalia(s.model(), S), registo
            s.pop()
            S.append(estado(k + 1))
            s.add(trans(S[k], S[k + 1], pode_trazer), seguro(S[k + 1]))
        return None, None, registo
    
    def todas_solucoes(k, pode_trazer=True):
        """Enumera todos os traços de comprimento exatamente k."""
        S = [estado(j) for j in range(k + 1)]
        s = Solver()
        s.add(init(S[0]), objetivo(S[k]))
        s.add([seguro(st) for st in S])
        s.add([trans(S[j], S[j + 1], pode_trazer) for j in range(k)])
        sols = []
        while s.check() == sat:
            tr = avalia(s.model(), S)
            sols.append(tr)
            # bloqueia este traço
            s.add(Or([x != v for st, vals in zip(S, tr) for x, v in zip(st, vals)]))
        return sols
    


### Alcançabilidade com CHCs (Spacer)

A mesma pergunta pode pôr-se como um sistema de CHCs sobre um predicado incógnito $$\; \mathit{Inv}(b,l,c,v)\;$$

- $$\;\forall x \cdot \mathsf{init}(x) \to \mathit{Inv}(x) \;$$
- $$\;\forall x, x' \cdot \mathit{Inv}(x) \wedge \mathsf{trans}(x,x') \wedge \mathsf{seguro}(x') \to \mathit{Inv}(x')\;$$
- $$\;\forall x \cdot \mathit{Inv}(x) \wedge \mathsf{objetivo}(x) \to \bot$$

Se o sistema for `**sat**`, o modelo de $$\,\mathit{Inv}\,$$  é um invariante indutivo que exclui o objetivo: o problema **não tem solução**. Se for `**unsat**`, o objetivo é alcançável.
Comparam-se duas versões. Na original, o barqueiro pode trazer itens de volta. Na restringida, os itens só podem ir para a margem direita.


    def chc(pode_trazer):
        x, x_ = estado("x"), estado("x_")
        Inv = Function("Inv", *[BoolSort()] * 4, BoolSort())
        hs = SolverFor("HORN")
        hs.add(ForAll(x, Implies(init(x), Inv(*x))))
        hs.add(ForAll(x + x_, Implies(And(Inv(*x), trans(x, x_, pode_trazer), seguro(x_)),
                                      Inv(*x_))))
        hs.add(ForAll(x, Implies(And(Inv(*x), objetivo(x)), BoolVal(False))))
        r = hs.check()
        return r, (hs.model().eval(Inv(*x)) if r == sat else None)
    
    _r1, _ = chc(pode_trazer=True)
    _r2, _inv2 = chc(pode_trazer=False)
    
    def _concl(r):
        return "objetivo alcançável" if str(r) == "unsat" else "sem solução"
    
    print(f"caso possa trazer itens de volta \t {_r1} \t {_concl(_r1)} \n")
    print(f"caso só transporte para a direita \t {_r2} \t {_concl(_r2)} \n\n")
    print(f"Invariante obtido para a versão restringida:\n\n\n{_inv2}\n")


# CHCs e o algoritmo PDR

Vimos atrás algumas sugestões acerca  do uso de CHCs na verificação de programas; pode-se perguntar se existem realmente vantagens óbvias em usar nestas situações a linguagem das CHCs e os seus “solvers” (como o Spacer/Z3)  em detrimento de outras abordagens tais como as que usam o algoritmo PDR sobre SFOTS.

Em primeiro lugar é conveniente referir que  existe uma ligação estreita entre CHCs e o algoritmo PDR. De facto um dos  mais usados solucionadores  (“solvers”) de CHC , o sistema Spacer/Z3, é um PDR proposicional generalizado para SMTs. Dado que um algoritmo PDR estritamente proposicional é bastante mais simples que um PDR para SMTs, é natural que em problemas que usem exclusivamente a lógica proposicional (ou, genericamente, domínios finitos) existam vantagens que justificam a utilização de PDR. Nos problemas que usam inteiros, ou genericamente domínios  infinitos enumeráveis, é quase sempre mais vantajoso recorrer diretamente às CHCs dada a sua expressividade e superior flexibilidade. 

No entanto, por motivos didáticos, é sempre interessante “re-codificar” o algoritmo PDR para inteiros usando o “solver”  Z3. No [repositório já referido anteriormente](https://github.com/jmvalenca/LC.git) está um “notebook” Marimo , gerado via ferramentas LLM, que apresenta uma tal codificação e testa-a com alguns exemplos: a interface está em `[pdr_lia_frontend.py](https://github.com/jmvalenca/LC/blob/main/cap4/pdr_lia_frontend.py)` e as definições reutilizáveis (a classe `PDR`, entre outras), com os respetivos testes pytest, em `[pdr_lia_backend.py](https://github.com/jmvalenca/LC/blob/main/cap4/pdr_lia_backend.py)`, ambos na pasta `cap4/`.


**Correspondência com o capítulo 4 - 2ª parte**

- Incógnitas `P_ℓ(X)`: o PDR mantém para cada uma a sequência de frames `F₀ ⊆ F₁ ⊆ … ⊆ F_N`, conjunções de lemas em LIA. `F_i(ℓ)` sobre-aproxima os estados que chegam a `ℓ` em ≤ i passos.
- CHCs `P_ℓ(X) ∧ T_ℓ(X,X') ∧ sw_{ℓ,ℓ'}(X') → P_{ℓ'}(X')`: são as regras de transição.
- Query `P_error(X) → False`: é a propriedade.

**Ciclo do algoritmo**

1. **Obrigação de prova**: se `F_N(error)` é satisfazível, cria-se o par (cubo `s`, nível `N`) em `error`.
2. **Bloqueio**: 
    para `(s, ℓ', i)` pergunta-se ao SMT se `F_{i-1}(ℓ) ∧ T_ℓ ∧ sw_{ℓ,ℓ'} ∧ s'` é SAT.
    - se for SAT: gera-se um predecessor em `ℓ`, no nível `i-1`. Se chegar ao nível 0, há contra-exemplo (unsat do sistema).
    - se for UNSAT: aprende-se um lema `¬s` generalizado e junta-se a `F_i(ℓ')`.
3. **Propagação**: empurram-se lemas de `F_i` para `F_{i+1}`. Se `F_i = F_{i+1}` em todos os locais, esse frame é o modelo das CHCs, isto é, o invariante indutivo.


### O que há de novo?

Para inteiros o algoritmo PDR muda em 3 componentes

- **Predecessores:** um estado concreto por obrigação não converge; usa-se *model-based projection* (MBP), que dá um cubo de desigualdades lineares com infinitos estados.
- **Generalização dos lemas:** o notebook parte as igualdades em duas desigualdades e retira literais; o Spacer usa também interpolação (lemas de Farkas).
- **Terminação:** deixa de estar garantida; o resultado pode ser `sat`, `unsat` ou `unknown`.


**O PDR visto pelos transformadores de predicados**
Considere-se de novo a análise feita na secção CHCs e transformadores de predicados apresentada atrás.
O algoritmo PDR constrói por aproximações os dois predicados $$\;\mathsf{R}\,,\,\mathsf{U}\;$$ ao mesmo tempo:

- os "frames" sobre-aproximam $$\;\,\mathsf{sp}\,\;$$: a condição $$\;F_i\land\mathsf{T}\to F'_{i+1}\;$$é $$\,\;\mathsf{sp}_\Sigma(F_i)\to F_{i+1}$$;
- as obrigações de prova vêm de $$\,\,\mathsf{pre}\,\,$$: i.e. o predecessor de um cubo $$\,s\,$$ é um cubo contido em $$\,\mathsf{pre}_\Sigma(s)\,$$ .  Com inteiros, é o MBP (“model based projection”) que o calcula sem eliminar o quantificador de $$\;\,\mathsf{pre}\,$$ ;
- a pergunta de bloqueio,  “$$\,F_{i-1}\land\mathsf{T}\land s'\;\,$$é satisfazível?", é a pergunta 

                                 "$$\,\mathsf{sp}_\Sigma(F_{i-1})\land s\;\,$$é satisfazível?"        que é equivalente a 
                                  "$$F_{i-1}\land\mathsf{pre}_\Sigma(s)\;$$ é satisfazível?";

- um lema $$\;\,\neg s\,\;\text{em}\; \,F_i\,\;$$  regista que  $$\,\;\mathsf{sp}_\Sigma(F_{i-1})\to\neg s\,$$

Quando $$\,\,F_i\leftrightarrow F_{i+1}\,\,$$ , o "frame" satisfaz  $$\;\,\mathsf{sp}_\Sigma(F_i)\to F_i\;$$ e é o modelo $$\,\mathsf{R}\,$$ do sistema de CHCs.

