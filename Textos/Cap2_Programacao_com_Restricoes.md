# Capítulo 2: Programação com Restrições
**Planeamento**
“Programação” significa, neste capítulo, “planeamento”, nomeadamente o planeamento de sistemas que não evoluem com o tempo. 
Neste contexto os problemas de planeamento estático caracterizam-se por um grupo de entidades quantificáveis que, genericamente, se podem colocar em três classes


- Um conjunto de **recursos** e um conjunto de  **objetivos**.
    1. Tanto os recursos como os objetivos são medidos por quantidades que podem ser *discretas* ou *contínuas*. 
    2. As discretas são modeladas por valores booleanos ou inteiros. As contínuas são modeladas por valores racionais ou reais.


- Um conjunto de **restrições** que relacionam recursos com objetivos.
    1. As restrições podem ser booleanas ou aritméticas. No primeiro caso exprimem-se por fórmulas proposicionais. No segundo caso exprimem-se por relações aritmética.
    2. Um problema de programação  aritmética que se exprime completamente dentro da  $$\;\mathsf{LRA}\;$$ou $$\,\mathsf{LIA}\;$$ diz-se **linear**;  uma tal programação é modelada por um problema $$\mathsf{LP}$$ ou $$\;\mathsf{IP}\,$$, respetivamente.
    3. Quando parte dos recursos ou objetivos são modelados por quantidades discretas e a outra parte por quantidades contínuas e as restrições são lineares, o problema designa-se por $$\,\mathsf{MIP}\;$$ (“mixed integer programming”).
    4. Quando as variáveis são discretas com domínios finitos  e as restrições não têm exigências de convexidade (eg. $$x\neq y\,$$), ou são condicionadas (e.g. $$\,z \,\to (x < y)\,$$) ou têm uma semântica muito específica, o problema designa-se por $$\;\mathsf{CP}\;$$ (“Constraint Programming”).
    5. Finalmente temos restrições não-lineares  que são normalmente usadas com variáveis reais (apesar de também poderem ser usadas com  variáveis inteiras, com o algoritmo *branch-and-bound*) . Uma área importante de problemas não-lineares com restrições convexas é designada por $$\;\mathsf{CO}\,$$(“Conic Optimization”) à qual  dedicamos o capítulo seguinte (Capítulo 2a); a “convexidade” é aqui a característica fundamental porque permite o chamado “interior point method” que origina algoritmos quase tão eficientes quanto LP. 
    
    Outras restrições não-lineares são possíveis mas não são tratadas neste curso.
     


- Uma medida de **rendimento**, na utilização dos recursos para cumprir os objetivos, e/ou uma medida do **custo** dessa utilização.

Na sua forma mais simples, o **problema do planeamento** pode-se definir como

> a alocação de recursos a objetivos, cumprindo as restrições, maximizando o rendimento extraído desses recursos ou minimizando o seu custo.
    

As lógicas geralmente usadas, neste capítulo, para descrever este problema são principalmente as que foram apresentadas no capítulo anterior: a lógica proposicional (PROP) e a lógica da aritmética linear inteira (LIA), a que se junta a aritmética linear real (LRA) nos problemas contínuos. Todas são decidíveis e recursivamente axiomatizáveis e isso permite construir ferramentas computacionais que ajudam nos problemas de planeamento.

Nomeadamente, nesse capítulo, estudamos (em fórmulas proposicionais e em formas relacionais) alguns problemas cuja solução é essencial aos problemas de planeamento: o problema da valoração de uma fórmula (EVAL) e o problema da satisfabilidade (SAT).

Em princípio é sempre possível escrever restrições usando lógicas mais expressivas. No entanto a decidibilidade (ou não-decidibilidade) da maioria de tais lógicas torna pouco prático o seu uso a menos que esse uso se restrinja a certos fragmentos decidíveis. Nomeadamente a resolução do problema SAT obriga ao uso de fragmentos que, na prática, pouco se distinguem das duas lógicas aqui referidas.

Em alternativa a resolução $$\,\mathsf{CP}$$ (porque cada variável tem um domínio finito)  substitui as metodologias características das aritméticas lineares (simplex, “branch-and-bound” sobre a relaxação LP, eliminação de quantificadores) por uma resolução assente na construção de uma árvore com propagação de restrições e em um algoritmo de “poda” que em cada nodo/restrição remove dos domínios os valores que não podem fazer parte da solução. Para cada tipo de restrição o algoritmo de poda é específico e é guiado pela semântica da restrição.

Finalmente a CO estende ao caso cónico convexo os métodos de pontos interiores ([“interior point method”](https://en.wikipedia.org/wiki/Interior-point_method)), já usados em LP, que resolvem estes problemas em tempo polinomial; quando há variáveis inteiras volta a ser necessário o “branch-and-bound”.

| O uso da package `or-tools` em [Python](https://developers.google.com/optimization/reference/python/index_python) tem suporte distintos para [CP](https://developers.google.com/optimization/reference/python/sat/python/cp_model) e para [problemas lineares](https://developers.google.com/optimization/reference/python/linear_solver/pywraplp).<br>Tem também suporte para algumas formas de problemas não-lineares usando variáveis contínuas. |

----------

O problema do planeamento vai além dos algoritmos básicos EVAL e SAT: o problema tem ainda uma componente de **otimização** , a escolha de uma solução que é a “melhor” (seguindo um determinado critério) de entre todas as possíveis soluções do SAT.

Genericamente a resolução desses problemas atua a vários níveis:


1. Ao nível da **verificação** pretende-se, dado um candidato a solução $$\,x\,$$, provar que ele satisfaz todas as restrições e, por isso, é uma solução viável.
    A verificação inclui a análise da consistência das restrições (e por isso envolve o uso do SAT).
    A prova pode-se resumir à execução da computação $$\,\textsf{EVAL}(x)\,$$ mas também pode requerer uma “testemunha” $$\,\omega\,$$ que possa ser verificada numa computação $$\,\mathsf{EVAL}(x,\omega)\,$$.


2. Ao nível da **alocação**,  quando é possível satisfazer todas as restrições, procede-se à alocação dos recursos a compromissos.
    Quando não é possível satisfazer todas as restrições, analisa-se (eventualmente) como algumas das restrições podem ser relaxadas. Esta é uma fase iterativa que age “fora da lógica” e ao nível do ambiente de suporte às ferramentas lógicas.


3. Na fase de **otimização**, o conjunto de “restrições razoáveis” já foi definido e sabe-se que existem soluções viáveis que satisfazem todas as restrições. Agora o objetivo é a escolha da “melhor solução”: a que maximiza o rendimento ou minimiza o custo. Para isso quase todos os algoritmos de SAT têm uma variante que realiza essa otimização.
----------

Os diferentes tipos de problemas de planeamento estático são caracterizados, essencialmente, pelo número e tipo de restrições usadas (linear, CP ou CO) e pelo tipo dos critérios de otimalidade (nenhum, linear ou quadrático). Nas diferentes secções deste capítulo vamos apresentar alguns tipos básicos destes problemas.


# Algumas formas particulares de restrições

Considere-se um problema de programação que tem um conjunto $$\,\mathbb{U}\,\equiv\,\{x_1,x_2,\cdots,x_n\}\,$$ de variáveis. Sem perda de generalidade vamos assumir que todas estas variáveis tomam valores sobre um mesmo domínio $$\,\mathcal{D}\,$$.  
Uma **atribuição** $$\,\sigma\,$$ é uma associação a cada variável $$\,x\in\mathbb{U}$$ de um valor em $$\,\mathcal{D}\,$$; pode ser vista como uma função $$\;\sigma \,\colon\, \mathbb{U}\,\to\,\mathcal{D}\,$$  ou como um “modelo” na descrição lógica do problema
Uma **restrição** $$\,\mathcal{R}\,$$ é uma relação em $$\,\mathcal{D}^n\,$$ que, numa lógica apropriada, pode ser descrita por predicados $$\,\mathcal{R}(x_1,x_2,\cdots,x_n)\,$$. 
A restrição  $$\,\mathcal{R}\,$$ é **satisfeita** pela atribuição $$\,\sigma\,$$ quando o tuplo$$\;\langle\,\sigma(x_1),\sigma(x_2),\cdots,\sigma(x_n)\,\rangle\;$$ é um elemento da relação $$\,\mathcal{R}\;$$; equivalentemente, na forma de predicados, verifica-se  $$\;\sigma\,\models\,\mathcal{R}\,$$.

A essência de um problema de programação por restrições é a procura de uma atribuição (ou modelo) que satisfaça todas as restrições e que, adicionalmente, se for o caso, otimize alguma medida de eficiência.

Uma forma particular de restrição que ocorre frequentemente em problemas de programação com restrições é a restrição designada por **alldifferent** 


> Dado um subconjunto $$\,\mathcal{S}\,\subseteq\,\{\,x_1,x_2,\cdots,x_n\}\;$$ das $$\,n\,$$ variáveis de um problema de planeamento, $$\,\mathbf{alldifferent}(\mathcal{S})\,$$ é satisfeita pela atribuição $$\,\sigma\,$$ quando, para qualquer par de variáveis $$\;x,y\,\in\,\mathcal{S}\,$$ se tem $$\,\sigma(x)\neq \sigma(y)\;$$.


| Uma forma simples de escrever a relação  $$\;\mathbf{alldifferent}(\mathcal{S})\;$$ passa por ordenar as variáveis $$\,x_i\,$$ (e.g. pelo seu índice $$i$$) e escrever<br>                                          $$\;\mathbf{alldifferent}(\mathcal{S})\;\equiv\;\bigwedge_{x\in\mathcal{S}}\,\bigwedge_{y < x}\,x\neq y$$ |

O problema desta formalização é a descrição da relação $$\,x\neq y\,$$ . Por exemplo, nos inteiros ,  usando apenas conjunções de inequações lineares (como no IP)  não é possível construir um circuito aritmético finito que, sob input de inteiros arbitrários $$\,x,y\,$$ verifique se eles são ou não distintos; isto porque, sem variáveis auxiliares, não existe nenhum poliedro $$\,P\,$$ tal que $$\,P\cap\mathbb{Z}^2=\{(x,y)\mid x\neq y\}\,$$: os pontos $$\,(1,0),\,(0,1),\,(2,1),\,(1,2)\,$$ satisfazem $$\,x\neq y\,$$ e o seu invólucro convexo contém $$\,(1,1)\,$$. Com uma variável auxiliar, porém, a codificação já é possível.
A caixa seguinte mostra como codificar $$\,x\neq y\,$$ em IP/MIP. Veremos que esta codificação é pouco eficiente e que os “solvers” CP dispõem de algoritmos próprios, mais eficientes, para restrições como $$\,\mathbf{alldifferent}\,$$.

| Nos inteiros, a relação $$x\neq y$$ é uma disjunção<br>                                     $$x\neq y \;\equiv\; (x - y \geq 1) \;\lor\;(y - x \geq 1)$$<br>Enquanto lógica, a LIA exprime esta disjunção diretamente; porém um “solver” IP/MIP só aceita conjunções de inequações lineares. Para a codificar nesse formato introduz-se uma nova variável binária $$\,t\,$$ e uma constante $$\,M\,$$ (“big-M”).<br>Assume-se que as variáveis têm domínio limitado, $$\,x,y\in[L,U]\,$$, e escolhe-se $$\,M \geq (U-L)+1\,$$. Como $$\,|x-y|\leq U-L\,$$, tem-se $$\,M > |x-y|\,$$ para todos os valores possíveis.<br>Define-se<br>                                $$\Delta_M(t,x,y)\;\equiv\; (x -y \geq 1 - M\cdot t)\;\land\;(y - x \geq 1 - M\cdot(1-t))$$<br>que é uma conjunção de inequações lineares e, por isso, é aceite por um “solver” IP/MIP.<br><br>**Proposição.** Nas condições acima, para quaisquer inteiros $$\,x,y\in[L,U]\,$$,<br>                                      $$x\neq y \;\Longleftrightarrow\; \exists\, t\in\{0,1\}\,\cdot\,\Delta_M(t,x,y)$$<br><br>**(⇐) Correção.** Se $$\,t=0\,$$, a primeira inequação reduz-se a $$\,x-y\geq 1\,$$; se $$\,t=1\,$$, a segunda reduz-se a $$\,y-x\geq 1\,$$. Em ambos os casos $$\,x\neq y\,$$. Esta direção não depende de $$\,M\,$$: nenhuma solução do modelo viola $$\,x\neq y\,$$.<br>**(⇒) Completude.** Seja $$\,x\neq y\,$$; sem perda de generalidade $$\,x>y\,$$, e toma-se $$\,t=0\,$$. A primeira inequação, $$\,x-y\geq 1\,$$, verifica-se porque $$\,x,y\,$$ são inteiros distintos. A segunda, $$\,y-x\geq 1-M\,$$, verifica-se porque $$\,y-x\geq -(U-L)\geq 1-M\,$$. O caso $$\,y>x\,$$ é simétrico, com $$\,t=1\,$$.<br>Esta direção depende de $$\,M\,$$: se $$\,M\leq U-L\,$$, o par $$\,x=U,\,y=L\,$$ (que satisfaz $$\,x\neq y\,$$) é excluído, porque com $$\,t=0\,$$ falha $$\,y-x=-(U-L)\geq 1-M\,$$ e com $$\,t=1\,$$ falha $$\,y-x\geq 1\,$$.<br><br>**Escolha de M.** Um $$\,M\,$$ pequeno demais torna a codificação incompleta (perdem-se soluções); um $$\,M\,$$ grande demais enfraquece a relaxação LP e pode causar problemas numéricos. O valor natural é $$\,M=(U-L)+1\,$$.<br><br>**Custo.** Para implementar $$\;\mathbf{alldifferent}(\mathcal{S})\;$$ com $$\,|\mathcal{S}|=n\,$$ são precisas $$\,n(n-1)/2\,$$ variáveis binárias e $$\,n(n-1)\,$$ inequações. Pior ainda, a relaxação LP é praticamente inútil: com $$\,t=1/2\,$$ as inequações ficam $$\,x-y\geq 1-M/2\,$$ e $$\,y-x\geq 1-M/2\,$$, que admitem $$\,x=y\,$$ sempre que $$\,M\geq 2\,$$. A relaxação não impõe, portanto, nenhuma diferença, e o “solver” fica sem orientação. É por isso que os “solvers” CP tratam $$\;\mathbf{alldifferent}\;$$ como restrição global, com um algoritmo de poda próprio. |

Em princípio um “solver” tende a construir uma árvore de procura para todos os possíveis valores que as variáveis podem tomar. Isto significa que a árvore tem tendência em ser enorme mesmo quando o domínio de cada variável é finito. Felizmente existem estratégias que, à medida que a árvore é construída, removem as partes que não podem conter a solução final. Detalhes desse algoritmo estão fora dos objetivos da disciplina mas é importante referir que o mecanismo de simplificação da árvore de procura é específico deste tipo de restrição e não pode ser usado no caso geral.

Outro tipo de restrição importante que tem uma estratégia específica para simplificação da árvore de procura é designada por **onlyIf** (aka “onlyEnforceIf”). Mais exatamente este é um “caveat” que modifica outras restrições em função do valor lógico de uma variável.


> Se $$\;\mathcal{X} \,\subseteq\,\mathbb{U}\;$$ é um subconjunto do universo de variáveis,  $$\;\mathcal{R}(\mathcal{X})\;$$ é uma relação que só usa as variáveis em $$\,\mathcal{X}\,$$ e $$\,c\,\in\,\mathbb{U}\setminus\mathcal{X}\;$$ é um literal booleano (dito “controlo”), isto é, uma variável booleana, ou a negação de uma variável booleana, que não pertence a  $$\,\mathcal{X}\;$$ então $$\,\mathcal{R}.\mathsf{onlyIf}(c)\;$$ é uma  restrição com $$\;\mathcal{X}\cup\{c\}\,$$ como conjunto de variáveis.
> 
> Em termos de lógica $$\quad\mathcal{R}.\mathsf{onlyIf}(c)\quad$$denota $$\;c \,\to\,\mathcal{R}$$ . Em termos de árvore de procura, caso $$\,c\,$$ tenha um valor $$\,\mathtt{true}\,$$ a restrição $$\,\mathcal{R}\,$$ é incluída no algoritmo e se $$\,c\,$$ tiver um valor $$\,\mathtt{false}\,$$ a restrição é ignorada.


| Note-se que $$\mathsf{onlyIf}\,$$ define-se quando $$\,c\,$$ é um literal booleano. Mesmo que $$\,\mathcal{R}\,$$ seja um predicado em $$\,\mathsf{LIA}\,$$  a restrição $$\;\mathcal{R}.\mathsf{onlyIf}(c)\;$$ não é aceite diretamente por um “solver”  $$\,\mathsf{IP}\,$$. Porém, quando $$\,\mathcal{R}\,$$ é uma inequação linear $$\,a\cdot x\leq b\,$$ e $$\,c\,$$ é tratado como variável binária, $$\,c\to\mathcal{R}\,$$ pode ser codificada pela técnica big-M:<br>                                      $$a\cdot x\;\leq\; b + M\cdot(1-c)$$<br>com $$\,M\,$$ suficientemente grande (o que exige domínios limitados). Para restrições não lineares ou globais, como $$\,\mathbf{alldifferent}\,$$, não existe uma codificação linear direta. |

# Problemas de Alocação Linear

Nos problemas de alocação linear as restrições organizam-se em dois grupos: **limitações**, que exprimem limites aos recursos usados, e **obrigações**, que exprimem mínimos a cumprir para satisfazer os objetivos. 
Estes dois tipos de restrições estão relacionados com as duas formas possíveis de otimização. Na minimização de custos, as restrições típicas são obrigações (cumprir mínimos ao menor custo); na maximização do rendimento, são limitações (obter o maior rendimento com recursos escassos). Inversamente, o próprio objetivo pode ser convertido numa restrição: um teto para o custo exprime-se como uma limitação e um patamar mínimo para o rendimento exprime-se como uma obrigação.


### Terminologia

Nestes problemas as funções de otimização (rendimento ou custos) são afins (no uso corrente, «lineares») e todas as restrições se escrevem como *relações lineares*. Nomeadamente:

1. Uma função afim nas variáveis $$\,x \equiv(x_1,\cdots,x_{n})\,$$ é da forma $$\,\phi_c(x) = c_0 +\sum_{0<i \leq n}\,c_i\,x_i\;$$ sendo $$\,c \equiv (c_0,\cdots,c_{n})\,$$  um vetor de constantes inteiras ou reais,
2. A função $$\,\phi_c\,$$  é *positiva*  se  $$\,c_i\geq 0\,$$ para todo $$\,i=1..n\,$$; se se verificar  $$\,c_i>0\,$$ para todo $$i=1..n$$, a função é *estritamente positiva.* Uma tal função positiva é sempre monótona não decrescente (monótona crescente se for estritamente positiva), embora possa tomar valores negativos: o nome refere-se aos coeficientes, não aos valores. Nestes problemas assume-se que as funções rendimento e custo são afins positivas.
3. Uma **limitação** é uma relação em $$\,\mathbb{R}^n\,$$ da forma $$\,\phi_c(x) \leq 0\,$$  sendo $$\,\phi_c\,$$ uma função afim positiva. O seu conjunto de soluções é uma região convexa do espaço (a interseção de um semiespaço com a região das variáveis); adicionalmente, o conjunto contém o vetor$$\,$$$$\;0^n\;$$ se e só se $$\,c_0\leq 0\;$$; nomeadamente se $$\,c_0=0\,$$ e $$\;\phi_c\;$$ é estritamente positiva , o vetor $$\,0^n\,$$ é a única solução em $$\;\mathbb{R}_+^n$$ .
4. Uma **obrigação** é uma relação em $$\,\mathbb{R}^n\,$$da forma $$\,\phi_c(x) \geq 0\,$$ sendo $$\,\phi_c\,$$ uma função afim positiva. O seu conjunto de soluções é também convexo, e contém $$\;0^n\;$$ se e só se $$\,c_0 \geq 0\,$$.
5. Sendo $$\,\phi_c(x) = c_0 +\sum_{0<i \leq n}\,c_i\,x_i\;$$ uma função afim positiva, representamos por $$\,\phi_c^y(x)\;$$a função que se obtém introduzindo uma nova variável binária $$\,y\,$$  (os seus valores possíveis são reais $$0$$ ou $$1\,$$) e substituindo $$\,c_0\,$$ por $$\,c_0\,y\;$$: resumidamente $$\;\phi_c^y\equiv\phi_c[(c_0\,y)/c_0]$$ .
    A relação $$\;\phi^y_c(x) \leq 0\;$$ designa-se por **limitação controlada**. A relação $$\;\phi_c^y(x)\geq 0\;$$ é uma **obrigação controlada**. 
| Note-se que nas variáveis $$\;(y,x)\;$$e quando $$\,c_0< 0\,$$ (nos casos de maior interesse),  estritamente de acordo com as definições atrás  nem a limitação controlada é uma limitação nem a obrigação controlada é uma obrigação. |


Sem perda de generalidade, nestes problemas as variáveis $$\,x_i\,$$ só tomam valores não negativos. Se o domínio de todos os $$\,x_i\,$$está contido nos inteiros não negativos $$\,\mathbb{N}$$, então o modelo diz-se *discreto* e é ** resolvido com $$\,\mathsf{IP}$$.  Se alguma das variáveis tem um domínio nos reais não negativos $$\,\mathbb{R}_+\,$$, o problema é de $$\,\mathsf{MIP}\,$$(se houver também variáveis inteiras) ou de $$\;\mathsf{LP}\;$$(se todas as variáveis forem reais).
Como caso particular de problema discreto temos a situação em que todas as variáveis $$\,x_i\,$$ têm domínio $$\,\{0,1\}\subset \mathbb{N}\,$$. Nesse caso o problema diz-se **binário.**  

| **Nota**: Aqui “binário” não é “booleano” : binárias são as variáveis que só podem tomar valores $$\,0\,$$ou $$1$$ ambos reais ou inteiros; nomeadamente estes valores intervêm em operações aritméticas. Já variáveis booleanas tomam valores `True` ou `False` que, mesmo sendo representados por símbolos $$\,1\,$$ e $$\,0\,$$, não intervêm em operações aritméticas. Infelizmente algumas das ferramentas mais usadas em CP não fazem esta distinção. |



### Propriedades

No que se segue, $$\,\phi_c(x)\;$$ é  afim *positiva* com argumentos **$$\,x_i\geq 0\,$$ para todo $$i=1..n$$ . 


1. Nos inteiros  $$\;\{x\in \mathbb{Z}^n_+\,|\, \phi_c(x) \leq 0\;\}$$ se for não vazio, é finito se e só se $$\,\phi_c\,$$ for estritamente positiva ;  isto é, se a função depende efetivamente de todas as variáveis. Pelo contrário,   $$\;\{x\in \mathbb{Z}^n_+\,|\, \phi_c(x) \geq 0\;\}$$  ou é vazio ou então é infinito. 


2.  Nos reais  a relação não-vazia $$\;\{x\in \mathbb{R}^n_+\,|\, \phi_c(x) \leq 0\}\;$$  é compacta se e só se  $$\,\phi_c\;$$ for estritamente positiva. Uma obrigação não vazia  $$\;\{x\in \mathbb{R}^n_+\,|\, \phi_c(x) \geq 0\}\;$$nunca é compacta.


3. Quando $$\,y=1\,$$ a relação controlada $$\;\{x\in\mathbb{R}_+^n\,|\,\phi_c^y(x) \leq 0\}\;$$coincide com a relação original  $$\;\{x\in\mathbb{R}_+^n\,|\,\phi_c(x) \leq 0\}\;$$ . Quando $$\,y=0\,$$ e $$\;\phi_c\;$$ é estritamente positiva, a relação controlada reduz-se ao conjunto singular $$\;\{0^n\}\;$$. Quando $$\,\phi_c\;$$estritamente positiva e $$\,c_0 < 0\;$$ a relação controlada $$\;\{x\in\mathbb{R}_+^n\,|\,\phi_c^y(x) \leq 0\}\;$$é igual à original se $$\,y=1\,$$ e é trivial (todo o espaço $$\,\mathbb{R}_+^n\;$$) quando $$\,y=0\,$$.

Vamos considerar, a título de exemplo, alguns problemas lineares nesta classe.


## Alocação de Operadores a Máquinas

Neste problema os recursos são $$\,N\,$$ operadores (enumerados $$1..N$$)  e os objetivos, enumerados de $$\,1..M\,$$,  são a operação de $$\,M\,$$máquinas. Supõe-se que este problema é completamente estático no sentido que a alocação não depende do tempo.

| Um exemplo de alocação que depende do tempo é um horário como veremos no exemplo seguinte. |

As variáveis do problema tomam valores binários $$\,\{0,1\}\subset \mathbb{N}\,$$. 

Existe uma variável binária $$\,X_{i,j}\,$$ para cada combinação de operador $$\,i=1..N\,$$ e máquina $$\,j=1..M\,$$ ; as variáveis são agrupadas numa matriz de variáveis e têm a seguinte interpretação
                     $$X_{i,j}\,=\,1\;$$se e só se o operador $$\,i\,$$ está alocado à máquina $$\,j\,$$
Estas matrizes designam-se por **matrizes de alocação** e ****são típicas de todos estes problemas.

| Pode-se estender este modelo considerando que as variáveis tomam valores reais  no intervalo [0,1]. Neste caso $$X_{i,j}$$  representa a **probabilidade**  de o operador $$i$$  estar alocado à máquina $$\,j\,$$.  <br>Esta é uma situação onde a alocação é **estocástica** : não existe a certeza absoluta de qual é a máquina a que o operador está associado mas apenas existe uma relação entre probabilidades de tal alocação ocorrer.<br>Efetivamente está-se a construir uma relaxação LP do problema origina.<br>Calculadas estas probabilidades então uma alocação concreta realiza-se gerando aleatoriamente valores binários com distribuições estatísticas guiadas por essas probabilidades(ex: [“randomized rounding”](https://en.wikipedia.org/wiki/Randomized_rounding)).<br>Não há garantias que as restrições se verificam mas, em contrpartida, transforma-se um problema IP num problema LP muito mais eficiente. |


As  “obrigações” exprimem sempre que “algo tem de acontecer”; genericamente, em qualquer sistema (estático ou dinâmico)  tais asserções designam-se por **propriedades de animação**.

As  “limitações” exprimem sempre que “algo não pode acontecer”;  genericamente estas asserções são designadas por **propriedades de segurança**.

Nos problemas de alocação as propriedades de animação são descritas por relações infinitas (nos interos) ou não-compactas (nos reais)  enquanto que as propriedades de segurança são obrigações tais que a sua conjunção é  finitas ou compacta.

Para exprimir que, para qualquer máquina $$\,j\,$$,  para a operar são necessários um mínimo de$$\,\mathbf{}$$$$\,\mathbf{t}_j\,$$operadores, usamos um conjunto de obrigações,

                               $$\sum_{i=1}^N\,X_{i,j}\,\geq\,\mathbf{t}_j\quad$$para todo $$\;j=1..M$$
        

Este problema tem, pelo menos, duas classes de limitações. Para exprimir que operador $$i$$ pode estar alocado a não mais do que $$\,\mathbf{m}_i\,$$ máquinas usa-se

                             $$\sum_{j=1}^M\,X_{i,j}\,\leq\, \mathbf{m}_i\quad$$ para todo $$\;i=1..N$$
        

Adicionalmente é preciso exprimir a restrição de que um operador só pode ser alocada a uma máquina se estiver habilitado para operar essa máquina. A habilitação dos vários operadores é especificada por uma matriz constante  $$\,\mathbf{H}\in \{0,1\}^{N\times M}\,$$ com a interpretação
           $$\mathbf{H}_{i,j}\,=\,1\;$$sse o $$i$$-ésimo operador está habilitado para operar a $$j$$-ésima máquina
           
A restição é agora

                     $$X_{i,j}\leq \mathbf{H}_{i,j}\quad$$ para todo $$i=1..N$$ e todo $$j=1..M$$

Como critério de otimalidade pode-se maximizar o número de máquinas que estão a ser operadas ou minimizar o número de operadores que estão ativos. Para incluir qualquer destes critérios de otimalidade é necessário fazer algumas modificações na formulação das restrições e no conjuntos de variáveis.

    1. *Maximização do rendimento*
        Vamos adicionar  novas variáveis binárias $$\,Y_j\,$$, uma por cada máquina, com a interpretação: $$\;Y_j=1\;$$sse a $$j$$-ésima máquina está  a operar.
        Agora a única obrigação  vai ser substituida por
                                        $$\sum_{i=1}^N\,X_{i,j}\,\geq\,\mathbf{t}_j\,Y_j\quad$$para todo $$j=1..M$$
        mas adiciona-se uma limitação
                                        $$X_{i,j} \,\leq \,Y_j\qquad \forall\;i,j$$
        que designa a exigênia de não operadores alocados a máquinas inativas.
        Agora o número total de máquinas a operar é obviamente a soma de todos os $$Y_j$$ ; assim o rendimento a maximizar é dado por 
                                   $$\textit{rendimento}\;\equiv\;\sum_{j=1}^M\,Y_j$$
        
    2. *Minimização do custo*
        A estratégia é semelhante: acrescentar novas variáveis e alterar algumas restrições. Neste caso vamos adicionar novas variáveis binárias $$\,Z_i\,$$, uma por cada um dos operadores, com a interpretação:  $$Z_i=1\;$$se e só se o $$i$$-ésimo operador está ativo.
        A restrição que deve ser alterada é a que impõe um limite no número total de máquinas que um operador pode operar; esse limite passa a ser
                                                     $$\sum_{j=1}^M\,X_{i,j}\,\leq\, \mathbf{m}_i\,Z_i\quad$$ para todo $$\;i=1..N$$
        Mantêm-se as obrigações
                                           $$\sum_{i=1}^N\,X_{i,j}\;\geq\;\mathbf{t}_j\qquad \forall\;j=1..M$$
        Finalmente o custo é o número total de operadores ativos que é dado pelo soma dos $$\,Z_i$$’s.
                                              $$\textit{custo}\;\equiv\; \sum_{i=1}^N\,Z_i$$

Note-se que as restrições $$\;X_{i,j}\leq Y_j\;$$ ,  $$\;\sum_j X_{i,j} \le \mathbf{m}_i Z_i\;$$e  $$\;\sum_i X_{i,j} \ge \mathbf{t}_j Y_j\;$$ são exatamente limitações e obrigações controladas com $$\;c_0=-1\;,\;-\mathbf{m}_i\;\text{e}\;-\mathbf{t}_j\;$$.

Uma terceira alternativa seria construir uma nova função a maximizar que combine num só critério ambos os objetivos anteriores. Basta fazer 
                                                    $$\textit{objetivo} \;\equiv\; \textit{rendimento} - \textit{custo}$$
                                                    
Maximizar esta diferença vai balancear, na solução, os efeitos da maximização de rendimento com os da minimização de custos. 

Finalmente uma combinação de critérios mais geral usa pesos diferentes para cada operador  e cada máquina, traduzindo assim rendimentos diferente às várias máquinas e custos diferentes aos vários operadores. Pode-se definir um objetivo generalizado
                                                      $$\textit{obj}\;\equiv\;\sum_{j=1}^M\,r_j\,Y_j \,-\, \sum_{i=1}^N\,c_i\,Z_i$$
em que os $$\,r_j\,$$e os $$\,c_i\,$$ são pesos positivos. Para evitar soluções estranhas 

----------

Este exemplo, apesar de muito simples, tem a maioria das componentes que ocorrem em qualquer problema de alocação.  Alguns aspetos que ocorrem em todos são


1. O uso de variáveis binárias para representar alocações mas também “flags” que indicam quando certos recursos ou objetivos estão ativos.
2. Restrições do tipo *obrigação* representadas  por relações  não-finitas; 
3. Restrições do tipo *limitação* representadas por funções afins positivas ; a conjunção das relações assim definidas  define uma relação finita.
4. Os critérios de otimalidade são sempre da forma da maximização de rendimento e/ou minimização de custos em critérios como indicados na nota acima.


## Construção de horários

A formulação  da alocação de operadores a máquinas, que vimos atrás, é muito simplificada e por isso um pouco afastada de casos reais. A formulação do horário escolar, que vamos apresentar em seguida, é mais complexa e também mais próxima dos problemas reais de construção de horários.

O problema é caracterizado por recursos, objetivos  e restrições específicos do tipo de horário. A título de  exemplo vamos aqui  caracterizar um horário escolar para uma semana de atividades.

Um horário escolar deste tipo lida  com várias entidades; nomeadamente

    - *Salas* e *“slots”* de tempo; cada slot é determinado por um dia da semana e uma hora do dia.
    - *Disciplinas* e *sessões*: cada disciplina tem várias sessões letivas ao longo da semana.
    - *Docente.*

Neste problema de alocação “salas”, “slots” e “docentes” são recursos; “disciplinas” e “sessões” são obrigações. Por isso a dimensão total da matriz de alocação é 
                 $$\text{num salas}\times\text{num.slots}\times\text{num.docentes}\times\text{num.disciplinas}\times\text{num.sessões}$$
                 
Mesmo que realisticamente o número de  entes de cada um destes tipos não seja  muito grande, o produto acaba por ser  grande: a dimensão da matriz de alocação é da ordem das dezenas ou centenas de milhar.

As restrições do tipo obrigação indicam que “algo tem de acontecer”; por exemplo

1. Toda a $$(\text{disciplina},\text{sessão})$$ tem alocado um e só um $$(\text{docente},\text{sala},\text{slot})$$
2. Toda a $$\text{disciplina}$$ tem alocado um número de $$\text{slots}$$ definido pela sua escolaridade.

As restrições do tipo limite indicam que “algo não pode acontecer”; por exemplo

1. O número de “slots” alocados a cada docente não ultrapassa um número fixado pelo seu contrato.
2. Um docente não pode ser alocado a uma disciplina para a qual não está habilitado.
3. Um docente não pode ser alocado a um “slot” se não estiver disponível nesse “slot”.
4. Todo o par $$(\text{sala},\text{slot})$$ não pode ser alocada a dois pares distintos $$(\text{disciplina},\text{sessão})$$.
5. etc.

O critério de otimalidade segue a abordagem usada em todos os problemas de alocação: maximizar um rendimento (relacionado com o cumprimento dos objetivos) e/ou minimizar um custo (relacionado com o uso dos recursos).



# Problemas de Incidência: empacotamento, cobertura, partição.

Problemas de incidência lidam essencialmente com domínios finitos, “pontos” desses domínios, subconjuntos desse domínio e com a relação de “pertença”  $$\,w\in S\,$$. 
Os dados básicos em todos estes problemas são:


    - Um conjunto finito $$\,W\subseteq \mathbb{N}\,$$ designado por **universo**.
        - O domínio de todos os subconjuntos de $$\,W\,$$, o “power-set”  de $$\,W\,$$, representa-se por   $$\,\wp(W)\,$$ ou por $$\,\mathbf{2}^W$$. É também um conjunto finito.
        - Para cada $$\,w\in W\,$$ (os “pontos”) representa-se por $$\,\hat{w}\,$$ (a “cobertura” de  $$w$$) o conjunto de todos os subconjuntos de $$W$$ que contêm  $$w$$; 
                                       $$\;\hat{w}\;\equiv\;\{S \subseteq W\,|\, w\in S\}\,$$. 
        - Equivalentemente, para todos $$\,w\in W\,$$e  $$\,S\in \wp(W)\;$$, verifica-se
                                       $$\; w\in S\;\;\text{sse}\;\; S \in \hat{w}\,$$ . $$\quad$$  
    - Uma enumeração de um subconjunto do universo $$W$$
                             $$E\;\equiv\;\{w_1, w_2, \cdots, w_N\}\quad$$com $$w_i \in W\;$$ para $$i=1..N$$
    - Uma enumeração de um subconjunto  do “powerset”  $$\,\wp(W)\,$$
                            $$F\;\equiv\;\{S_1,S_2,\cdots,S_M\}\quad$$com $$S_j \in \wp(W)\;$$ para $$j=1..M$$
                          
    - Uma **matriz de incidência**  $$\;\mathbb{A} \in \{0,1\}^{N\times M}\;$$que  verifica
                          $$\mathbb{A}_{i,j}\,=\,1\quad$$se e só se $$\quad w_i\in  S_j\quad$$se e só se  $$\quad S_j \in \hat{w_i}$$
        para todos $$\,i=1..N\,,\, j=1..M$$
| Nos problemas de incidência toda a informação sobre os pontos $$\,w_i\,$$e os conjuntos $$\,S_j\,$$ abstrai-se na matriz de incidência $$\,\mathbb{A}\,$$. Nomeadamente não  são relevantes os pontos que não pertencem à enumeração $$\,E\,$$ nem os conjuntos que não pertencem à enumeração $$\,F\,$$. |

Os problemas de incidência procuram determinar algum conjunto $$\,X\,$$ de pontos $$\,w_i\,$$ que verifica uma determinada condição, ou um conjunto $$\,Y\,$$ de subconjuntos $$\,S_j\,$$ que verifica outra condição.
Para representar essas incógnitas usamos vetores de variáveis:

    - O vetor $$\,X\,$$, que descreve um conjunto $$\,X\subseteq E\,$$  é instanciado com valores $$\,\{0,1\}^N\,$$ e  é interpretado como
                                     $$X_i\,=\,1\quad$$se e só se $$\quad w_i \in X$$
    - O vetor $$\,Y\,$$, que descreve um conjunto $$\,Y\subseteq F\,$$, é instanciado com valores $$\,\{0,1\}^M$$ e é interpretado como 
                                     $$Y_j\,=\,1\quad$$se e só se $$\quad S_j \in Y$$
                                

Para ambos os casos o tamanho dos conjuntos é dado pela soma das componentes dos vetores.
                                               $$|X|\;\equiv\;\sum_{i=1}^N\,X_i\quad$$e $$\quad |Y| \;\equiv\; \sum_{j=1}^M\,Y_j$$
                                               
Com estas interpretações, dos conjuntos $$\,X,Y\,$$e da matriz de incidência $$\,\mathbb{A}\,$$, conclui-se que: [^1]


        1. $$\,\mathbb{A}_{i,j}\cdot X_i\,=\,1\quad$$se e só se $$\quad w_i\in S_j\cap X\;$$  se e só se  $$\;w_i\in S_j\,$$ e $$\;w_i\in  X\,$$.
        2. $$\,\mathbb{A}_{i,j}\cdot Y_j\,=\,1\quad$$se e só se $$\quad S_j\in \hat{w_i}\cap Y\;$$   se e só se  $$\;w_i\in S_j\,$$ e  $$\,S_j\in Y\,$$.

**Observação**: em muitas aplicações os $$\,X_i\,$$ ou os $$\,Y_j\,$$ são pesados com retornos $$\,r_i\,$$ ou custos $$\,c_j\,$$. Nesse caso, em qualquer dos problemas que se seguem, os tamanhos $$\,|X|\,$$ e $$\,|Y|\,$$ dão lugar às somas pesadas
                                     $$\sum_{i=1}^N\,r_i\,X_i\qquad\text{e}\qquad\sum_{j=1}^M\,c_j\,Y_j$$
a maximizar nos problemas de empacotamento e a minimizar nos de cobertura. Nos problemas de partição, que na versão básica não têm critério, os pesos permitem definir um: por exemplo, maximizar $$\,\sum_i r_i\,X_i\,$$ no “point partition” ou minimizar $$\,\sum_j c_j\,Y_j\,$$ no “set partition”.

Os problemas de incidência são definidos em seguida:


## Problemas de empacotamento e co-empacotamento

Estes problemas são também designados por **“point packing” e “set packing”**, respetivamente.

**Point Packing** 

> Determinar o maior conjunto $$\,X\subseteq E\,$$que não interseta qualquer $$\,S_j\in F\,$$ em mais do que um elemento.

Atendendo à observação 1. anterior, para cada conjunto $$\,S_j\in F\,$$, o número de elementos $$\,w_i\in X\,$$ que  pertencem  a $$\,S_j\,$$ (i.e. a cardinalidade $$\,|X\cap S_j|\,$$) é dado por    $$\sum_{i=1}^N\,\mathbb{A}_{i,j}\cdot X_i$$.

Por isso o problema é caracterizado por $$\,M\,$$ limitações (uma por cada elemento de $$F$$),

                             $$\sum_{i=1}^N\,\mathbb{A}_{i,j}\cdot X_i\,\leq\,1\quad$$para  todo $$j=1,\cdots,M$$ 

e, no contexto da programação inteira binária, o critério de otimalidade  é a maximização do tamanho do conjunto $$\,X\,$$

                                                    $$\text{maximizar}\;\sum_i\,X_i$$

**Set Packing** 

> Determinar o maior conjunto $$\,Y\subseteq F\,$$que não interseta qualquer $$\,\hat{w_i}\,$$em mais do que um $$S_j\,$$. Equivalentemente, todo o $$\,w_i\,$$ está contido em quando muito um $$\,S_j\in Y$$, isto é, os conjuntos escolhidos são disjuntos dois a dois.

Da observação 2. anterior e por analogia com o problema de “point packing” o problema é caracterizado por $$\,N\,$$ limitações (uma por elemento de $$E$$)
          

                         $$\sum_{j=1}^M\,\mathbb{A}_{i,j}\cdot Y_j\,\leq\,1\quad$$para  todo $$i=1,\cdots,N$$ 
                    

e o critério de otimalidade assenta na maximização do tamanho de  $$Y$$


                                  $$\text{maximizar}\;\sum_j\,Y_j$$
                                

É óbvio que o problema “set packing” é formulado exatamente do mesmo modo que o “point packing” mas para a matriz transposta $$\,\mathbb{A}^\top\,$$.


## Problemas de cobertura e co-cobertura

Estes problemas são também conhecidos por **“point cover”** e **“set cover”**, respetivamente.

**Point Cover**

> Determinar o menor conjunto $$\,X\subseteq E\,$$que interseta todos os $$\,S_j\,$$.

Agora as restrições são obrigações, uma por cada  conjunto $$\,S_j\,$$: todos têm de intersetar $$X$$pelo menos uma vez.  Daí as restrições se escreverem


                             $$\sum_{i=1}^N\,\mathbb{A}_{i,j}\cdot X_i\,\geq\,1\quad$$para  todo $$j=1,\cdots,M$$ 
                    

e o critério de otimalidade é a minimização do tamanho de $$X$$.


                                                    $$\text{minimizar}\;\sum_i\,X_i$$

**Set Cover**

> Determinar o menor $$\,Y\subseteq F\,$$tal que todo $$\,w_i\,$$ está contido em pelo menos um elemento $$\,S_j\in Y$$.

Mais uma vez as restrições são obrigações, uma por cada elemento $$w_i$$.


                         $$\sum_{j=1}^M\,\mathbb{A}_{i,j}\cdot Y_j\,\geq\,1\quad$$para  todo $$i=1,\cdots,N$$ 
                    

e o critério de otimalidade assenta na minimização do tamanho de  $$Y$$


                                  $$\text{minimizar}\;\sum_j\,Y_j$$


## Problemas de partição e co-partição (“point partition” e “set partition”)

Estes problemas, na sua versão básica, não têm qualquer critério de otimalidade: pretende-se apenas encontrar uma solução.

**Point partition**

> Determinar um conjunto $$\,X\subseteq E\,$$que interseta cada um dos $$S_j$$
> exatamente uma vez.

As restrições são, agora, equações   

                           $$\sum_{i=1}^N\,\mathbb{A}_{i,j}\cdot X_i\,=\,1\quad$$para  todo $$j=1,\cdots,M$$ 

e, como dissemos, não há nenhum critério de otimalidade.

**Set Partition**

> Determinar um conjunto $$\,Y \subseteq F\,$$ tal que todo $$\,w_i\in E\,$$está contido em exatamente um conjunto $$\,S_j\in Y\,$$.

Igualmente as restrições são equações,

                       $$\sum_{j=1}^M\,\mathbb{A}_{i,j}\cdot Y_j\,=\,1\quad$$para  todo $$i=1,\cdots,N$$ 


### Observações
- **Viabilidade:** os problemas de empacotamento são sempre viáveis ($$\;X = \emptyset\;$$ ou $$Y=\emptyset$$). O point cover é inviável se algum $$\,S_j\,$$ não tiver pontos em $$E$$ (coluna nula em 𝔸), e o set cover é inviável se algum $$\,w_i\,$$ não estiver em nenhum $$\,S_j\,$$ (linha nula). As partições podem ser inviáveis, e por isso são essencialmente problemas SAT. Isto liga bem à discussão do capítulo sobre verificação e alocação.
- **Nomes alternativos:** o point cover é também conhecido como **hitting set**. O set partition é o **exact cover** (Sudoku, Algorithm X de Knuth).
- **Complexidade:** todos são NP-difíceis nas versões inteiras, apesar de as restrições serem lineares. Isto justifica o uso de IP ou CP.
- **Ligação ao CP-SAT:** as três famílias correspondem diretamente a restrições nativas: `AddAtMostOne` (packing), `AddBoolOr` (cover) e `AddExactlyOne` (partition). Isto dá continuidade à secção anterior sobre restrições específicas do CP.
# Aplicação a Circuitos

Circuitos descrevem computações que são decomponíveis em operações simples implementadas ao nível de cada “gate”. Uma descrição do circuito pode representar as operações das diferentes “gates” quer como uma restrição booleana quer ainda como uma restrição com a forma de uma relação linear inteira.

Adicionalmente, um circuito tem “wires” que transportam a informação ao longo do circuito. Na descrição formal de um circuito os “wires” estabelecem as ligações entre as várias “gates”; são representados por variáveis partilhadas pelas restrições que representam essas “gates”.

Os problemas onde este tipo de descrição por restrições é útil estão normalmente relacionados com a **sensibilidade** do circuito a **erros** e **avarias**. Um **erro** ocorre quando o valor de um “wire” é corrompido por um evento externo; uma **avaria** ocorre quando uma “gate” deixa de funcionar e é removida, juntamente com os “wires” que a ligam ao resto do circuito. A secção “Circuitos com Falhas” usa um terceiro modelo, probabilístico, em que uma **falha** é um valor especial produzido por uma “gate”.

A **sensibilidade** analisa a alteração das soluções de um problema (por exemplo, o EVAL ou o SAT) num circuito afetado pelo erro ou avaria.

Num circuito $$\,n\times 1\,$$ com $$\,m\,$$ “gates” um erro é modelado, no caso mais geral, pela introdução de um vetor de erros $$e\in \{0,1\}^{n+m}\,$$ (um erro em cada “input” e cada “output” de uma “gate”) que é limitado no número de componentes iguais a $$1$$. 
As avarias no circuito são modeladas por um vetor  $$\,\zeta\in \{0,1\}^{m}\,$$ (uma avaria possível por “gate”) que modifica o circuito $$C$$  , removendo as “gates” $$\,i\,$$ para as quais $$\,$$$$\,\zeta_i=1\,$$ e os “wires” vizinhos.


## Restrições booleanas

Os operadores que descrevem “gates” por restrições booleanas usam as conetivas proposicionais básicas **neg**, **or** e **and**, mas também operadores gerados a partir destas três: **nand** e **xor**.

Com exceção da negação, que é uma operação unária, todos os restantes operadores deste conjunto são binários. Assim, toda a “gate” modelada por um destes 4 operadores (**or**, **and**, **nand** e **xor**) teria necessariamente 2 “inputs”. Acresce ainda que todos estes operadores são comutativos: o resultado da operação não depende da ordem dos argumentos. Além disso, **or**, **and** e **xor** são associativos; o **nand** não é, porque em geral nand(nand(a,b),c) ≠ nand(a,nand(b,c)).

No contexto das implementações das “gates” faz sentido, por isso, estender estes operadores a um qualquer número de argumentos. O **or**, o **and** e o **xor** estendem-se por associatividade (o **xor** n-ário é a paridade); o **nand** n-ário define-se como a negação do **and** n-ário, e não por composição sucessiva. Na API Python do **Z3**, **And** e **Or** recebem argumentos organizados numa sequência, enquanto **Xor** é binário e não existe **Nand** (ambos se obtêm por composição). Neste texto usamos a notação n-ária para todos:

                            $$\mathbf{or}(x_1,\cdots,x_n)\;,\;\mathbf{nand}(x_1,\cdots,x_n)\;,\;\text{etc}$$

Devido à comutatividade e à associatividade, para o resultado da “gate” é irrelevante a posição na sequência; só interessa o valor de cada argumento e o número de vezes que ocorre.


| **Nota:** O sistema **Z3**  tem definidos dois operadores, **AtLeast** e **AtMost,** que avaliam, numa lista de argumentos, a cardinalidade dos que representam o valor lógico $$1$$. |

 Genericamente na aritmética linear inteira é também possível codificar todos estes operadores. 
 Para além das conetivas booleanas standard (**or, xor, and, nand**)  faz sentido codificar um operador booleano “maioria de $$k$$ em $$n$$” (com $$0\leq k < n\,)$$
                                                            $$\mathbf{maj}_k(x_1,\cdots,x_n)$$
definido como produzindo  $$\mathtt{True}\,$$ se e só se o número de $$x_i$$’s  com o valor $$1$$ é superior  a $$\,k$$.



## Codificação da semântica dos operadores booleanos em LIA

Como foi sendo indicado anteriormente, a descrição em LIA (“linear integer arithmetic”) de uma restrição construída com esta família de operadores é direta. No contexto do circuito, o comportamento de uma “gate” é definido por uma restrição de igualdade

                                  $$y =\,\mathbf{op}(x_1,\cdots,x_n)$$ 

sendo $$y$$ o “wire” de “output”  e $$\,(x_1,\cdots,x_n)\,$$ os “wires” dos argumentos.

Quando se usam restrições inteiras, e um sistema como o **SCIP**, para descrever uma restrição booleana

                                           $$y =\,\mathbf{op}(x_1,\cdots,x_n)$$ 

é necessário proceder à conversão dos operadores booleanos em relações inteiras.

Na seguinte tabela apresentamos, na coluna da esquerda, uma restrição booleana e, na coluna da direita, a sua equivalente na forma de um conjunto de restrições lineares inteiras. Em todas as linhas assume-se que os “wires” de entrada e de saída são variáveis binárias, com domínio {0,1}: sem esta restrição de domínio as codificações deixam de ser corretas (por exemplo, a do **or** admitiria y = 2).


| Operador                                               | Expansão em Aritmética Linear Inteira                                                               |                             |
| ------------------------------------------------------ | --------------------------------------------------------------------------------------------------- | --------------------------- |
| $$y = \mathbf{neg}(x)$$                                | $$y + x = 1$$                                                                                       |                             |
| $$y = \mathbf{xor}(x_1,\cdots,x_n)$$                   | $$y + 2\,w=z$$     $$\land$$   $$\,0\leq w \leq \lfloor n/2\rfloor$$<br>$$w\,$$ é uma nova variável | sendo $$\,z = \sum_i\,x_i$$ |
| $$y = \mathbf{or}(x_1,\cdots,x_n)$$                    | $$y \leq z\quad$$            $$\land$$  $$\;z\leq n\,y\;$$                                          | sendo $$\,z = \sum_i\,x_i$$ |
| $$y=\mathbf{nand}(x_1,\cdots,x_n)$$                    | $$y + z \leq n\;$$       $$\land$$  $$\,z\geq n\,(1-y)\;$$                                          | sendo $$\;z =\sum_i\,x_i$$  |
| $$y = \mathbf{and}(x_1,\cdots,x_n)$$                   | $$z \leq y+n-1\;$$       $$\land$$  $$\,z \geq n\,y\;$$                                             | sendo  $$\,z=\sum_i\,x_i$$  |
| $$y= \mathbf{maj}_k(x_1,\cdots,x_n)$$    para $$k< n$$ | $$z \geq (k+1)\,y\;$$ $$\land$$ $$\;z \leq k + (n-k)\,y\quad$$                                      | sendo $$\;z = \sum_i\,x_i$$ |

----------

A partir do par de operadores $$\,\mathbf{}$$$$\,\mathbf{neg}\,$$ ,  $$\mathbf{maj}_k\,$$ descrevem-se na aritmética linear inteira todos os outros operadores, exceto o **xor**: a paridade não é uma função de limiar e, por isso, o xor precisa da codificação própria da tabela anterior (com a variável auxiliar w). Na tabela seguinte, $$\,\mathbf{min}_k(x_1,\cdots,x_n)\,$$ (“minoria”) é verdadeiro se e só se o número de $$x_i$$’s com o valor 1 for no máximo k, isto é, é a negação de $$\mathbf{maj}_k$$. Por exemplo:

| Operador                               | Descrição                                                                                                                                    |
| -------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| $$y = \mathbf{min}_k(x_1,\cdots,x_n)$$ | $$y = \mathbf{neg}(w)\;$$ $$\land$$ $$\; w = \mathbf{maj}_k(x_1,\cdots,x_n)\;\,$$$$\land$$$$\;0\leq w\leq 1$$<br>$$w$$ é uma *nova* variável |
| $$y = \mathbf{or}(x_1,\cdots,x_n)$$    | $$y\,=\,\mathbf{maj}_0(x_1,\cdots,x_n)$$                                                                                                     |
| $$y = \mathbf{and}(x_1,\cdots,x_n)$$   | $$y\,=\,\mathbf{maj}_{n-1}(x_1,\cdots,x_n)$$                                                                                                 |



**Exemplo**
Problema de sensibilidade a erros

> Dado um circuito $$\,C\,$$ booleano $$\,n\times 1\,$$, e um vetor $$\,z\in \{0,1\}^n\,$$, determinar um vetor $$\,x\,$$ que seja aceite pelo circuito (i.e. $$\,C(x)=1\,$$) e que se distinga de $$\,z\,$$ em não mais do que $$t$$ posições.

Para  formalizar este problema introduz-se a variável de erro $$\,e\,$$(a determinar) e faz-se $$\,x \equiv e\oplus z\,$$.  Apesar de $$\oplus$$ não ser uma operação de LIA, esta relação é linear porque $$z$$ é constante: $$x_i = e_i$$ se $$z_i=0$$ e $$x_i = 1-e_i$$ se $$z_i=1$$. Em seguida  reescreve-se o circuito como um conjunto de restrições que descrevem a relação

                                      $$\,C(e\oplus z) = 1$$

Finalmente acrescenta-se a restrição

                                            $$\sum_i\,e_i \leq t$$

Em alternativa pode-se acrescentar um critério de otimização

                                    $$\,\text{minimizar}\,\sum_i\,e_i$$

e comparar o mínimo obtido com o limite $$t$$. O mínimo de $$\,\sum_i e_i\,$$ é a distância de Hamming de $$z$$ ao conjunto dos inputs aceites pelo circuito.


## Circuitos com Falhas

A grande maioria dos circuitos físicos de grande dimensão e complexidade introduz falhas de funcionamento que derivam de certas componentes não produzirem o resultado previsível ou, simplesmente, não produzirem qualquer resultado. Estas situações, designadas por **falhas**, são modeladas de forma probabilística através da noção de *probabilidade de falha*. Este modelo é diferente do das avarias (remoção de “gates”) referidas no início da secção.


![Redundância: várias  componentes $$C_i$$ desempenham a mesma função](https://paper-attachments.dropboxusercontent.com/s_5A397207E30991E5832E9316F7AAB15C7884F6A472D8BA4CCDCF7E8EABEE30AB_1759912008127_redundancia.png)


Sendo as falhas inevitáveis, é prudente definir estratégias para diminuir os seus efeitos. Tal é feito introduzindo **redundância**: isto é, tendo várias componentes do circuito a desempenhar a mesma função, com os mesmos “inputs”, e em seguida obter um “resultado mais provável” através do “output” mais frequente nas várias componentes.


Para modelar a ocorrência de falhas num circuito pode-se usar lógica inteira ternária de valores $$\{\,-1,0,1\}\,$$; o valor $$-1$$  designa-se por  “falha”.

Neste modelo:

    - As conectivas standard (**xor, and)** são operadores $$n$$-ários que, perante um argumento “falha” dão sempre um resultado “falha”. Se nenhum argumento é “falha” (todos são ≥ 0), o resultado, com  probabilidade $$\,(1-\varepsilon)\,$$, é dado pela tabela de verdade dos operadores ou então, com uma “probabilidade” $$\,\varepsilon\,$$, é  “falha”.
    - O resultado da expressão $$\,\mathbf{maj}_k(x_1,\cdots,x_n)\,$$  é redefinido do modo seguinte: sejam $$\,k_0\,$$  o número de “inputs” $$x_i\geq 0\,$$ e  $$\,k_1\,$$ o número de $$\,x_i\geq 1\,$$; então
        -  se $$\,k\geq k_0\,$$ o resultado é “falha”, senão
        - se $$\,k \geq k_1\,$$ o resultado é $$\,0\,$$, senão
        - o resultado é $$\,1\,$$

Num circuito a função das “gates” $$\,\mathbf{maj}_k\,$$  é a de criar redundância que possa corrigir as eventuais falhas introduzidas pelas “gates” $$\,\mathbf{xor}\,$$ e $$\,\mathbf{and}\,$$. Assume-se que as próprias “gates” $$\mathbf{maj}_k$$ nunca falham: a redundância só funciona se o mecanismo de votação for fiável.


Um exemplo comum pode-se definir em torno das seguintes hipóteses:

        - todas as “gates”  $$\,\mathbf{maj}_k\,$$ implementam sempre a maioria simples; isto é, tem-se sempre $$\,k=\lfloor n/2\rfloor$$ .$$\,$$
        - a probabilidade de falha é a mesma para todas as gates $$\mathbf{xor}$$ e  é representada pela constante $$\,\varepsilon\,$$; a probabilidade de falha das “gates” $$\,\mathbf{and}\,$$ é também uma constante $$\,\chi\,$$; ambas as constantes  fazem parte da definição do circuito.

Os “wires” de um circuito com $$\,n\,$$ “inputs” e $$m$$ “gates” formam uma sequência de $$\,n+m\,$$ variáveis  $$\,w_i\,$$  que tomam valores no domínio $$\{-1,0,1\}\,$$; as primeiras $$\,n\,$$ variáveis representam “inputs” do circuito; as restantes $$\,m\,$$ variáveis representam os “outputs” das várias “gates”.

Cada “gate”  $$\,j\in\{1..m\}\,$$ do circuito é representada por um tuplo

                                         $$\,g_j\;\equiv\;\langle\,\mathsf{op}\,,\,i_0\,,\,i_1,\cdots,i_n\,\rangle$$

em que:

    - $$\mathsf{op}\;$$ é um “tag” no conjunto $$\,\{\mathtt{"xor"}\,,\,\mathtt{"and"}\,,\,\mathtt{"maj"}\}\,$$ que identifica o operador da “gate” 
    - $$\,i_0\,$$ é o índice do “wire” de output;
    - $$i_1,\cdots,i_n\,$$ é a sequência dos índices dos “wires” de input; um mesmo “wire” pode repetir-se, e o número de inputs pode variar entre quaisquer duas  “gates”  (mesmo com o mesmo $$\,\mathsf{op}\,$$).
    

A representação do circuito está **topologicamente ordenada** se, para todas as “gates”, se verifica $$\,i_0 > \max\{i_1,\cdots,i_n\}\,$$. Assume-se sempre que esta condição se verifica. Com os primeiros $$n$$ “wires” a serem os inputs do circuito, pode tomar-se $$i_0 = n+j$$.

A partir da descrição do circuito, pode-se determinar uma restrição

                                                             $$\,\phi_j\,\equiv\,\mathcal{R}_\mathsf{\mathsf{op}}(w_{i_0}\,,\,w_{i_1}\,,...\,,w_{i_n})$$

entre as variáveis $$\,w_i\,$$  (“inputs” e “output”) que intervêm nessa gate.  

A forma da restrição é determinada pelo operador $$\,\mathsf{op}\,$$ com a codificação  $$\,\mathcal{R}_\mathsf{op}\;$$que definimos atrás. Essencialmente esta codificação depende apenas do tipo de “gate” e, por isso, existem só três codificações que é necessário programar. A restrição específica de cada “gate” obtém-se aplicando uma destas codificações aos “wires” apropriados.

As probabilidades de falha não entram diretamente nas restrições, porque um modelo SAT/LIA é determinístico. Introduz-se, para cada “gate” $$j$$ de tipo xor ou and, uma variável binária $$f_j$$ (“a gate falhou”): se $$f_j=1$$ a saída é −1; se $$f_j=0$$ a saída segue a tabela de verdade (ou é −1 se algum input for −1). A restrição $$\phi_j$$ dessas “gates” passa assim a envolver também $$f_j$$. Cada atribuição dos $$f_j$$ é um cenário de falhas, com probabilidade
                                       $$\prod_j \varepsilon_j^{\,f_j}\,(1-\varepsilon_j)^{1-f_j}$$
em que $$\varepsilon_j$$ é $$\varepsilon$$ ou $$\chi$$ conforme o tipo da “gate”. Como o logaritmo desta probabilidade é linear nos $$f_j$$, pode limitar-se o número de falhas ($$\sum_j f_j\leq t$$) ou procurar o cenário mais provável com um critério linear.

O modelo do circuito é formado pelo conjunto de todas estas restrições

                                             $$\mathcal{M}\,=\,\bigwedge_{j=1}^m\,\phi_j$$

Uma aplicação típica consiste em verificar que a redundância introduzida pelas “gates” $$\mathbf{maj}$$ consegue anular as falhas nas “gates” $$\mathbf{xor}$$ e $$\mathbf{and}$$. Com $$\varepsilon,\chi>0$$ há sempre alguma probabilidade de a saída falhar; por isso a propriedade verifica-se para um número limitado de falhas: não existe nenhum cenário com no máximo $$t$$ falhas em que a saída do circuito seja −1. Ou seja, a fórmula
                                       $$\mathcal{M}\;\land\;\sum_j f_j\leq t\;\land\;w_{n+m}=-1$$
tem de ser insatisfazível (UNSAT), sendo $$w_{n+m}$$ o “wire” de saída do circuito. Se for satisfazível, o modelo devolvido pelo “solver” é um cenário de falhas que o circuito não tolera.


# Aplicações a Problemas de Grafos

Essencialmente um grafo $$\,\mathcal{G}\,$$ é definido por dois conjuntos enumerados (finitos ou não): um conjunto $$\,\mathcal{V}\,$$ , cujos elementos se designam por **nodos** ou **vértices** , e um conjunto $$\,\mathcal{E}\,$$cujos elementos se designam por **ramos**, **arcos** ou **“edges”**.

                                                        $$\,\mathcal{G}\;\equiv\;\langle\,\mathcal{V},\mathcal{E}\,\rangle$$

Neste curso os grafos são sempre topológicos; isto é, existe uma **topologia** que define associações entre cada ramo $$\,r\,$$ e o conjunto dos seus **nodos vizinhos**  e, simultaneamente, entre cada nodo $$\,a\,$$e o conjunto dos seus **ramos vizinhos**.

Por exemplo, 

    - um grafo é **orientado** quando a topologia associa a cada ramo $$\,r\,$$ um par orientado de nodos $$\,(a,b)\,$$; o primeiro elementos do par é a **origem** de $$\,r\,$$ e o segundo elemento do par é o **destino** de $$\,r\,$$.
    - Se o grafo for **não-orientado** a topologia associa a cada ramo $$\,r\,$$ um conjunto $$\,\{a,b\}\,$$ com dois nodos distintos: não estão aqui identificados origens ou destinos. 

A topologia determina também a noção de **ramo vizinho** : o ramo $$\,r\,$$ é vizinho do nodo $$\,a\,$$ se e só se $$\,a\,$$ é um nodo vizinho de $$\,r\,$$.

Obviamente não estão contemplados os “lacetes” (ramos com um só nodo vizinho). Este tipo de grafos requer uma topologia que use “multi-sets”. Existem outras variantes destas topologias que não vão ser aqui abordadas porque não são relevantes aos problemas que vamos analisar.

Muitos problemas de planeamento ocorrem em redes cuja topologia é descrita por um grafo. Quase todas são redes de comunicações ou redes de distribuição de serviços (eletricidade, água, gaz) mas ainda, numa categoria própria, temos as redes sociais.

Nestas redes a abstração essencial é a de ***ligação*** ou **“*****link*****"**. De forma abstrata um “link” é uma via onde flui algo: esse fluxo pode ser informação (nas redes de comunicações), pode ser energia  ou um fluido (água, gaz) e pode ainda, nas redes sociais, ser *identidades*.  O fluxo num “link” pode ou não ser quantificado (por números inteiros ou racionais) mas pode simplesmente ter uma interpretação booleana: existe ou não existe. 

A forma como um grafo modela a topologia de uma rede segue duas abordagens:


1. **Link-as-Edge** 
    Neste modo cada “link” tem identificados uma só origem e um só destino e o fluxo prossegue da origem para o destino. O grafo usa ramos para representar “links” e nodos para representar as origens e destinos desses “links”.
2. **Link-as-Node** 
    Neste modo, cada “link” não tem necessariamente identificados uma origem e um destino. No entanto existe sempre uma identificação do sentido do fluxo. 
    Os “links” estão relacionados entre si através de relações do tipo “tem-acesso-a” ou “comunica-com”. Um “link” pode estar relacionado, com a mesma relação ou com relações diferentes, com vários outros “links”. O grafo representa os “links” por nodos e as relações por ramos entre esses nodos. Caso existam várias relações distintas cada um fica associada a um identificador que ocorre como marca (“label”) dos ramos que a representam.
       
----------

**Exemplos**
Sistemas de transporte são um exemplo frequente de redes modeladas por grafos e, nesses modelos ocorrem redes modeladas na abordagem “link-as-edge” e na abordagem “link-as-node”.

Um exemplo da 1ª abordagem é uma rede de metropolitano em que os nodos representam estações e os ramos representam ligações diretas entre a origem e o destino. O grafo seguinte ilustra uma tal rede; note-se que, entre o mesmo par de estações, podem existir ligações diretas mas também caminhos que usem estações intermédias.

![Rede de metro; modelo “link-as-edge”](https://paper-attachments.dropbox.com/s_5A397207E30991E5832E9316F7AAB15C7884F6A472D8BA4CCDCF7E8EABEE30AB_1603628813448_link-as-edge.png)



Um exemplo da 2ª abordagem a uma  rede de metropolitano considera-a constituída por linhas circulares que, por simplicidade, vamos supor que têm apenas um sentido de fluxo.  Como o tráfego flui permanentemente, sem origem e destinos determinados, as linhas são representadas por nodos do grafo. Neste exemplo inclui-se duas relações: a primeira, representada a negro,  é a relação não orientada “liga com”  ; a segunda é uma relação orientada que indica a existência de uma fuga de emergência e o sentido dessa fuga.



![Rede de metro; modelo “link-as-node”](https://paper-attachments.dropbox.com/s_5A397207E30991E5832E9316F7AAB15C7884F6A472D8BA4CCDCF7E8EABEE30AB_1603629162464_link-as-node.png)




----------


## Problema do Corte Mínimo
> Dado um grafo não-orientado $$\,\mathcal{G}=\langle\mathcal{V},\mathcal{E}\rangle\,$$ e dois nodos  $$\,s,t\in\mathcal{V}\,$$, pretende-se determinar o menor conjunto de ramos $$\,X \subseteq \mathcal{E}\,$$tal que todo o caminho $$\,s\leadsto t\,$$ contém algum ramo $$r\in X\,$$.

O conjunto $$\,X\,$$ designa-se por **corte mínimo** relativo ao par $$\,s,t\,$$ porque se $$\,X\,$$ “for cortado” do grafo (i.e. os seus ramos forem removidos) não é possivel ligar os dois nodos por um caminho.

**De grafos para problema de incidência** 


    - Pela definição de grafo, ambos os conjuntos $$\,\mathcal{V}\,$$e $$\,\mathcal{E}\,$$são enumerados.  Sejam $$\,n\equiv|\mathcal{V}|\,$$ e $$\,m \equiv |\mathcal{E}|\,$$ o número total de nodos e o número total de ramos.
    
    - Um subconjunto  $$\,\upsilon\subseteq \mathcal{V}\,$$ de nodos pode ser descrito por um vetor de $$\,\upsilon \in \{0,1\}^{n}\,$$ com a interpretação: $$\,\upsilon_i = 1\;$$sse o $$i$$-ésimo nodo está contido no conjunto $$\,\upsilon$$.
    
    - Igualmente cada conjunto de ramos $$\,S \subseteq \mathcal{E}\,$$ é descrito por um vetor de bits com a interpretação: $$\,S_j=1\,$$se e só se o $$j$$-ésimo ramo está contido no conjunto $$S$$.
    
    - Nomeadamente todos os caminhos no grafo são determinados pelo conjunto $$\,S\subseteq \mathcal{E}\,$$ dos seus ramos.

A formalização do problema do corte mínimo como problema de incidência segue os passos:


1. O universo do problema é o conjunto $$\,\mathcal{E}\,$$ dos ramos do grafo. 
2. Os conjuntos $$\,S_1,\cdots,S_k\,$$ do problema de incidência são os caminhos no grafo $$\,s\leadsto t\,$$.
3. A representação vetorial dos vários $$S_j$$ determina uma **matriz de incidência** 
                                   $$\,A  \in \{0,1\}^{m\times k}$$
    com a interpretação
                   $$A_{i,j}\,=\,1 \;\text{sse}\;$$o o $$i$$-ésimo ramo está contido no caminho $$S_j$$

Para interromper o caminho $$\,S_j\,$$ basta remover um dos seus ramos. Assim determinar o corte mínimo $$\,X\,$$é um *problema “point cover”:* 

> determinar o menor conjunto de ramos que interseta todos os caminhos $$\,S_j$$.


          $$\text{minimizar}\quad\sum_{i=1}^m\,X_i\quad$$sujeito às restrições
                                      $$\sum_{i=1}^m\,A_{i,j}\,X_i \,\geq\, 1\qquad$$para todos $$\,j=1\cdots k$$ 


## Problema do corte seguro (robusto a uma falha)

Nas condições do problema anterior:

> Dado um grafo não-orientado $$\;\mathcal{G}=\langle\mathcal{V},\mathcal{E}\rangle\;$$ e dois nodos $$\,s,t\in\mathcal{V}\,$$, determinar o maior conjunto de ramos $$\,X\subseteq\mathcal{E}\,$$  tal que, removidos os ramos de $$X$$, a ligação $$\,s\leadsto t\,$$ sobrevive à falha de qualquer outro ramo; i.e. para todo o ramo $$\,r\in\mathcal{E}\,$$  existe um caminho $$\,S_j\,$$  com $$\;S_j\cap(X\cup\{r\})=\emptyset\;$$  ou, equivalentemente, $$\,A_{r,j}=0\,$$  e $$\,\sum_i A_{i,j}\,X_i=0\,$$.

*Hipótese:* $$\,\mathcal{G}\,$$ não tem pontes $$s$$-$$t$$  (ramos que pertencem a todos os caminhos $$\;s\leadsto t$$ ); caso contrário, nem $$\,X=\emptyset\,$$ é admissível.

A restrição tem a forma $$\forall r\;\exists j$$ . A quantificação universal é uma conjunção de restrições, que IP admite diretamente; a existencial é uma disjunção (a palavra “existe” no enunciado faz suspeitar que assim seja) e tem de ser transformada numa conjunção de relações LIA.

Seja  $$\;J_r=\{\,j\mid A_{r,j}=0\,\}\;$$o conjunto dos caminhos que não usam o ramo $$\,r\,$$. Introduz-se uma variável binária $$\,c_j\,$$ por caminho, com o significado “o caminho $$\;S_j\;$$ é mantido” (não contém ramos de $$X$$), e constantes $$\;M_j=|S_j|=\sum_i A_{i,j}\;$$ . Como “$$S_j\,$$ evita $$\,X\,$$” não depende de  $$\,r\,$$, basta uma variável por caminho, e não uma por par $$\,(r,j)\,$$. 
A formalização é:
$$\text{maximizar}\quad\sum_{i=1}^m X_i\quad\text{sujeito às restrições}\quad\left\{\begin{array}{ll}\sum_{i=1}^m A_{i,j}\,X_i\le(1-c_j)\,M_j & j=1..k\\ \sum_{j\in J_r} c_j\ge 1 & r=1..m\end{array}\right.$$

Note-se que, na primeira família de restrições, tem-se

    - quando $$\,c_j=0\,$$ , a restrição respetiva é $$\,\sum_i A_{i,j}\,X_i\le M_j\;$$, que qualquer $$X\,$$satisfaz.
    - quando $$\,c_j=1\,$$, transforma-se em  $$\,\sum_i A_{i,j}\,X_i\le 0\;$$, o que força $$\,X_i=0\,$$ em todos os ramos de $$\,S_j\,$$. 

A segunda família de restrições exige que, para cada falha possível $$\,r\,$$, haja pelo menos um caminho mantido que não usa o ramo $$\,r\,$$.


## Corte máximo (*max-cut*)

Seja $$\mathcal{G}=(\mathcal{V},\mathcal{E})$$ um grafo não orientado com $$n=|\mathcal{V}|$$ nodos e pesos $$w_e \ge 0$$ nos ramos. Um **corte** é uma partição $$(S,\ \mathcal{V}\setminus S)$$ dos nodos. O seu peso é o peso dos ramos que a atravessam:

$$W(S) \;=\; \sum_{e \in \delta(S)} w_e ,\quad\text{sendo}\quad \delta(S)=\{\,(u,v)\in\mathcal{E} \mid u\in S,\ v\notin S\,\}$$

O problema *max-cut* consiste em determinar $$S \subseteq \mathcal{V}$$ que maximiza $$W(S)$$. É um problema NP-difícil (a versão de decisão é uma das 21 NP-completas de Karp).

**Formulação em CP**
Usamos uma variável booleana por nodo e uma por ramo:

$$x_v \in \{0,1\}\ \ (x_v = 1 \Leftrightarrow v \in S), \qquad y_e \in \{0,1\}\ \ (y_e = 1 \Leftrightarrow e \in \delta(S))$$

O ramo $$e=(u,v)$$ está no corte se e só se os extremos estão em lados diferentes, isto é, $$y_e = x_u \oplus x_v$$. Com a codificação LIA da gate `xor` pelo conjunto de inequações

                   $$\{\,y_e \le x_u + x_v ,\quad y_e + x_u + x_v\le 2  ,\quad y_e \ge |x_u - x_v| \,\}$$

o problema fica:
$$\begin{aligned} \max_{x,\,y}\quad & \sum_{e \in \mathcal{E}} w_e\, y_e \\ \\ \text{sujeito a}\quad & y_e \le x_u + x_v ,\quad y_e + x_u + x_v \le 2  && \text{para todo ramo}\; e=(u,v) \in \mathcal{E} \\ & x_{v_0} = 0 \\ & x \in \{0,1\}^{n},\ y \in \{0,1\}^{|\mathcal{E}|} \end{aligned}$$
Notas:

- Como $$w_e \ge 0$$ e se maximiza, $$y_e$$ só é «empurrado» para cima. Por isso a restrição   $$y_e \ge |x_u - x_v|$$  é redundante e pode omitir-se. Se não fosse omitida a restrição tinha de se reescrever como $$\,(y_e + x_u \geq x_v)\land(y_e + x_v \geq x_u)\;$$.
- $$S$$ e $$\mathcal{V}\setminus S$$ definem o mesmo corte. Fixar $$x_{v_0}=0$$, para um nodo arbitrário $$v_0$$, elimina esta simetria e reduz o espaço de procura para metade.

**Relaxação em otimização cónica (SDP)**


> Para entender esta formulação e a terminologia usada é conveniente ler primeiro o Capítulo 2a: Programação Cónica

Mudamos para variáveis de *spin*, $$s_v = 1 - 2x_v \in \{-1,+1\}$$.  
Agora o ramo $$(u,v)$$ é cortado se e só se $$s_u s_v = -1$$, ou seja, $$y_e = \frac12(1 - s_u s_v)$$. 

Seja $$L = D - W$$ a matriz laplaciana do grafo: $$L_{vv} = \sum_{u} w_{uv}$$ e $$L_{uv} = -w_{uv}$$.

| Aqui, $$D$$ é a **matriz dos graus**: uma matriz diagonal $$n \times n$$ em que cada entrada da diagonal é o grau (pesado) do nodo correspondente, isto é, a soma dos pesos dos ramos que lhe estão ligados: $$D_{vv} = \sum_{u} w_{uv}$$ e $$D_{uv} = 0$$ para $$u \neq v$$.<br>$$W$$ é a **matriz dos pesos** (adjacência pesada): $$W_{uv} = w_{uv}$$ quando $$(u,v) \in \mathcal{E}$$ e $$0$$ nos outros casos, com $$W_{vv} = 0$$. |


Como $$s^\top L s = \sum_{(u,v)\in\mathcal{E}} w_{uv}(s_u - s_v)^2$$,   tem-se

            $$W(S) \;=\; \frac12 \sum_{(u,v)\in\mathcal{E}} w_{uv}\,(1 - s_u s_v) \;=\; \frac14\, s^\top L\, s \;=\; \frac14\,\langle L,\ s s^\top \rangle$$

A matriz $$X = s s^\top$$ caracteriza-se exatamente por:

                     $$X \succeq 0 ,\qquad X_{vv} = 1\ \ \forall v \in \mathcal{V} ,\qquad \mathrm{rank}(X) = 1$$

A única restrição não convexa é $$\mathrm{rank}(X)=1$$. Retirando-a obtém-se a **relaxação semidefinida** (Goemans–Williamson):

$$\begin{aligned} \mathrm{SDP} \;=\; \max_{X}\quad & \frac14\, \langle L, X \rangle \\ \text{s.a.}\quad & X_{vv} = 1 && \forall\, v \in \mathcal{V} \\ & X \in \mathcal{K}^{sdp}_{n} \end{aligned}$$

Cada solução inteira dá uma solução viável da relaxação, logo $$\mathrm{MC} \le \mathrm{SDP}$$. O problema dual é

$$\min_{z \in \mathbb{R}^n}\ \sum_{v \in \mathcal{V}} z_v \qquad \text{s.a.}\quad \mathrm{Diag}(z) - \frac14 L \;\in\; \mathcal{K}^{sdp}_n$$

Pela dualidade fraca, qualquer $$z$$ viável é um certificado de que nenhum corte pesa mais do que $$\sum_v z_v$$.

**Arredondamento.** Fatoriza-se $$X = V^\top V$$; as colunas $$\mathbf{v}_v$$ são vetores unitários com $$\mathbf{v}_u^\top \mathbf{v}_v = X_{uv}$$. Escolhe-se uma direção aleatória $$r \sim \mathcal{N}(0, \mathrm{Id}_n)$$ e define-se

$$S = \{\, v \in \mathcal{V} \mid r^\top \mathbf{v}_v \ge 0 \,\}$$

O ramo $$(u,v)$$ é cortado com probabilidade $$\theta_{uv}/\pi$$, onde $$\cos\theta_{uv} = X_{uv}$$. Daqui resulta

$$\mathbb{E}\big[W(S)\big] \;\ge\; \alpha\cdot \mathrm{SDP} \;\ge\; \alpha \cdot \mathrm{MC}, \qquad \alpha = \min_{0 < \theta \le \pi} \frac{2}{\pi}\,\frac{\theta}{1-\cos\theta} \approx 0.87856$$

A matriz $$X$$ ótima é em geral **singular**, logo a fatorização de Cholesky (que exige $$X \succ 0$$) pode falhar. Usa-se a decomposição espectral $$X = U\Lambda U^\top$$, com $$V = \Lambda^{1/2} U^\top$$.

**Exemplo: o ciclo** $$C_5$$
Sejam $$\mathcal{V}=\{0,\cdots,4\}$$, $$\mathcal{E}=\{(k,\,k+1 \bmod 5)\}$$ e $$w_e = 1$$. O laplaciano é

$$L = \begin{pmatrix} 2 & -1 & 0 & 0 & -1 \\ -1 & 2 & -1 & 0 & 0 \\ 0 & -1 & 2 & -1 & 0 \\ 0 & 0 & -1 & 2 & -1 \\ -1 & 0 & 0 & -1 & 2 \end{pmatrix}$$


- **CP:** um ciclo ímpar não é bipartido, logo não é possível cortar os 5 ramos. Por exemplo, $$S=\{0,2\}$$ corta 4, portanto $$\mathrm{MC}=4$$.
- **SDP:** o ótimo é atingido com os vetores do plano $$\mathbf{v}_k = \big(\cos\frac{4\pi k}{5},\ \sin\frac{4\pi k}{5}\big)$$. Cada ramo faz um ângulo de $$144^\circ$$, isto é, $$X_{k,k+1} = \cos\frac{4\pi}{5} = -\frac{1+\sqrt5}{4}$$, e assim

$$\mathrm{SDP} \;=\; \frac12 \sum_{e\in\mathcal{E}} (1 - X_e) \;=\; \frac52\Big(1+\cos\frac{\pi}{5}\Big) \;=\; \frac{25 + 5\sqrt5}{8} \;\approx\; 4.5225$$


- **Dual:** pela simetria do ciclo, $$z_v = \mathrm{SDP}/5$$ para todo $$v$$. Então $$\mathrm{Diag}(z) - \frac14 L$$ tem valor próprio mínimo $$\frac{\mathrm{SDP}}{5} - \frac14\lambda_{\max}(L) = \frac{5+\sqrt5}{8} - \frac{5+\sqrt5}{8} = 0$$, logo é viável, e o valor dual coincide com o primal.

A razão $$\mathrm{MC}/\mathrm{SDP} \approx 0.8845$$ está muito próxima de $$\alpha$$: o $$C_5$$ é praticamente o pior caso para esta relaxação. Note-se também que a solução ótima tem característica 2 e não 1, o que mostra que a relaxação não é exata.

**Notebook.** O notebook Marimo `[cap2_max_cut_frontend.py](https://github.com/jmvalenca/LC/blob/main/cap2/cap2_max_cut_frontend.py)`, na pasta `cap2/` do repositório [jmvalenca/LC](https://github.com/jmvalenca/LC), resolve este exemplo: o modelo CP em CP-SAT (OR-Tools), a SDP primal e a dual em CVXPY (com o solver Clarabel) e o arredondamento de Goemans–Williamson. Pode usar-se o ciclo C₅ ou um grafo aleatório, com número de nodos, densidade, pesos e semente ajustáveis. As funções usadas pelo notebook estão em `[cap2_max_cut_backend.py](https://github.com/jmvalenca/LC/blob/main/cap2/cap2_max_cut_backend.py)`, uma por célula e importáveis como de um módulo Python; a última célula desse ficheiro é a classe de testes, que se corre com `pytest cap2/cap2_max_cut_backend.py`. Dependências: `marimo`, `numpy`, `ortools`, `cvxpy`, `clarabel`, `pytest` (para os testes).


## Problema do Caixeiro Viajante

O **TSP** (“travelling salesman problem”) é um dos problemas clássicos da teoria de grafos. Essencialmente pretende


> Dado um grafo $$\,\mathcal{G}\equiv\langle\mathcal{V},\mathcal{E}\rangle\,$$, não orientado e ligado, com um custo $$c_j \ge 0$$ associado a cada ramo $$j$$, construir um caminho fechado que contenha todos os nodos do grafo sem repetições (vulgarmente designado como  ciclo Hamiltoniano) e cujo custo total, isto é, a soma dos custos dos seus ramos, seja mínimo.

Um grafo não-orientado é *ligado* quando  existe sempre um caminho entre quaisquer dois nodos distintos. Num tal grafo cada nodo tem, pelo menos, um ramo vizinho.

Alguma notação:

        1. Para cada nodo $$\,a\in\mathcal{V}\,$$ representamos por $$\,\delta(a)\,$$ o conjunto dos ramos vizinhos de $$\,a\,$$.
        2. Para cada sub-conjunto  próprio $$\,A\subset \mathcal{V}\,$$, representamos por $$\,\delta(A)\,$$ o conjunto dos ramos que ligam a um nodo em $$\,A\,$$ e a um nodo fora de $$\,A\,$$.

Para formalizar o TSP precisamos de caracterizar melhor o sentido da expressão “caminho fechado”. Para isso define-se


    1. Um **ciclo** em $$\,\mathcal{G}\,$$ é um sub-grafo ligado  $$\,L\subseteq \mathcal{G}\,$$  em que todos os nodos têm grau $$\,2\,$$.
    2. Um ciclo $$\,H\subseteq\mathcal{G}\,$$ diz-se **Hamiltoniano** quando contém todos os nodos do grafo $$\,\mathcal{G}\,$$ sem repetições.

Nestas circunstâncias,

> na formalização do TSP,  a expressão “caminho fechado” significa  “ciclo Hamiltoniano”.
----------

**Exemplo** 

![](https://paper-attachments.dropbox.com/s_5A397207E30991E5832E9316F7AAB15C7884F6A472D8BA4CCDCF7E8EABEE30AB_1604169472544_tsp-grafo.png)


Neste grafo o conjunto de nodos é enumerado como $$\,\mathcal{V}\equiv\{ a\cdots f\}\,$$ $$\,$$e o conjunto de ramos é enumerado como $$\,\mathcal{E}\equiv \{ 0\cdots 7\}\,$$. Um ciclo Hamiltoniano é, por exemplo, o caminho 

                               $$H\,\equiv\,\{1,2,3,4,5,6\}$$      

Note-se que qualquer ciclo que contenha o ramo $$0$$ ou o ramo $$7$$ nunca é Hamiltoniano. De facto este é o único ciclo Hamiltoniano do grafo.

Exemplos da função $$\,\delta\,$$ neste grafo

                                    $$\delta(a) = \{0,4,5\}\quad,\quad\delta(b) = \{0,1,6,7\}\quad,\quad\text{etc.}$$  
            

Seja $$\,A=\{a,b,d\}\,$$ ; então

                                     $$\,\delta(A)\;\equiv\;\{1,4,7\}\,$$ 

Os ramos 0, 5 e 6 não entram porque têm os dois extremos em $$\,A\,$$.

----------

Para formalizarmos o TSP temos de ter em consideração que a incógnita $$\,H\,$$ vai ser instanciada com um conjunto de ramos e, por isso, vai ser codificado num “array” com $$\,m\,$$ componentes binárias (uma por ramo, isto é, $$m = |\mathcal{E}|$$) interpretado como

            $$H_j = 1\quad \text{sse}\;$$o $$j$$-ésimo ramo de $$\,\mathcal{G}\,$$ pertence ao caminho $$H$$

As restrições do problema são


1. Como $$\,H\,$$ é um caminho cíclico, para cada nodo $$a$$ nesse caminho existem exatamente dois ramos vizinhos de $$\,a\,$$ que pertencem a $$\,H\,$$. Isto é  o conjunto de ramos  $$\;\delta(a)\cap H\,$$ tem exatamente dois elementos.
    Como o ciclo é hamiltoniano, todos os nodos $$\,a\in\mathcal{V}\,$$ pertencem a $$H$$.
    Estas restrições escrevem-se
                    $$\sum_{j\in \delta(a)}\,H_j \,=2\quad$$para todo  $$\;a\in \mathcal{V}$$ 
![](https://paper-attachments.dropbox.com/s_5A397207E30991E5832E9316F7AAB15C7884F6A472D8BA4CCDCF7E8EABEE30AB_1604172534447_tsp-grafo1.png)

2. As restrições de grau não chegam: são satisfeitas por qualquer união de ciclos disjuntos que cubra todos os nodos (subciclos). Para as excluir, considere-se um conjunto de nodos $$A$$ com $$\emptyset \ne A \subsetneq \mathcal{V}$$. Como o ciclo Hamiltoniano passa por todos os nodos, visita nodos de $$\,A\,$$ e nodos de $$\mathcal{V} \setminus A$$; ao percorrê-lo, de cada vez que sai de $$\,A\,$$ tem de voltar a entrar. Por isso o ciclo atravessa o corte $$\delta(A)$$ um número par de vezes e, pelo menos, duas (ver a figura acima). Pelo contrário, se a solução fosse formada por vários subciclos, tomando para $$\,A\,$$ os nodos de um deles,  ter-se-ia $$\sum_{j \in \delta(A)} H_j = 0$$.
    Estas restrições escrevem-se
                    $$\sum_{j \in \delta(A)} H_j \ge 2 \quad \text{para todo} \ \ \emptyset \ne A \subsetneq \mathcal{V}$$


Em resumo, tomando $$\delta$$ sobre conjuntos de nodos, 

                    $$\delta(A)=\{(u,v)\in\mathcal{E} \mid u\in A,\ v\notin A\}$$ , com $$\delta(a)=\delta(\{a\})$$, 

o TSP formula-se como:


                    $$\begin{aligned} \min_{H}\quad & \sum_{j\in\mathcal{E}} c_j\,H_j \\ \text{s.a.}\quad & \sum_{j\in\delta(\{a\})} H_j = 2 && \forall\, a\in\mathcal{V} \\ & \sum_{j\in\delta(A)} H_j \ge 2 && \forall\, \emptyset\ne A\subsetneq\mathcal{V} \\ & H\in\{0,1\}^{m} \end{aligned}$$

Como o número de restrições é muito elevado obter uma solução que satisfaça todas as restrições vai ser muito complexo. Nomeadamente é preciso percorrer todos os subconjuntos próprios $$\,A\,$$ dos nodos do grafo e o número desses conjuntos é exponencial no número de nodos do grafo. 

**Notebook.** O notebook Marimo `[cap2_tsp_frontend.py](https://github.com/jmvalenca/LC/blob/main/cap2/cap2_tsp_frontend.py)`, na pasta `cap2/` do repositório [jmvalenca/LC](https://github.com/jmvalenca/LC), resolve este problema por geração preguiçosa de restrições: o modelo começa só com as restrições de grau e, sempre que a solução do CP-SAT (OR-Tools) tem vários subciclos, acrescenta a restrição de corte de cada subciclo, até obter um único ciclo. O resultado é verificado com a restrição global `AddCircuit` do CP-SAT. Pode usar-se o grafo do exemplo acima (com custos unitários ou aleatórios) ou um grafo euclidiano aleatório, com número de nodos e semente ajustáveis. As funções usadas pelo notebook estão em `[cap2_tsp_backend.py](https://github.com/jmvalenca/LC/blob/main/cap2/cap2_tsp_backend.py)`, uma por célula e importáveis como de um módulo Python; a última célula desse ficheiro é a classe de testes, que se corre com `pytest cap2/cap2_tsp_backend.py`. Dependências: `marimo`, `numpy`, `ortools`, `matplotlib`, `pytest` (para os testes).



# Programação Inteira Disjuntiva (DIP) [^2]


> A construção que vamos apresentar  é a formulação disjuntiva de Balas (E. Balas, Disjunctive Programming, Annals of Discrete Mathematics 5, 1979).

Na lógica da aritmética linear inteira, os *predicados* a $$n$$ variáveis $$\,x_1,\cdots,x_n$$, são definidos por inequações com a forma genérica

                              $$\phi(x) \,\equiv\; c_1\cdot x_1 + \cdots + c_n\cdot x_n \,\leq\, c_0$$

em que as constantes $$\,c_0,c_1,\cdots,c_n\,$$ são inteiros arbitrários (positivos ou negativos). A análise do problema da programação inteira (PI) ou da programação inteira binária (PIB) assume exclusivamente fórmulas que são uma conjunção de tais predicados.

                                $$\varphi\;\equiv\; \phi_1 \land \phi_2\land \cdots\land \phi_\kappa$$ 

Neste capítulo temos também insistido na “programação inteira binária”. Porém muitas aplicações importantes não se podem restringir a descrições limitadas a estas fórmulas. Tais problemas exigem descrições que não só precisam de disjunções como os seus modelos não podem ser escritos apenas pelos inteiros $$\{0,1\}$$: necessitam de inteiros positivos arbitrários.

A característica essencial das descrições binárias é o facto de os modelos de $$\,\varphi\,$$(os mundos que validam essa fórmula) são sempre em número finito. De facto pertencem ao  espaço finito $$\,\{0,1\}^n\,$$, em que  $$n$$ é o número de variáveis livres de $$\,\varphi\,$$.

Ao invés, no domínio de “programação inteira”, o conjunto $$\,\hat\varphi\subseteq \mathbb{N}^n\,$$ formado pelos modelos de $$\,\varphi\,$$, o **suporte**  de $$\varphi\,$$, pode não ser finito. 

A caracterização do suporte de $$\varphi$$ requer alguma  terminologia:

Em primeiro lugar, a menos que seja explicitamente referido o contrário, assume-se que as variáveis inteiras só têm valores não-negativos. Por isso o suporte é sempre um subconjunto de $$\,\mathbb{N}^n\,$$.

Em segundo lugar vamos considerar os predicados **convexos.** Aqui o predicado $$\,\phi\,$$  diz-se **convexo** se todos os $$\,c_i\,$$ , com  $$\,i=1..n\,$$ forem positivos.  A propriedade fundamental dos predicados convexos no contexto da programação inteira, é o facto do seu suporte ser sempre finito.


> O suporte de um predicado convexo, com $$\,n\,$$ variáveis livres e com $$\,c_0\geq 0\,$$ é finito e contém o vetor $$\,0^n\,$$(o vetor com $$n$$ componentes iguais a $$0$$); se $$\,c_0 = 0\,$$,  então $$\,0^n\,$$é o único elemento desse suporte.

Um predicado diz-se **côn****c****avo** se é a negação de um predicado convexo. Portanto, um predicado côncavo (com $$c_0 \ge 0$$) tem sempre suporte infinito e esse suporte não contém o vetor $$0^n$$.
Adicionalmente, se $$\,c_0=0\,$$ o predicado côncavo  tem suporte $$\,\mathbb{N}^n\setminus \{0^n\}$$.

----------

**Exemplo** 
Considere-se a **** inequação
                                                            $$\,2\,x_1 + x_2 \,\leq\, 3\,$$
cuja representação “default” (termo independente seguido dos coeficientes)  é o vetor  $$(3,2,1)$$ .                                  
A inequação define um predicado convexo em $$\,\mathbb{N}^2\,$$ uma vez que todos os seus coeficientes são positivos. O seu suporte é 
                                                $$\{\,(0,0)\,,\,(0,1)\,,\,(0,2)\,,\,(0,3)\,,\,(1,0)\,,\,(1,1)\,\}$$
A negação desta inequação é
                                                               $$\,2\,x_1+x_2 > 3$$
equivalente a $$\,-2\,x_1 - x_2 \leq  -4\,$$ ; a sua representação é o vetor $$\,(-4,-2,-1)$$.
Esta inequação determina, por definição, um predicado côncavo. Note-se que o suporte é infinito mas não contém a origem $$\,(0,0)$$.

----------

Vamos agora considerar uma fórmula conjuntiva $$\,\varphi \,\equiv\,\phi_1\land\cdots\land\phi_\kappa\,$$.  Esta fórmula diz-se **convexa** quando todos os ****$$\phi_j\,$$ são convexos; diz-se **fracamente convexa** quando pelo menos um dos $$\,\phi_j\,$$é convexo.

| **Exemplo**<br>Se $$\,\phi\,$$ for convexo e $$\,\varphi \equiv \phi \land \neg\phi\,$$ , então  vemos que $$\,\varphi\,$$ é fracamente convexa (porque contém $$\,\phi\,$$) mas o seu suporte é vazio; isto é, a fórmula é inconsistente. |

O suporte de $$\,\varphi\,$$ é a  interseção dos suportes dos vários $$\phi_j$$ (i.e. $$\hat\varphi \,\equiv\, \bigcap_j\,\hat\phi_j$$) dado que $$x$$ só valida $$\varphi\,$$se validar todos os $$\,\phi_j\,$$. Basta que um do  $$\,\hat\phi_j\,$$seja finito para que  $$\,\hat\varphi\,$$ também seja finito. Logo


> O suporte de uma fórmula fracamente convexa  é  finito (possivelmente  vazio); contém $$\,0^n\,$$ se e só se verifica $$\,c_{j,0}\geq 0\,$$ para todos os $$\,\phi_j\,$$.
----------

Recorde-se que uma fórmula conjuntiva $$\quad\varphi\;\equiv\;\phi_1\land \phi_2\land\cdots\land\phi_\kappa$$  pode ser descrita por uma matriz dos coeficientes dos seus predicados $$\,\phi_j$$. 


    - Seja $$\,x\,= (x_1,x_2,\cdots,x_n)\,$$ o vetor das variáveis com valores em $$\,\mathbb{N}\,$$.
    - Cada $$\,\phi_j\,$$ é determinado por um vetor $$\,\bar{c}_j\in\mathbb{Z}^{n}\,$$ formado pelos coeficientes 
                                                            $$\bar{c}_j\;\equiv\;(c_{j,1},\cdots,c_{j,n})$$     com $$j=1\cdots\kappa$$
        e por um termo independente $$\,c_{j,0}\,$$.
        Seja $$\,C\,$$   a matriz de elementos $$\,c_{j,i}\,$$  e seja $$\,c_0 = (c_{1,0},\cdots,c_{\kappa,0})\,$$  o vetor dos termos independentes.
    - A representação de $$\,\varphi\,$$ é a matriz   $$C\,\in\,\mathbb{Z}^{\kappa\times n}$$  cuja $$j$$-ésima linha é o vetor $$\,\bar{c}_j$$ e pode-se escrever o conjunto de restrições $$\,\varphi\,$$ na forma matricial como
                                          $$C\,x\,\leq\,c_0$$

Por motivos que serão evidentes em breve é conveniente introduzir uma variável binária $$\,y\,$$  e escrever as restrições como um conjunto de relações
                                                 $$\left\{\begin{array}{rcl} C\,x & \leq & c_0\,y \\ y & = & 1 \\ x_i,y&\geq&0 \quad\text{para}\quad i=1..n \end{array}\right.$$

O modelo conjuntivo $$\,\varphi\,$$  é agora dado pela relação nas variáveis $$\,x,y\,$$

>                                       $$\varphi(x,y)\;\equiv\; (C\,x \leq c_0\,y)\,\land\,(x,y\geq 0)$$

A restrição $$\,(y=1)\,$$ tem um papel especial e vai ser absorvida numa restrição mais geral como veremos em seguida.

A modelação mais genérica de problemas através da programação inteira usa fórmulas construídas como a disjunção de um número finito de fórmulas conjuntivas

                                                   $$\eta \;\equiv\; \varphi^{(1)} \,\lor\,\varphi^{(2)}\,\lor\,\cdots\,\lor\,\varphi^{(m)}$$
                                                   
em que cada $$\,\varphi^{(k)}\,$$ é uma conjunção de predicados determinada por uma matriz $$\,C^{(k)}$$ e todos têm o mesmo conjunto de variáveis livres  $$\,x_1,x_2,\cdots,x_n\,$$ e tem-se ainda uma variável $$\,y\,$$


>                                     $$\varphi^{(k)}(x,y)\;\equiv\; (C^{(k)}\,x \,\leq\, c_0^{(k)}\,y)\,\land\,(x,y\geq 0)$$

A abordagem que vamos apresentar exige que cada um dos $$\,\varphi^{(k)}\,$$ seja fracamente convexo. Isto é, cada matriz $$\,C^{(k)}\,$$ tem pelo menos uma linha em que os elementos são todos estritamente positivos.


Como habitualmente o problema da programação inteira pretende verificar se $$\,\eta\,$$ é inconsistente e, se não for, apresentar um modelo  $$\,x\,$$  de $$\,\eta\,$$. Isto é, um vetor $$\,x \in \mathbb{N}^n\,$$ e $$\,y = 1$$ tais que, 

                                  $$\exists\;k \in \{1..m\}\;\centerdot\;x,y\, \models\, \varphi^{(k)}$$

Para formalizar o problema disjuntivo  vai-se resolver individualmente o problema conjuntivo para cada um dos $$\varphi^{(k)}$$, modificando ligeiramente cada predicado, e construir um problema conjuntivo a partir dessas reformulações. 


1. Constrói-se uma cópia (“clone”)  $$\,x^{(k)}, y^{(k)}\,$$  para o tuplo  $$\,x,y\,$$  de variáveis usadas na resolução do problema simples. Isto é, expande-se o vetor de variáveis $$\,(x,y)\,$$  em $$\,m\,$$ cópias  $$\;(x^{(1)},y^{(1)})\,,\,(x^{(2)},y^{(2)})\,,\cdots,\,(x^{(m)},y^{(m)})\;$$
    
2. Convertem-se as diferentes alternativas em restrições conjuntivas aplicadas a cada par de variáveis   $$\,(x^{(k)},y^{(k)})\,$$. Isto é, constroem-se as restrições
                                $$\,\varphi'_k \;\equiv\,(\,C^{(k)}\,x^{(k)}\,\leq\,c_0^{(k)}\,y^{(k)}\,)\,\land\,(x^{(k)},y^{(k)}\geq 0)$$
    para cada $$\;k=1,..,m\,$$.
3. Acrescenta-se uma restrição adicional que estabelece a relação entre as várias alternativas  
                                                $$\mu \;\equiv\; (\,\sum_{k=1}^m\,y^{(k)}\,=\, 1\,)$$


4. O modelo global do problema nas $$\,m\times (n+1)\,$$  variáveis é agora dado pela conjunção
                                            $$\mathcal{M}\;\equiv\quad \mu\;\land\; \bigwedge_{k=1}^m\;\varphi'_k$$

Se existir uma solução $$\,\{(\bar{x}^{(k)},\bar{y}^{(k)})\}_{k=1}^m\;$$  para a verificação de $$\,\mathcal{M}\,$$ então o modelo $$\,\bar{x}\,$$ do problema original calcula-se como 


                                                       $$\,\bar{x} \,=\,\sum_k\,\bar{x}^{(k)}\quad$$    


> Note-se que a restrição      $$\sum_{k=1}^m\,y^{(k)}\,=\, 1$$ força a que um e só um dos $$\,y^{(k)}\,$$ seja igual a $$1\,$$; os restantes são todos iguais a $$0$$.
> 
> No caso em que  $$\,y^{(k)}=1$$ , a fórmula modificada $$\,\varphi'_k\,$$  coincide com a fórmula original $$\,\varphi^{(k)}\,$$ ;  logo a testemunha $$\,{x}^{(k)}$$ coincide com uma testemunha da validade de $$\,\varphi^{(k)}$$. 
> 
> Nos restantes casos, em que  $$\,y^{(k)}=0$$,  o vetor $$\,{x}^{(k)}\equiv 0^{n}\,$$ é o único que é um modelo de $$\,\varphi'_{k}\,$$. 
> 
> Por isso a soma $$\,\sum_k \bar{x}^{(k)}$$ constrói a solução do problema original.

Inversamente, se $$x \models \varphi^{(k_0)}$$ para algum $$k_0$$, tome-se $$x^{(k_0)} = x,\ y^{(k_0)} = 1$$ e, para $$k \ne k_0$$, $$x^{(k)} = 0^n,\ y^{(k)} = 0$$. Cada $$\varphi'_k$$ é satisfeita: para $$k_0$$ porque coincide com $$\varphi^{(k_0)}$$, e para os restantes porque $$C^{(k)}\,0^n \le 0$$. Também $$\mu$$ é satisfeita. Logo $$\mathcal{M}$$ é satisfazível se e só se $$\eta$$ o é.



----------

**Exemplo**
Considere-se, com $$n = 1$$, a disjunção $$\eta \equiv (x \le 2) \lor (5 \le x \le 7)$$, cujos modelos são $$x \in \{0,1,2,5,6,7\}$$. 

Os dois disjuntos são fracamente convexos:

- $$\varphi^{(1)} \equiv (x \le 2)$$, com $$C^{(1)} = (1)$$ e $$c_0^{(1)} = (2)$$;
- $$\varphi^{(2)} \equiv (x \le 7) \land (-x \le -5)$$, com $$C^{(2)} = (1, -1)^\top$$ e $$c_0^{(2)} = (7, -5)^\top$$; a primeira linha tem coeficientes positivos.

O modelo global $$\mathcal{M}$$ é
$$\begin{aligned} & x^{(1)} \le 2\,y^{(1)} \\ & x^{(2)} \le 7\,y^{(2)}, \quad -x^{(2)} \le -5\,y^{(2)} \\ & y^{(1)} + y^{(2)} = 1, \quad x^{(k)}, y^{(k)} \ge 0 \end{aligned}$$
e $$x = x^{(1)} + x^{(2)}$$. 

Com $$y^{(1)} = 1$$ tem-se $$x^{(2)} = 0$$ e $$x = x^{(1)} \in \{0,1,2\}$$; com $$y^{(2)} = 1$$ tem-se $$x^{(1)} = 0$$ e $$x = x^{(2)} \in \{5,6,7\}$$.

Se se retirar a restrição $$x \le 7$$, o disjunto $$\varphi^{(2)} \equiv (-x \le -5)$$ deixa de ser fracamente convexo: com $$y^{(2)} = 0$$ a restrição $$-x^{(2)} \le 0$$ já não força $$x^{(2)} = 0$$, e $$\mathcal{M}$$ passa a admitir valores que não são modelos de $$\eta$$; por exemplo $$x = 3$$, com $$y^{(1)} = 1$$, $$x^{(1)} = 0$$ e $$x^{(2)} = 3$$.

----------

**Notebook.** O notebook Marimo `[cap2_dip_frontend.py](https://github.com/jmvalenca/LC/blob/main/cap2/cap2_dip_frontend.py)`, na pasta `cap2/` do repositório [jmvalenca/LC](https://github.com/jmvalenca/LC), constrói a formulação de Balas em CP-SAT (OR-Tools), enumera os valores de x que ela admite e compara-os com os modelos da disjunção calculados diretamente. Inclui este exemplo e um exemplo em duas variáveis, e permite retirar a linha positiva de um disjunto para ver a construção falhar quando se perde a convexidade fraca. As funções usadas pelo notebook estão em `[cap2_dip_backend.py](https://github.com/jmvalenca/LC/blob/main/cap2/cap2_dip_backend.py)`, uma por célula e importáveis como de um módulo Python; a última célula desse ficheiro é a classe de testes, que se corre com `pytest cap2/cap2_dip_backend.py`. Dependências: `marimo`, `numpy`, `ortools`, `pytest` (para os testes).


# Problemas do $$k$$-centros num espaço de vetores de *bits*.

Os **problemas dos** $$k$$**-centros** formam uma questão clássica em *teoria da aprendizagem*. Como todos os problemas nesta categoria, o ponto de partida é um conjunto $$\,E = \{e_1, e_2,\cdots,e_M \}\,$$ finito de **experiências** (também designadas exemplos)
Em geral o objetivo da aprendizagem  é *extrair* da informação “em bruto”  $$\,E \,$$  algum *padrão unificador* ; i.e. uma regra simples que descreva uma (ou mais) característica comum a todas as experiências.

Muitos problemas de aprendizagem envolvem  *distâncias* entre pontos e, por isso, formalizam-se no contexto de um **espaço métrico**  $$\,(\mathcal{M},d)\,$$. Recorde-se que a *métrica* (ou *distânca*) entre dois pontos $$\,d(x,y)\,$$ é um valor real não-negativo tal que, para todos os pontos  $$\,x,y,z\in\mathcal{M\,}$$

        1. $$d(x,y)=0\;$$ sse $$\,x=y\,$$
        2. $$d(x,y) = d(y,x)$$
        3. $$d(x,y) \leq d(x,z) + d(z,y)$$

Os problemas dos $$\,k$$-centros desenvolvem-se no contexto de um espaço métrico: os exemplos$$\,e\in E\,$$ são pontos em $$\,\mathcal{M}\,$$. O problema tem como objetivo calcular (ou verificar a existência) de $$\,k\,$$ pontos de $$\,\mathcal{M}\,$$, designados por **centros**, tal que nenhuma experiência  $$\,e\in E\,$$ dista de um desses centros, que depende de $$e\,$$, mais do que uma dada tolerância $$\,t>0\,$$.

Para ajudar a clarificar esta ideia vamos enumerar todas as experiências e todos os centros, 

                  $$E\;\equiv\;\{e_1\,,\, e_2\,,\, \cdots\,,\,e_M\}\quad$$ e  $$\quad A\;\equiv\;\{a_1\,,\,a_2\,,\,\cdots\,a_K\}$$


    - As experiências $$\;E\;$$ são dados do problema enquanto que os centros $$\;A\;$$são incógnitas.
    - Parâmetros do problema são as dimensões $$\;M\,,\,K\;$$e a tolerância $$\;t\,$$.
    - Uma incógnita auxiliar:  uma matriz binária $$\;$$$$\;X \in \{0,1\}^{K\times M}\;$$ com a interpretação
                    $$X_{i,j}=1\quad$$se e só se $$\,a_i\,$$ é o centro atribuído à amostra $$\;e_j\;$$


    A matriz $$\,X\,$$define os “clusters” de experiências associadas a cada centro; i.e. , para cada $$\,a_i\,$$, determina o conjunto $$\;\{\,e_j\,|\,X_{i,j}=1\,\}\,$$.
                                                    

Estas entidades devem satisfazer algumas restrições:

    1. *Para cada* $$\,e_j\,$$,  *existe um único centro* $$\,a_i\,$$ *que lhe é atribuído, isto é, o centro de* $$\,e_j\,$$*.* 
    
                            $$\forall\,j\in 1..M\,\centerdot\quad\sum_{i\in 1..K}\,X_{i,j}\,=\,1$$


    b.  *Para cada*   $$\,e_j\,$$, *a sua distância ao centro que lhe é atribuído não excede* $$\,t\,$$.


                            $$\forall\,j\in 1..M\,\centerdot\quad\sum_{i\in 1..K}\;X_{i,j}\cdot d(a_i,e_j)\;\leq\,t$$


----------

Existem algumas semelhanças entre estas restrições e as usadas nos problemas de alocação. Nomeadamente ambas usam uma matriz booleana de alocação $$\,X,$$ em que o elemento $$\,X_{i,j}\,$$ representa a alocação de um recurso (neste caso, o centro) a um compromisso (neste caso, a experiência).

Em problemas de alocação típicos, como os horários, cada elemento $$\,X_{i,j}\,$$ é multiplicado por uma constante que representa o custo dessa alocação. Assim o sistema de inequações resultante é linear.

Porém, no problema dos $$\,K$$-centros o custo é a distância $$\,d(a_i,e_j)\,$$ que vai depender do valor da variável $$\,a_i\,$$.  Assim o termo $$\,X_{i,j}\cdot d(a_i,e_j)\,$$ contém multiplicações de variáveis. 

Por isso, nesta formalização do problema de $$\,k$$-centros temos um problema de programação inteira não-linear.

Vamos ver que na melhor das hipóteses (a única onde esta abordagem tem solução) a distância $$\,d(a_i,e_j)\,$$ vai ser escrita como uma expressão linear em $$\,a_i\,$$. 
Por isso os termos $$\,X_{i,j}\cdot d(a_i,e_j)\,$$ serão quadráticos. Neste caso resolver um problema de $$k$$-centros envolve programação inteira quadrática. Veremos, no entanto, que estes produtos se eliminam facilmente, porque envolvem variáveis booleanas, e que é possível construir uma versão restrita deste problema, também em programação inteira linear, mas com muito menos valores possíveis para os centros.

----------

Neste contexto faz sentido definir duas formas possíveis para os problemas dos $$K$$-centros:


    A. *Como um problema de satisfabilidade.*
        Dados os “inputs” $$\,E,t\,$$ verificar se existem centros $$\,A\,$$e alocações $$\,X\,$$ que satisfazem as restrições acima.
        Este é um problema típico de verificação que se resolve definindo variáveis $$\,A\,$$e $$\,X\,$$ associadas aos “outputs” do problema e usando um algoritmo de SAT no conjunto de restrições desse problema. 
        O algoritmo de SAT, se as restrições forem satisfazíeis, instancia as variáveis com uma solução do problema.
    B. *Como um problema de minimização.*
        Neste problema $$\,t\,$$ deixa de ser um “input”: é uma variável cujo valor é minimizado. Procura-se determinar o valor mínimo de $$\,t\,$$ para o qual as restrições são satisfazíveis. O único “input” é o *dataset* $$\,E\,$$ para além, obviamente, das constantes $$\,M,K\,$$.

Em alternativa poder-se-ia considerar $$\,t\,$$ como “input” e procurar minimizar o valor de $$\,K\,$$; afinal parece óbvio que quanto menores forem $$\,t\,$$ ou $$\,K\,$$ mais difícil é satisfazer as restrições. Porém isto envolveria ter $$\,K\,$$ como variável que aparece, nas restrições, como limite dos somatórios; o grau de não-linearidade envolvido não permitiria formalizar este problema como programação inteira.

Esta dificuldade só existe quando $$K$$ determina as dimensões das matrizes, como na 1ª abordagem. Na 2ª abordagem, em que os centros são representados por um vetor booleano, o número de centros aparece apenas numa restrição linear e pode ser tratado como variável.

Finalmente, para ser possível resolver qualquer um destes problemas é necessário codificar  as variáveis $$\,a_i\,$$ cujos valores vão ser elementos do espaço métrico $$\,(\mathcal{M},d)\,$$ e também codificar a distância $$\,d\,$$ de tal modo que as expressões  $$\,d(a_i,e_j)\,$$ sejam lineares nos $$\,a_i\,$$.

Nesta fase entra-se em conta com as características particulares do espaço métrico onde o problema se coloca. Para ver como se codificam estes espaços vamos considerar duas abordagens possíveis e os casos particulares a elas associadas.


    - Numa primeira abordagem o espaço métrico $$\,(\mathcal{M},d)\,$$ é escolhido criteriosamente de modo a ser possível codificar a distância  $$\,d(a,e)\,$$ como uma função linear em cada um dos seus argumentos.
        Esta exigência impõe que só para tais espaços métricos é possível codificar os problemas dos $$K$$-centros em programação inteira quadrática.
    
    - Na segunda abordagem pretende-se dar maior flexibilidade aos espaços métricos onde o problema dos $$K$$-centros possa ser resolvido por programação inteira.
        Em vez disso, força-se a que todos os centros assumam valores num dado conjunto finito $$\,\mathcal{C}\,$$ de pontos de $$\,\mathcal{M}\,$$. Frequentemente esse conjunto de pontos coincide com o *dataset* $$\,E\,$$, o que implica que cada centro é forçosamente uma experiência, mas pode também ser um sub-conjunto arbitrário, mas finito, de $$\,\mathcal{M}\,$$.
        Nesta abordagem, como iremos ver, a codificação acaba por ser independente do espaço métrico, das experiências concretas $$\,E\,$$ e dos eventuais centros $$\,\mathcal{C}\,$$; a única informação necessária  são as cardinalidades deste conjuntos e o conteúdo de uma matriz de distâncias $$\,d(a_i,e_j)\,$$. De facto, basta esta matriz (nem sequer é preciso que verifique os axiomas da definição de distância) e pode-se construir uma solução abstraindo tudo o resto.
    


## 1ª abordagem

Vamos tomar, para espaço métrico $$\,(\mathcal{M},d)\,$$ o espaço das palavras de $$\,n\,$$ bits, $$\,\mathcal{B}_n\,$$ , equipado com a distância de Hamming

                                        $$d(x,y)\,\equiv\; |\,\{\,i\in 1..n\;|\;x_i\neq y_i\,\}\,|$$
                

É simples verificar que esta distância pode ser escrita como

                     $$\,d(x,y)\;=\;\sum_{i=1}^n\,x_i\cdot(1-y_i) + y_i\cdot(1-x_i)\;=\;\sum_{i=1}^n\,x_i+y_i-2\,x_i\,y_i$$

que é uma expressão linear em cada um dos seus argumentos individuais $$\,x\,$$ou $$\,y\,$$, mas é quadrática no par $$\,(x,y)\,$$.

Com este espaço métrico o problema de programação inteira (na versão “minimização”)  usa:

        - Um *dataset*   $$\,\,\{e_j\}_{j\in 1..M}\,$$ formado por $$M$$ palavras de $$\,n\,$$bits. Este conjunto pode ser descrito por uma matriz booleana $$\,E\,$$, de dimensões $$\,M\times n\,$$ ,  tal que a  $$i$$-ésima componente da palavra $$\,e_j\,$$ é a constante booleana $$\,E_{j,i}$$.
        - Uma matriz $$\,A\,$$ de dimensões $$\,K\times n\,$$ de *variáveis* booleanas; os $$K$$ centros $$\,a_k\,$$ são associados às $$\,K\,$$ linhas desta matriz . A  $$i$$-ésima coluna de $$A$$, fornece a componente $$\,a_{k,i}\,$$ de cada um desses centros.
        - Uma matriz $$\,X\,$$de dimensões $$\,K\times M\,$$de *variáveis* booleanas que descrevem os “clusters” dos  centros ou, o que é equivalente, o centro atribuído a cada experiência.
        - Uma variável inteira positiva $$\,t\,$$

O problema de programação inteira é 


                $$\text{minimizar}\;t\quad \text{tal que}$$
                        $$\forall\,j\in{1..M}\,\centerdot\quad\sum_{k\in{1..K}}\,X_{k,j}\,=\,1$$
                        $$\forall\,j\in 1..M\,\centerdot\quad\sum_{k\in 1..K}\;X_{k,j}\cdot \Big(\sum_{i\in 1..n}\,\big(A_{k,i} + E_{j,i} - 2\cdot A_{k,i}\cdot E_{j,i}\big)\Big)\;\leq\,t$$

Note-se que  as matrizes $$E,A,X$$  têm todas componentes booleanas. As matrizes $$\,A\,$$e $$\,X\,$$ são matrizes de variáveis ; a segunda restrição introduz multiplicações de variáveis $$\,X_{k,j}\cdot A_{k,i}\,$$; tais multiplicações fazem com que este problema vá cair na classe da programação inteira quadrática. Este produto, no entanto, elimina-se facilmente, como se mostra a seguir.

Como $$X$$ e $$A$$ são booleanos, cada produto $$Z = X_{k,j} \cdot A_{k,i}$$ pode ser substituído por uma variável booleana $$Z$$ com as restrições lineares $$Z \le X_{k,j}$$, $$Z \le A_{k,i}$$ e $$Z \ge X_{k,j} + A_{k,i} - 1$$. Há, porém, uma forma mais simples: como para cada $$j$$ só um dos $$X_{k,j}$$ vale $$1$$, a segunda restrição pode ser substituída por
$$\forall\, k \in 1..K\ \ \forall\, j \in 1..M\,\centerdot\quad \sum_{i\in 1..n}\big(A_{k,i} + E_{j,i} - 2\, A_{k,i}\, E_{j,i}\big) \;\le\; t + n\,(1 - X_{k,j})$$
Quando $$X_{k,j} = 1$$ esta restrição impõe $$d(a_k, e_j) \le t$$; quando $$X_{k,j} = 0$$ fica $$d(a_k, e_j) \le t + n$$, que é sempre verdade porque a distância de Hamming nunca excede $$n$$. Como $$E$$ é constante, a restrição é linear: também a 1ª abordagem é programação inteira linear e pode ser resolvida, por exemplo, pelo CP-SAT. A diferença em relação à 2ª abordagem está no número de valores possíveis para cada centro: $$2^n$$ aqui, contra $$N$$ na 2ª abordagem. Aliás, a 1ª abordagem coincide com a 2ª quando $$\mathcal{C} = \mathcal{B}_n$$.


## 2ª abordagem

Suponhamos que existem $$\,N\,$$ valores possíveis para os centros e que 

                                                 $$\,\mathcal{C}\;\equiv\;\{c_1\,,\,c_2\,,\,\cdots\,c_N\}$$ $$\,\mathcal{}$$

é uma enumeração desses valores. Como esses valores são conhecidos é possível calcular *a priori*  uma matriz constante de distâncias; para $$\,i\in1..N\,$$ e $$\,j\in 1..M\,$$

                                         $$D_{i,j}\;\equiv\; d(c_i,e_j)$$

De facto nem sequer é necessário conhecer o espaço métrico $$\,(\mathcal{M},d)\,$$, o d*ataset* $$\,E\,$$ou o universo dos centros $$\,\mathcal{C}\,$$; para a resolução do problema basta conhecer os parâmetros $$\,M,N\,$$ e a matriz de distâncias $$\,D\,$$. O limite nas distâncias $$\,t\,$$ e o número de centros $$\,k\,$$ podem funcionar como parâmetros ou como variáveis a otimizar.

Agora, como o conjunto dos centros  $$\,A\,$$$$$$ está contido no conjunto de potenciais centros $$\,\mathcal{C}\,$$, vamos representar $$\,A\,$$ por um vetor de variáveis   booleanas $$\,A\,$$ de dimensão $$\,N\,$$ com a interpretação de 

                               $$\forall\,i\in 1..N\;\centerdot\quad A_i \;=\;1 \quad \text{sse}\quad c_i$$ é um centro 

Para codificar esta representação dos centros temos de impor a restrição

                                $$\sum_{i=1}^N\,A_i \;=\; k$$

que estabelece a condição de que existem exatamente $$\,k\,$$ centros.

Acrescenta-se a matriz de alocação $$\,X\,$$ que vimos na codificação genérica do problema. A restrição (a) aí definida, que transmite a ideia de unicidade na escolha do centro atribuído  é

                            $$\forall\,j\in{1..M}\,\centerdot\quad\sum_{i\in{1..N}}\,X_{i,j}\,=\,1$$     

Agora o índice $$\,i\,$$ percorre os potenciais centros e não os centros concretos como vimos na formalização genérica anterior. Por isso se $$X_{i,j}\,$$ for igual a $$\,1\,$$ isso indica que $$\,c_i\,$$é um centro concreto; daqui resulta uma nova restrição

                        $$\forall\,j\in 1..M\,\centerdot\,\forall\,i\in 1..N\,\centerdot\quad X_{i,j}\,\leq\,A_i$$                                  

Agora a restrição (b) , que impõe limites às distâncias, escreve-se facilmente como

                           $$\forall\,j\in 1..M\,\centerdot\quad \sum_{i\in 1..N}\; X_{i,j}\cdot D_{i,j}\;\leq\; t$$
        

Nesta expressão o vetor de alocação $$\,A\,$$identifica os centros, e a matriz de alocação $$\,X\,$$ identifica o centro atribuído a cada experiência;  a matriz $$\,D\,$$ é uma matriz constante que fornece as distâncias entre os eventuais centros e as experiências. Por isso, tal como a 1ª abordagem depois de linearizada, este é um problema de programação linear inteira.

Aqui são possíveis duas estratégias de otimização:

        1. Tomar $$\,k\,$$ como um parâmetro do problema e minimizar o valor da variável $$t$$.
        2. Tomar $$\,t\,$$ como parâmetro e minimizar o valor de $$\,k\,$$representado por uma variável.

A escolha de objetivos de otimização torna-se aqui possível porque a restrições são lineares tanto em relação a $$\,t\,$$ como em relação a $$\,k\,$$.

Na estratégia (ii) a matriz $$X$$ é dispensável: com $$t$$ fixo, basta exigir que cada experiência $$e_j$$ esteja a distância não superior a $$t$$ de algum centro escolhido. Obtém-se assim o problema de **Set Cover** estudado atrás,
$$\min\ \sum_{i=1}^{N} A_i \quad\text{s.a.}\quad \sum_{i\,:\,D_{i,j} \le t} A_i \;\ge\; 1 \quad \forall\, j \in 1..M$$

Como dissemos antes neste problema só interessam os parâmetros $$\,M,N\,$$ e a matriz de distâncias $$\,D\,$$. Qualquer informação sobre o espaço métrico, os valores concretos das experiências ou dos eventuais centros é irrelevante. Neste contexto, estes quatro conjuntos de restrições resolvem completamente o nosso problema.

Como referimos atrás, nesta 2ª abordagem o problema codifica-se em programação inteira linear, tal como a 1ª abordagem depois de linearizada. No entanto a matriz de alocação $$\,X\,$$ é muito maior, porque tem uma linha para cada *potencial* centro; ao invés na 1ª abordagem a matriz $$\,X\,$$ tem uma linha para cada centro *concreto*. 

Como o número de variáveis $$\,X\,$$é bastante maior (a não ser que o conjunto $$\,\mathcal{C}\,$$seja muito pequeno) a complexidade do problema linear pode não ser muito diferente da complexidade do problema usado na 1ª abordagem.

**Notebook.** O notebook Marimo `[cap2_k_centros_frontend.py](https://github.com/jmvalenca/LC/blob/main/cap2/cap2_k_centros_frontend.py)`, na pasta `cap2/` do repositório [jmvalenca/LC](https://github.com/jmvalenca/LC), resolve as duas abordagens com o CP-SAT (OR-Tools) num *dataset* aleatório de palavras de *bits*: a 1ª abordagem com a restrição *big-M*, e a 2ª abordagem com as estratégias (i), minimizar t com k fixo, e (ii), minimizar k com t fixo (Set Cover). Na 2ª abordagem os centros podem ser escolhidos entre todas as palavras de n *bits*, caso em que o ótimo coincide com o da 1ª abordagem, ou apenas entre as experiências do *dataset*. O número de experiências, de *bits* e de centros, a tolerância e a semente são ajustáveis. As funções usadas pelo notebook estão em `[cap2_k_centros_backend.py](https://github.com/jmvalenca/LC/blob/main/cap2/cap2_k_centros_backend.py)`, uma por célula e importáveis como de um módulo Python; a última célula desse ficheiro é a classe de testes, que se corre com `pytest cap2/cap2_k_centros_backend.py`. Dependências: `marimo`, `numpy`, `ortools`, `pytest` (para os testes).

## Comments
[^1]: Com estas interpretações, dos conjuntos $$\,X,Y\,$$e da matriz de incidência $$\,\mathbb{A}\,$$, conclui-se que: *(Resolved 2020-11-06T10:14:08.896Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2020-11-02T11:56:41.387Z): Inicio da aula 9
[^2]: Programação Inteira Disjuntiva (DIP) *(Resolved 2020-11-09T11:01:15.284Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2020-11-06T10:59:13.141Z): Inicio da sessão 10
