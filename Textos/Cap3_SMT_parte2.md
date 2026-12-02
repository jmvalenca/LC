# Capítulo 3 : “Satisfiability Modulo Theories”   (2ª Parte)

# Sistemas de Transição de 1ª Ordem (FOTS)

Sistemas de Transição de 1ª Ordem (“First Order Transition Systems” ou FOTS), são modelos de sistemas dinâmicos que, tal como as FSM, são determinados por um espaço de estados, uma relação de transição e um conjunto de estados iniciais.

Em relação às FSM’s as diferenças essenciais são


    - O espaço de estados é, em princípio,  infinito e está contido num fragmento decidível da LPO. Na caracterização do espaço de estados está sempre numa SMT bem determinada $$\,\mathcal{T}$$.
    - A descrição dos diferentes estados é feita através de  um conjunto de variáveis $$\,\{x_i\}_{i=1}^n\,$$ que tomam valores em $$\,\mathcal{T}$$. Uma determinada combinação dos valores das $$\,x_i\,$$ determina um estado específico. Assim o conjunto de variáveis determina completamente o espaço de estados.
        Em relação às FSM’s esta é uma diferença essencial; nas FSM os elementos do espaço de estados podem ser finitamente enumerados; nas FOTS são as variáveis que são finitamente enumeradas.
    
    - A forma como são descritos  os conjuntos de estados, em particular o conjunto dos estados iniciais. Nas FOTS um conjunto de estados é sempre representado por um predicado em $$\,\mathcal{T}\,$$.  Estes predicados são escritos como fórmulas    
                                              $$f(x_1,\cdots,x_n)$$
        expressas nas variáveis $$\,x_i\,$$ que definem o espaço de estados.


    - A relação de transição $$\,\delta \subseteq Q\times Q$$  é também um conjunto e, por isso, deve também ser descrita por um predicado. Porém os elementos desse conjunto são pares $$\,s\to s'\,$$que relacionam o estado “antes” da transição com o estado “depois” da transição; por isso o predicado deve ter dois argumentos.
        Em termos de variáveis vamos ter de considerar um conjunto de variáveis “clone” das variáveis $$\,x_i\,$$para definir o estado pós-transição.  Estas variáveis são designadas por $$\,x'_i\,$$ . 
        Desta forma a relação de transição é descrita por um predicado envolvendo ambos os conjuntos de variáveis.
                                             $$\,\delta(x_1,\cdots,x_n, x'_1,\cdots,x'_n)$$
        Os valores das variáveis $$\,x_i\,$$determinam o estado antes da transição enquanto que os valores das $$x'_i\,$$ determinam-no após a transição.


----------

 **Exemplo (C)**
Antes de considerarmos uma definição formal de um FOTS vamos aplicar estes princípios ao Exemplo (A) atrás estudado. Vimos que o programa imperativo aí apresentado 


    assert (z >= 0)
    0: while z > 0:
    1:    z = z - 1
    2: stop

não podia ser descrito corretamente por uma FSM. Vamos ver como descrevê-lo por um FOTS.


1. O primeiro passo é a escolha de uma SMT apropriada. Neste exemplo, uma vez que apenas são manipulados números inteiros, essa SMT pode ser a LIA.


2. O espaço de estados  é determinado por duas variáveis, ambas do tipo `Int` : a variável de iteração $$\,{z}\,$$ e o “program counter” $$\,{c}\,$$. Implícitas existem também as suas cópias “próximo estado”  $$\,{z}'\,$$ e  $$\,{c}'\,$$.


3. O conjunto dos estados iniciais é determinado pelo predicado
                     $$\mathbf{init}({z},{c})\;\equiv\; ({c} = 0)\land(z\geq 0)$$
        
4. A relação de transição é definida pelo predicado

    $$\mathbf{trans}({z},{c},{z}',{c}') \;\equiv \; \left\{\begin{array}{lr} (c=0)\land (z=0)\land(c'=2)\land (z'=z) & \lor \\ (c =0)\land(z>0)\land(c'=1)\land (z'  = z) & \lor \\ (c=1)\land(z>0)\land(c'=0)\land(z'=z-1) & \lor \\ (c =2)\land(c'=2)\land(z'=z) & \end{array}\right.$$


----------

Resumidamente


> Uma FOTS é um tuplo  $$\,\langle \mathcal{T},\mathsf{X},\mathbf{init},\mathbf{trans}\rangle\;$$ em que  $$\,\mathcal{T}\,$$é uma teoria de base SMT,  $$\,\mathsf{X}\,$$ é um vetor de variáveis com domínio em $$\,\mathcal{T}\,$$, $$\,\mathbf{init}(\mathsf{X})\,$$ é um predicado que descreve o conjunto dos estados iniciais e $$\,\mathbf{trans}(\mathsf{X},\mathsf{X}')$$ é um predicado que descreve a relação de transição.


## BTL (de novo)

Para descrever as propriedades lógicas de um FOTS vamos continuar a usar o BTL mas 

    - não são necessários “labels”: as proposições atómicas são os predicados da teoria $$\,\mathcal{T}\,$$.  
    - não é necessária uma função de “labelling” porque a semântica das proposições atómicas está completamente determinada pela teoria $$\,\mathcal{T}$$,
    - a semântica do operador “until”  só está definida para traços limitados.

A variante do BTL usada  nos FOTS é definida de forma análoga à atrás referida

                       $$\phi,\varphi\; \mathbin{\colon\!\colon\!=}\; p \;|\;\phi\to \varphi \;|\;\neg \phi \;|\; \mathsf{X}\phi\;|\;\phi \mathbin{\mathsf{U}}\varphi$$

sendo $$\,p\,$$ um  predicado na teoria $$\,\mathcal{T}\,$$.

Antes de definirmos a semântica desta lógica temos de analisar alguns resultados simples relacionados  com os traços infinitos e limitados. 


1. Os  traços limitados   $$\,\alpha\,$$ têm um número finito $$\,n\,$$ de estados distintos e, como têm um “loop” no último estado, existe um estado $$\,\alpha_k\,$$ , com  $$\,k < n\,$$ ,  e uma transição $$\,\alpha_{n-1}\to \alpha_k$$. 

     Estes traços limitados formam a classe designada por $$(n,k)$$.
     

    Quando $$\,k = n-1\,$$ diz-se que o traço tem um “laço”. A classe de todos tais traços representa-se por $$\,(n)\,$$.


![Um traço infinito e limitado $$\\,\\alpha\\,$$ da classe $$(n,k)$$](https://paper-attachments.dropbox.com/s_FE21FCFAFAC736EB5DC8E59C0139FAD276131BA1FFA80DB48BD5769E83BD70C7_1605202981655_loop1.png)

2. Tendo em atenção que o traço é infinito mas é limitado, os estados $$\,\alpha_0,\cdots,\alpha_{n-1}\,$$ determinam todos os restantes estados do traço. De facto
        1. se $$k=n-1\,$$ então     $$\alpha_i \;=\; \alpha_{n-1}\,$$,  para todo $$\,i\geq n$$,
        2. se $$k<n-1\,$$ então     $$\alpha_{i+k} = \alpha_{j+k}\,$$  quando $$\,i\equiv j \bmod (n-k)$$
        
3. Representamos  por $$\,\alpha'\,$$ o sufixo de $$\alpha$$ que se inicia no estado $$\,\alpha_1\,$$. Genericamente representamos por $$\,\alpha^{(i)}\,$$ o sufixo de $$\,\alpha\,$$ que se inicia no estado $$\,\alpha_i\,$$. 

                                                    $$\,\alpha^{(0)}\,\equiv\,\alpha\qquad$$ , $$\qquad \alpha^{(i+1)}\,\equiv\,(\alpha^{(i)})'$$
                                                    
É agora possível definir a semântica de uma qualquer fórmula em BTL num traço infinito e limitado $$\,\alpha\,$$:


1. $$\,\alpha \models p\quad$$sse $$\,p(\alpha_0)\;$$ é válido na teoria $$\,\mathcal{T}$$


2. $$\alpha \models \neg\phi\quad$$e $$\quad\alpha \models \phi \to \varphi\quad$$ definem-se como  na lógica proposicional.


3. $$\alpha \models \mathsf{X}\,\phi\quad$$  sse  $$\quad\alpha'\models \phi$$


4. $$\alpha \models \phi\mathbin{\mathsf{U}}\varphi\quad$$  sse  $$\exists\,j< n\,\centerdot\,\alpha^{(j)}\models \varphi \quad\text{e}\quad\forall\,i< j\,\centerdot\,\alpha^{(i)}\models \phi$$

A semântica dos operadores $$\mathsf{F}\,$$e $$\,\mathsf{G}\,$$pode ser obtida a partir da semântica do operador “until” mas também pode ser expressa diretamente


        1.      $$\alpha \models \mathsf{F}\,\phi\quad$$sse $$\quad \exists\,i< n\,\centerdot\, \alpha^{(i)}\models \phi\quad$$
        2. $$\quad\alpha \models \mathsf{G}\,\phi\quad$$sse $$\quad \forall\,i< n\,\centerdot\, \alpha^{(i)}\models \phi\quad$$

Em muitos casos os operadores $$\,\mathsf{U}\,,\,\mathsf{F}\;\text{e}\;\mathsf{G}\;$$são aplicados a predicados $$\,p,q\,$$; nesses casos a semântica desses operadores pode ser escrita de forma mais simples:


        1. $$\alpha \models p\mathbin{\mathsf{U}}q\quad$$  sse      $$\exists\,j< n\,\centerdot\,q(\alpha_{j}) \quad\text{e}\quad\forall\,i< j\,\centerdot\,p(\alpha_{i})$$
        2. $$\alpha \models \mathsf{F}\,p\quad$$      sse      $$\exists\,j< n\,\centerdot\,p(\alpha_{j})$$
        3. $$\alpha \models \mathsf{G}\,p\quad$$      sse  $$\quad\forall\,i< n\,\centerdot\,p(\alpha_{i})$$


# “Bounded Model Checking” (BMC)

No contexto de um FOTS

                                      $$\;\Sigma\,\equiv\,\langle \mathcal{T},\mathsf{X},\mathsf{init},\mathsf{trans}\rangle\;$$ 

a verificação da validade semântica de uma fórmula temporal $$\,\phi\,$$  no comportamento de $$\,\Sigma\,$$, representado por 
                                                     $$\,\Sigma\,\models\,\phi$$
consiste em decidir se,  em todos os traços  $$\,\alpha\in \Sigma\,$$, é válido

                                              $$\,\alpha \models \phi$$

A estratégia genérica para resolver este problema tem quatro partes,

----------
1. Codificar um traço $$\alpha\,$$ arbitrário definindo  uma variável $$\alpha_i\,$$ para cada estado  no traço. 
2. Codificar , numa fórmula de $$\,\mathcal{T}$$ , a relação   $$\alpha \in \Sigma$$ . Para isso  é necessário  codificar  que
        1. verifica-se  $$\alpha_i\to\alpha_{i+1}\;$$ para todos os estados do traço; esta condição exprime-se pela validade da conjunção      $$\,\bigwedge_{i}\,\mathsf{trans}(\alpha_i,\alpha_{i+1})\;$$.
        2. $$\alpha_0\,$$, o primeiro estado de $$\,\alpha\,$$,  é um estado inicial; i.e.  $$\,\mathsf{init}(\alpha_0)\,$$ tem de ser válido.
3. Codificar numa fórmula de $$\mathcal{T}$$  a relação       $$\alpha \models \phi\;$$   usando as regras que definem a semântica da lógica temporal usada.
    Por exemplo, se $$\,p\,$$ for um predicado e se for $$\,\phi \equiv \mathsf{F}\,p\,$$ , então teremos  $$\,\alpha\models \phi\;$$ codificado como $$\;\bigvee_i\,p(\alpha_i)$$.  
4. Construir a “query”
                                $$\, (\alpha\in\Sigma)\,\land\,\neg(\alpha\models\phi)$$
        e submetê-la ao “solver” SMT .
----------

Se o SAT devolver a mensagem **unsat** então concluímos que a implicação semântica

                                               $$\,(\alpha\in\Sigma) \, \Rightarrow (\alpha \models \phi)\,$$ 

se verifica:  não existe nenhum traço  $$\,\alpha\,$$ de $$\Sigma$$   que  não  verifique $$\,\alpha\models\phi\,$$. 
Se o SAT devolver a mensagem **sat**  concluímos que existe pelo menos um traço $$\,\alpha\,$$ onde $$\,\phi\,$$ não se verifica. Tais traços são designados por **contra-exemplos**.


O **BMC** é uma aproximação à solução deste problema restringindo-o de duas formas:

    - as fórmulas $$\,\phi\,$$ pertencem à “bounded temporal logic”, e
    - os traços $$\,\alpha\,$$ restringem-se aos traços limitados.

Nomeadamente cada traço BMC é visto dentro de uma classe $$\,\Sigma_{(n,k)}\,$$  formada por todos os traços com $$\,n\,$$ estados e com um “loop” para a posição $$\,k\,$$. Por isso, em rigor, a metodologia **BMC** não decide sobre a validade da relação genérica $$\,\Sigma\models \phi\,$$  mas decide sobre a validade de 
                                                            $$\,\Sigma_{(n,k)}\models \phi$$


A codificação deste problema num problema SAT em  $$\,\mathcal{T}\,$$ processa-se no seguinte processo:

----------
1. Um traço limitado genérico $$\,\alpha\,$$ da classe $$\;\Sigma_{(n,k)}\;$$ é representado por uma sequência finita de variáveis  $$\alpha \equiv (\alpha_0,\cdots,\alpha_{n-1})\,$$ cada uma das quais é uma cópia  das variáveis $$\,\mathsf{X}\,$$ no FOTS. 


2. A relação $$\,\alpha\in \Sigma_{(n,k)}\,$$ é descrita por uma fórmula de $$\,\mathcal{T}\,$$ que contém a seguinte informação
        1. $$\alpha_0\;$$ é um estado inicial 
        2. para todo $$\,0 < i < n\,$$ existe uma transição $$\,\alpha_{i-1}\,\to\,\alpha_i\,$$ 
        3. existe a transição que fecha o “loop”, $$\quad \alpha_{n-1}\,\to\,\alpha_k$$
        
    Ou seja
                  $$\alpha\in \Sigma_{(n,k)}\;\equiv\;\mathsf{init}(\alpha_0)\;\land\;\bigwedge_{i=1}^{n-1}\,\mathsf{trans}(\alpha_{i-1},\alpha_i) \;\land\;\mathsf{trans}(\alpha_{n-1},\alpha_k)$$
                
3. Usando a semântica da BTL codifica-se a relação  $$\,\alpha \models \phi\,$$, num predicado em $$\,\mathcal{T}$$.


4. Usa-se o SAT com a fórmula

                                         $$\quad \Phi\quad\equiv\;(\alpha\in\Sigma_{(n,k)})\;\land\;\neg\, (\alpha\models\phi)$$

    Se esta fórmula   for inconsistente então fica verificada a validade semântica de  $$\,\phi\,$$  no sub-comportamento $$\,\Sigma_{(n,k)}\,\subseteq \Sigma\,$$ formado por todos os traços da classe $$(n,k)\,$$. 
    Se $$\,\Phi\,$$for consistente, então $$\,\phi\,$$ não é semanticamente válido e uma testemunha $$\,\alpha\,$$ é um contra-exemplo.
----------

Note-se que

Se a  fórmula $$\,\Phi\,$$ for consistente no comportamento $$\,\Sigma_{(n,k)}\,$$, qualquer  testemunha dessa consistência, é um **contra-exemplo** que refuta a validade semântica de  $$\,\phi$$. 
Nesse caso a fórmula $$\,\phi\,$$ nunca é semanticamente válida mesmo no comportamento total $$\,\Sigma$$.

Porém,  o facto da condição $$\,\alpha\models \phi\,$$ se verificar para todos os traços da classe $$(n,k)$$, não impede que exista um eventual traço $$\,\alpha\in\Sigma\,$$  que não pertence ao comportamento $$\,\Sigma_{(n,k)}$$  onde a condição não se verifica.
Portanto, se se provar a inconsistência de $$\,\Phi\,$$ no comportamento limitado $$\,\Sigma_{(n,k)}$$, não se pode garantir, com rigor, a inconsistência de $$\,\Phi\,$$ no comportamento $$\,\Sigma\,$$. 

Acresce ainda que nem mesmo a inconsistência de $$\,\Phi\,$$ para todos os traços limitados pode, em rigor, ser testada pelo algoritmo acima. De facto um traço limitado é codificado por uma sequência de variáveis com tamanho finito. No entanto esse tamanho não é limitado e, ao invés,  o algoritmo necessita de declarar um número limitado de variáveis $$\,n\,$$ e uma posição de “loop” $$\,k\,$$

Isto sugere que o algoritmo deve definir uma estratégia para testar  valores crescentes de $$\,n\,$$ até que exista confiança suficiente num resultado de inconsistência. 


----------


## Exemplo (D)

Vamos considerar de novo o  programa que temos vindo a considerar nos restantes exemplos deste capítulo. O programa é


    assert (z >= 0)
    0: while z > 0:
    1:    z = z - 1
    2: stop

e no exemplo (C) construímos o FOTS que o descreve.

Nesse FOTS o espaço de estados é determinado por pares  $$\,(z,c)\,$$.  A variável $$\,\alpha\,$$denota traços com $$\,n+1\,$$ estados

                                              $$\,\alpha \;\equiv\; (\alpha_0\,,\,\alpha_1\,,\cdots,\,\alpha_{n-1}\,,\,\alpha_n)$$

e cada $$\,\alpha_i\,$$ é um par de variáveis inteiras $$\,\alpha_i\equiv(z_i,c_i)\,$$. Vamos supor, por hipótese, que existe um laço no último estado de $$\alpha\,$$: o estado  $$\,\alpha_{n}\,$$ coincide com $$\,\alpha_{n-1}$$.

A condição $$\,\alpha \in \Sigma_{(n)}\,$$ codifica-se no predicado

                                $$\,\mathsf{init}(z_0,c_0)\,\land\,\bigwedge_{i=0}^{n-1}\,\mathsf{trans}(z_i,c_i,z_{i+1},c_{i+1})\,$$    
                        

A propriedade que vai ser verificada neste sistema dinâmico, tal como nos exemplos (A) e (B), vai afirmar que algures no futuro o programa termina. Pode-se escrever como 
                                                     $$\phi \;\equiv\quad \mathsf{F}\,(c=2)$$
A sua negação será então    $$\neg \phi \;\equiv\; \mathsf{G}\,((c=0)\lor(c=1))$$, cuja codificação num predicado será
                                                 $$\bigwedge_{i=0}^{n-1}\,((c_i=0)\lor(c_i=1))$$

| Neste problema, onde se tem sempre $$\,c\in \{0,1,2\}\,$$, o predicado $$(c\neq 2)\,$$ pode ser substituído por $$\,(c=0)\lor(c=1)$$  o que implica normalmente ganhos na eficiência da execução. |

Resumindo, o predicado cuja consistência devemos verificar é

                  $$\,\Phi_{(n)}\;\equiv\; \mathsf{init}(z_0,c_0)\,\land\,\bigwedge_{i=0}^{n}\,\mathsf{trans}(z_i,c_i,z_{i+1},c_{i+1})\,\land\,(z_{n+1}=z_n)\land(c_{n+1}=c_n)\,\land\,((c_n=0)\lor(c_n=1))$$


----------



# Safety First Order Transition Systems  (SFOTS)

Em vez de tentar verificar num FOTS uma propriedade arbitrária escrita  numa lógica temporal, como o BTL, muitos problemas de verificação limitam-se à verificação de *propriedades de segurança* do tipo 

> “algo indesejável nunca ocorre”.
> 

Nestes sistemas o “algo indesejável” exprime-se através de um **predicado de erro**  $$\,\mathsf{E}\,$$ que se adiciona ao FOTS. Assim, num contexto determinado pela teoria base e as variáveis $$\,(\mathcal{T},\mathsf{X})\,$$ que determina o espaço de estados,  define-se um **safety FOTS**  (ou **SFOTS)** como um triplo
                                                  $$\Sigma_{\mathcal{T},\mathsf{X}}\,\equiv\,\langle\,\mathsf{I}\,,\,\mathsf{T}\,,\,\mathsf{E}\,\rangle$$
definido pelo conjunto dos *estados iniciais* $$\,\mathsf{I}\,$$, a *relação de transição* $$\,\mathsf{T}\,$$ e o conjunto dos estados de erro $$\,\mathsf{E}\,$$.
  
  Num tal SFOTS

    - Um estado $$r$$ é **acessível** (“**reachable**”) se é um estado inicial — i.e.  $$\mathsf{I}(r)\,$$é válido —  ou então existe um outro estado acessível $$\,s\,$$ tal que  $$\,\mathsf{T}(s,r)\,$$é válido.
    - Um estado $$\,u\,$$ é **“unsafe”**  (**proibido**) se é um estado de erro — i.e. $$\,\mathsf{E}(u)\,$$é válido — ou então existe um outro estado proibido $$\,\upsilon\,$$tal que $$\,\mathsf{T}(u,\upsilon)\,$$ (ou  $$\,\mathsf{T}^{-1}(\upsilon,u)\,$$) é válido.
    - O sistema $$\,\Sigma\,$$ é **inseguro**  quando existe um estado proibido que também é acessível.

Pela definição **o conjunto** $$\,R\,$$ **dos estados acessíveis**  (“reachable”) é definido como o predicado mais forte (o “menor conjunto”) que verifica as seguintes condições

        1. $$\mathsf{I}(x) \to R(x)\;$$ é tautologicamente válido
        2. $$R(y)\,\land\,\mathsf{T}(y,x)\to R(x)\,$$ é tautolo gicamente válido
    

Igualmente o **conjunto** $$\,U\,$$ **dos estados inseguros** (“unsafe”) é definido como o predicado mais forte que verifica

        1. $$\mathsf{E}(x)\to U(x)\,$$ é tautológicamente válido,
        2. $$U(y) \,\land\, \mathsf{T}^{-1}(y,x) \to U(x)$$  é tautológicamente válido


| 1. Uma relação binária  $$\,\phi(x,y)\,$$  tem uma inversa que se obtém trocando a ordem dos argumentos<br><br>                                                             $$\phi^{-1}(x,y)\;\equiv\;\phi(y,x)$$<br>                                                        <br><br>2. Recorde-se que, dadas duas relações binárias $$\,\phi(x,y)\,$$ e $$\,\varphi(x,y)\,$$, prova-se a condição<br><br>                          $$\phi(x,y)\to\varphi(x,y)\;$$ é tautológicamente válido<br>    através de<br>                         $$\phi(x,y)\,\land\,\neg\varphi(x,y)\quad\text{é}\quad \mathsf{unsat}$$ |

Para verificar que não existe nenhum estado que seja simultaneamente acessível e proibido basta provar que

                                             $$R(x)\,\land\,U(x)\quad\text{é}\quad\mathsf{unsat}$$

Se não for possível provar esta condição existirá um modelo para o predicado $$\,R\,\land\,U\,$$ que cada  solução do SAT é um estado  indicativo do erro (um estado acessível e proibido).

| É evidente que esta metodologia só pode funcionar quando for possível calcular exatamente os predicados $$\,R\,$$ e $$\,U\,$$. Só raramente é possível determinar estes predicados exatamente  (por motivos que analisaremos no próximo capítulo) mas é possível  computar limites superiores $$\,R^\ast\,$$ e $$\,U^\ast\,$$;  de facto, é sempre  possível determinar predicados  $$\,R^\ast\,$$ e $$\,U^\ast\,$$  tais que  tanto  $$R\,\to\,R^\ast\;$$como $$\;U \to\, U^\ast\;$$são tautologias.<br>Desta forma, se  $$\,R^\ast \,\land\,U^\ast\,$$  for **unsat**, então  necessariamente $$\,R \land U\,$$ também é **unsat:** se a solução aproximada garante segurança então o sistema é seguro. O inverso porém não é necessariamente verdadeiro: pode existir um contra-exemplo $$\,s \in R^\ast \cap U^\ast\,$$ que não pertença a $$\,R\cap U\,$$. |


O conjunto $$\,R\,$$ dos estados acessíveis e o conjunto $$\,U\,$$ dos estados proibidos são definidos como os menores conjuntos de estados que verificam uma determinada relação de recorrência. 

Nomeadamente definindo os conjuntos por predicados pode-se definir com rigor o conjunto $$\;R_k\;$$ dos estados que são acessíveis de um estado inicial $$\,I\,$$ em $$\,k\,$$  passos da forma seguinte


        $$\left\{\begin{array}{lcl} R_0(x) & \equiv & \mathsf{I}(x) \\ R_k(x) & \equiv &(\exists\,y\,\centerdot\,R_{k-1}(y)\,\land\, \mathsf{T}(y,x) )\qquad\text{para todo}\; k > 0\end{array}\right.$$

O conjunto $$\,R\,$$ dos estados acessíveis coincide com a união de todos os $$\,R_k\,$$

                                                 $$R\;\leftrightarrow\;\bigvee_k\,R_k$$

Alternativamente $$\,R\,$$pode ser visto como  o menor conjunto que contém todos os $$\,R_k\,$$.

                            

De forma dual pode-se definir o conjunto dos estados inseguros (“unsafe”) em $$\,m\,$$ passos  pela relação de recorrência 


        $$\left\{\begin{array}{lcl} U_0(x) & \equiv & \mathsf{E}(x) \\ U_m(x) & \equiv & (\exists\,y\,\centerdot\,U_{m-1}(y)\,\land\, \mathsf{T}^{-1}(y,x)) \qquad\text{para todo}\; m > 0\end{array}\right.$$

De forma análoga o conjunto $$\,U\,$$ de todos os estados “unsafe”   pode ser interpretado como o predicado mais forte tal que $$\;U_m\,\to\,U\;$$ é tautológicamente válido para todo $$\,m\geq\, 0\,$$.


    > A condição de segurança do SFOTS $$\,\Sigma\,\equiv\,\langle\,\mathsf{I}\,,\,\mathsf{T}\,,\,\mathsf{E}\rangle\,$$   será então expressa como 
    >                                     $$\;R_k\,\land\,U_m\;\text{é}\;\mathbf{unsat}$$   para todos $$\,k\,,\,m\,\geq 0$$



# Verificação FOTS em traços não-limitados 

Por vezes  não é possível ou não é eficiente usar a metodologia BMC na verificação de propriedades dinâmicas de um FOTS; isso ocorre frequentemente quando, mesmo aumentando o número $$\,n\,$$  de estados em cada traço, a sequência de comportamentos $$\,\{\Sigma_{(n)}\}_{n>0}\,$$ não converge de forma suficientemente rápida.  Note-se que $$\,n\,$$  é o principal parâmetro que afecta a complexidade do algoritmo SAT.

Nestes casos não é possível assumir que o número de estados distintos é limitado. Como os traços não são limitados a sua descrição, para efeitos da verificação de propriedades, tem de usar algum processo indutivo. 

Pelo mesmo motivo a semântica da lógica temporal não pode ser definida da mesma forma que foi feita para a “bounded temporal logic”: as definições do significado dos operadores temporais $$\,\mathsf{G}, \mathsf{F}\,\text{e}\,\mathsf{U}\;$$ são muito mais complexas e não permitem, no caso geral, uma formulação em  SMT’s.

Por essas razões, enquanto com o BMC é possível verificar qualquer fórmula $$\,\phi\,$$ da “bounded temporal logic”, com traços não limitados é necessário restringir a classe de fórmulas que podem ser verificadas. 
Normalmente é possível verificar a validade semântica das designadas *propriedades de segurança.* Isto *é,* fórmulas **da forma $$\,\mathsf{G}\,P\,$$ em que $$\,P\,$$ é um predicado,

**Problema** 

    - Dados  um FOTS 
                                $$\Sigma\;\equiv\;\langle\,\mathsf{X}\,,\,\mathsf{init}\,,\,\mathsf{trans}\,\rangle$$
        e um predicado $$\,P\,$$.
    - Pretende-se verificar que, se $$\,\alpha\,$$ é um traço do comportamento de $$\,\Sigma\,$$, então  $$\,P\,$$ é válido em todos os estados desse traço.  Isto é

                                                       $$\alpha\in \Sigma\;\Rightarrow\;\forall n\geq 0\,\centerdot\, P(\alpha_n)$$

**O que significa**  $$\,\alpha\in \Sigma\,$$?
Recordemos  que, se for   $$\;\alpha \,\equiv\langle \alpha_0,\cdots,\,\alpha_n\,,\,\alpha_{n+1}\,,\cdots\rangle\,$$,  e se se verificar  $$\,\alpha\in \Sigma\,$$então verifica-se necessariamente

        1. é válido  $$\;\mathsf{init}(\alpha_0)\;$$
        2. para todo $$\,n\geq 0\,$$  é válido  $$\;\mathsf{trans}(\alpha_n,\alpha_{n+1})$$ .

Isto é
                                           $$\alpha\in \Sigma\,\Rightarrow\, (\mathsf{i}) \,\land\,(\mathsf{ii})$$

**O que significa**  $$\;\forall\,n\geq 0\,\centerdot\,P(\alpha_n)\;$$?
O significado desta fórmula quantificada  estabelece-se através do princípio da indução da aritmética.  Nomeadamente  verifica-se   $$\;\forall\,n\geq 0\,\centerdot\,P(\alpha_n)\;$$ quando

        iii.  é válido$$\;P(\alpha_0)$$
        iv.  para todo $$n\geq 0\,$$ é válido $$\,P(\alpha_n) \to P(\alpha_{n+1})\,$$.

Aqui a implicação é

                                      $$(\mathsf{iii})\,\land\,(\mathsf{iv})\,\Rightarrow\, \forall\,n\geq0\,\centerdot\,P(\alpha_n)$$


Temos agora de juntar estes dois pares de condições.  Por razões que serão evidentes em seguida vamos designar esta condição por  $$\infty$$-**Indução** 

$$\infty$$-**Indução** 

> Para um traço $$\;\alpha\in \Sigma\,$$ arbitrário,   devem-se verificar as condições
>        (a)  $$\;\mathsf{init}(\alpha_0)\,\land\,\neg\,P(\alpha_0)$$  é inconsistente
>        (b)  para todo $$\,n\,$$,  $$\;\mathsf{trans}(\alpha_n,\alpha_{n+1}) \,\land\,P(\alpha_n)\,\land\,\neg\,P(\alpha_{n+1})\;$$     é inconsistente

Nestas circunstâncias  obtemos o resultado essencial desta metodologia 


>                                    $$\infty\!\!-\!\!\mathsf{Induction}\;\Leftrightarrow\;\forall\,\alpha\in\Sigma\,\centerdot\, \forall n\,\centerdot\,P(\alpha_n)$$


## Indução Simples

Normalmente aplicação direta da $$\infty$$-**Indução**  não é viável; tal implicaria conhecer especificamente os diversos estados $$\,\alpha_n\,$$ que, como sabemos, formam uma sequência  infinita.

A *indução simples,*  que agrupa  $$\,0$$-**indução** e $$1$$-**indução,**   são aproximações às  condições  da $$\infty$$-**Indução** substituindo nas condições $$(\mathsf{i})$$ e $$(\mathsf{ii})$$, a quantificação “$$\alpha$$ é um traço arbitrário”    pela quantificação  em relação a todos os estados $$\,x\,$$ ou pares de estados $$\,x,y\,$$ quer esses estados pertençam a um traço ou não.

$$0$$-**Indução**

> Para todo o estado $$\,x\,$$
>        (a) $$\quad \neg\,P(x)\quad$$  é  inconsistente

$$1$$-**Indução**

> Para todo par de estados $$\,x,y\,$$ deve-se verificar
>        (a) $$\quad\mathsf{init}(x)\,\land\,\neg P(x)\quad$$  é  inconsistente
>        (b) $$\quad\mathsf{trans}(x,y) \,\land\, P(x)\,\land\,\neg\,P(y)\quad$$ é inconsistente

Obviamente  a quantificação “para todos os pares de estados $$\,x,y\,$$”  inclui a quantificação “para todos os pares consecutivos $$\,\alpha_n,\alpha_{n+1}\,$$ do traço $$\alpha\,$$” , Portanto, se as condições da $$1$$-**Indução** se verificarem então também se verificam as condições da $$\infty$$-**Indução** :  a $$1$$-**Indução** tem condições **mais fortes** do que as da $$\infty$$-**Indução**.


>                            $$0\text{-}\mathsf{induction}\;\Rightarrow\;1\text{-}\mathsf{induction}\;\Rightarrow\;\infty\text{-}\mathsf{induction}\;\Leftrightarrow\;\Sigma\,\models\,\mathsf{G}\,P$$

Também se as condições da $$1$$-**Indução**  não se verificarem isso não implica que as condições da  $$\infty$$-**Indução**  não se verificam.

----------

A grande vantagem computacional da indução simples em relação à $$\infty$$-**Indução**  é o facto de poderem ignorar traços específicos e poderem ser codificados como um problema SAT.
Para codificar estas duas condições em SAT temos de introduzir variáveis $$\,{X}\,$$ e $$\,Y\,$$ e  usar a abordagem das provas por contradição


    - $$0$$-**induction**
        1. $$\quad \neg P(x)\quad$$ é  **unsat** 


    - 1-**induction** 
        1. $$\quad\mathsf{init}(X)\,\land\,\neg \,P(X)\quad$$ é  **unsat**
        2. $$\quad\mathsf{trans}(X,Y)\,\land\,P(X)\,\land\,\neg\,P(Y)\quad$$é   **unsat**
    

É conveniente referir mais uma vez que o facto de qualquer destas aproximações não se verificar, o que ocorre quando o “solver” SAT devolve a mensagem **sat** , não implica que a condição original seja inválida. É esta incerteza que os restantes métodos de aproximação procuram diminuir.


----------
## Exemplo (E)

Considere-se o seguinte código


    assert (a > 0) and (b > 0)
    0: while (a != b):
         if a > b then a = a - b
         elif a < b then b = b - a
    1: stop

Pretende-se verificar a propriedade de segurança  $$\,\tau \equiv (a > 0) \land (b > 0)\,$$.

Vamos começar por definir o FOTS que descreve este programa.


1. A teoria SMT é uma qualquer  teoria base contendo os inteiros; por exemplo, $$\mathsf{LIA}$$.
2. O espaço de estados é definido por três variáveis inteiras:  $$\,a\,,\,b\,$$e o “program counter” $$\,c\,$$. 
    O domínio das duas primeiras é $$\,\mathbb{N}\,$$,  e o do “program counter” é binário $$\,\{0,1\}\,$$. 
3. O conjunto dos estados iniciais é determinado pelo predicado
                    $$\mathsf{init}(a,b,c)\;\equiv\;(a>0)\land(b>0)\land(c=0)\,$$
4. A relação de transição é descrita pelo predicado

      $$\mathsf{trans}(a,b,c,a',b',c')\;\equiv\;$$
          $$\left\{\begin{array}{lr} (a=b)\land (c=0) \land (a'=a)\land (b'=b) \land (c'=1) & \lor \\ (a > b)\land(c=0)\land (a'+b=a) \land (b'=b)\land (c'=0) & \lor \\ (a < b)\land (c=0) \land (b'+a = b)\land (a'=a)\land (c'=0) & \lor \\ (c=1)\land(c'=1)\land (a'=a)\land (b'=b) & \end{array}\right.$$


| Note-se que, principalmente quando são variáveis de domínio infinito, quase sempre é boa política evitar predicados  $$\,(a\neq b)\,$$. <br>Neste programa só interessam realmente duas posições do “program counter”: no início do ciclo, representado por $$0$$ e no final, representado por $$1$$. |

O uso do princípio de indução para verificar a propriedade  $$\,\mathsf{G}\,((a>0)\land (b>0))$$  vai consistir em provar a inconsistência dos dois predicados  seguintes


    - $$\,\mathsf{init}(a,b,c) \land ((a \leq 0) \lor (b\leq 0))$$
    - $$\mathsf{trans}(a,b,c,a',b',c')\land(a>0)\land(b>0)\land ((a' \leq 0)\lor (b'\leq 0))$$


----------
# $$k$$-Indução
                                       $$\Sigma\;\equiv\;\langle\,X, \mathsf{init}\,,\,\mathsf{trans}\,\rangle$$

A $$k$$-**Indução**  generaliza a $$1$$-**Indução**  quantificando não só em relação a pares de variáveis $$\,\mathsf{X},\mathsf{Y}\,$$,  usadas na indução simples , para um tuplo de $$\,k+1\,$$ variáveis representadas por
                                                      $$\,\mathsf{X}^{(0)}\,$$,  $$\,\mathsf{X}^{(1)}\,$$ , $$\cdots$$,$$\,\mathsf{X}^{(k)}\,$$ 

Na indução simples pode  acontecer que o predicado  $$\,P\,$$ não permita provar a tautologia de 

                                              $$\,P(X)\,\land\,\mathsf{trans}({X},{Y}) \,\to\, P({Y})$$
                                              
porque  a hipótese $$\,P(X)\,\land\,\mathsf{trans}(X,Y)\,\,$$ é um antecedente demasiado fraco para forçar a conclusão $$\,P(Y)$$ tautologicamente .

Uma possível solução passa por reforçar o conjunto de hipóteses. Por exemplo,  pode-se introduzir um estado intermédio $$\,Z\,$$ entre $$X$$ e $$Y$$ e exigir que nesse estado intermédio também se verifique $$\,P\,$$. Isto é, a condição (b) assume a forma


                 (b)      $$P(X)\land P(Z)\land\mathsf{trans}(X,Z) \land \mathsf{trans}(Z,Y) \,\to\,P(Y)\,$$   é tautologia

No entanto a condição (a) também tem de ser substituída, neste caso, por duas condições: a primeira  é equivalente à da indução simples: diz que num qualquer estado inicial a propriedade $$P$$ tem de ser válida
                     (a1)   $$\mathsf{init}(X)\,\to\,P(X)$$    é tautologia
A segunda condição diz que num estado imediatamente a seguir a um estado inicial deve-se comportar como um estado inicial:  o predicado $$P$$ também tem de ser válido 
                     (a2)  $$\mathsf{init}(X) \,\land\, \mathsf{trans}(X,Y) \,\to\,P(Y)\quad$$é tautologia

Esta técnica de prova designa-se por **“**$$2$$**-induction”**.  

Como a quantificação “para todos $$X,Y,Z$$” inclui a quantificação “para todos $$X,Y$$” , sendo válidas as condições da $$1$$-induction  são válidas as condições  da $$2$$-induction.


No contexto dos FOTS, seguindo os mesmos passos que se usou na indução simples, a $$2$$**-induction** vai  exigir predicados em 3 variáveis:  $$\,{X}\,,\,{Y}\;\text{e}\;{Z}$$.


----------
> Dado um predicado $$\,P\,$$, para provar que $$\,\mathsf{G}\,P\,$$ é semanticamente válido no FOTS $$\,\Sigma\,$$ é suficiente provar que são inconsistentes todos os predicados
> 
>   (a1)  $$\quad\mathsf{init}({X}) \,\land\, \neg\,P({X})\,$$
> 
>   (a2)  $$\quad\mathsf{init}({X}) \,\land\,\mathsf{trans}({X},{Y}) \,\land\,\neg\,P({Y})\,$$
> 
>   (b) $$\quad P({X})\,\land\,\mathsf{trans}({X},{Y}) \,\land\,P({Y})\,\land\,\mathsf{trans}({Y},{Z}) \,\land\,\neg\,P({Z})$$  
----------

Generalizando,  a ****$$k$$**-induction**  vai exigir uma formulação em $$\,k+1\,$$variáveis: $$\,{X}^{(0)}\,,\cdots,\,{X}^{(k)}\,$$.


----------
> Dado um predicado $$\,P\,$$, para provar que $$\,\mathsf{G}\,P\,$$ é semânticamente válido no FOTS $$\,\Sigma\,$$ é suficiente provar que são inconsistentes todos os predicados
> 
>   (a) $$\quad\mathsf{init}({X}^{(0)}) \,\land\, \bigwedge_{i=0}^{j-1}\,\mathsf{trans}({X}^{(i)},{X}^{(i+1)})\,\land\, \neg\,P({X}^{(j)})\,$$         
>                                                                                   para todo  $$\,j=0,\cdots,k-1$$
> 
>   (b)  $$\quad(\bigwedge_{i=0}^{k-1}P({X}^{(i)})\,\land\,\mathsf{trans}({X}^{(i)},{X}^{(i+1)}))\,\land\,\neg\,P({X}^{(k)})$$  
----------

Para provar a inconsistência procedemos da forma usual: submete-se cada um dos predicados como “query” de um SAT e verifica-se a resposta do “solver”. 
Se a resposta for sempre  **unsat,**  então a condição em causa verifica-se. Ao contrário se a resposta for **sat** para alguma das condições (a), então  os modelo fornecido pelo “solver”  são contra-exemplos em relação aos estados iniciais; a partir desses modelos  será possível ver a razão dessa falha. Se a resposta for **unsat** na condição (a) e **** **sat**  na condição (b) então existe um modelo onde se chega a um estado alcançável onde a propriedade não se verifica.


Quanto maior for $$\,k\,$$ mais provável é assegurar estas  condições da $$k$$-**induction**. Nomeadamente provar as condições $$\infty\text{-}\mathsf{induction}\,$$ implicaria (se fosse implementado) incluir um número infinito de variáveis $$X^{(i)}$$ e ter apenas a condição (a) imposta. É semelhante a um BMC mas com comprimento infinito.

No entanto o número de variáveis  a incluir na prova cresce linearmente com  $$\,k\,$$ o que aumenta o espaço de procura e, por isso, a complexidade  das provas.

Em resumo a relação entre estas coleções de condições será sempre
      

              $$\,0\text{-}\mathsf{induction}\,\Rightarrow\,1\text{-}\mathsf{induction}\,\Rightarrow\,\cdots\,\Rightarrow\,k\text{-}\mathsf{induction}\,\Rightarrow\,\infty\text{-}\mathsf{induction}\,\Rightarrow\,\Sigma\,\models\,\mathsf{G}\,P$$
# Considerações genéricas sobre indução


## Limites superiores indutivos

No estudo da verificação de propriedades $$\,\mathsf{G}\,\mathsf{P}\,$$ (as “boas propriedades universais”)  num SFOTS

                                          $$\Sigma_{\mathcal{T},\mathsf{X}}\;\equiv\;\langle\,\mathsf{I}\,,\,\mathsf{T}\,,\,\mathsf{E}\,\rangle$$

pode-se considerar que a “boa propriedade”   $$\,P\,$$ determina o predicado de erro

                                             $$\mathsf{E}\;\equiv\;\neg {P}$$

Na discussão que se segue podemos estender a análise ignorando as particularidades da propriedade $$\,P\,$$ e considerando apenas as interações dos predicados $$\,\mathsf{I}$$ e $$\,\mathsf{E}\,$$ com as conjuntos

    -  $$\mathcal{R}\;\equiv\;\bigvee_{i\geq 0}\,R_i\;$$  é o  *conjunto de* *estados acessíveis* 
    -  **$$\;\mathcal{U}\;\equiv\;\bigvee_{j\geq 0}\,{U_j}\,$$  é o  *conjunto de* *estados proibidos* 

sendo $$\,\{R_i\}\,$$ a sequência dos conjuntos de estados acessíveis em exatamente $$\,i\,$$ passos e $$\,\{U_j\}\,$$ a sequência dos conjuntos de estados proibidos em exatamente $$\,j\,$$passos.

Recorde-se que as sequências $$\,\{R_i\}\,$$ e $$\;\{U_j\}\;$$ são inicializadas, normalmente, com $$\,\mathsf{I}\,$$ e $$\,\mathsf{E}\,$$.

                                                $$R_0\,\equiv\;\mathsf{I}\qquad$$,$$\qquad U_0\;\equiv\;\mathsf{E}$$

No entanto, por enquanto, vamos considerar que $$\,R_0\,$$ e $$\,U_0\,$$ são arbitrários e vamos apenas considerar as relações de recorrência que determinam os restantes elementos das sequências.


        $$R_i(r)\;\equiv\;\exists\,s\,\centerdot\,R_{i-1}(s)\,\land\,\mathsf{T}(s,r)\qquad,\qquad U_j(u)\;\equiv\;\exists\,\upsilon\,\centerdot\,U_{j-1}(\upsilon)\,\land\,\mathsf{T}^{-1}(\upsilon,u)$$


![](https://paper-attachments.dropboxusercontent.com/s_EDB2624DDEF090AA199A45B890E4B7EFEBFCEA14A3B963022522AAEE518F997E_1761593523929_reachable_unsafe.png)


No caso geral $$\,\mathcal{R}\,$$ e $$\,\mathcal{U}\,$$ podem não ser computáveis; isto é, podem não existir limites finitamente representáveis  para a disjunções contáveis $$\;\bigvee_i\,R_i\,$$  e $$\;\bigvee_j\,U_j\,$$ .
Sabemos, no entanto, que existe sempre um **limite superior,** que vamos representar por $$\,\overline{R}\,$$ para todos os $$\,R_k\,$$ ; isto é um predicado tal que  $$\,R_i\to \overline{R}\,$$  seja válido para todo $$\,i\,$$. Em último caso pode-se fazer $$\,\overline{R}\;\equiv\;\mathtt{True}\;$$. 
Dualmente pode-se considerar um **limite superio**r $$\,\overline{U}\,$$ para todos os $$\,U_j\,$$; isto é, pretende-se que seja $$\,U_j\to\overline{U}\;$$ para todo $$\,j\,$$.  
Obviamente para garantir segurança usando estes limites superiores temos de garantir que $$\,\overline{R}\,$$ não intersecta $$\,\overline{U}\,$$. Por isso não se pode considerar limites superiores arbitrariamente grandes e é necessário verificar se existem limites superiores que possam garantir a segurança do SFOTS.

Dada uma relação de transição $$\,\mathbf{\tau}\,$$, um  predicado $$\;\varphi\;$$ é **indutivo para** $$\,\tau\,$$ quando verifica

                                    $$\varphi(X) \,\land\,{\tau}(X,Y)\,\to\, \varphi(Y)\quad$$  é tautologia
                
> Seja$$\,\{\phi_k\}_{k\geq 0}\,$$uma sequência de predicados que verificam, para todo $$\,k\geq 0\,$$
>                                      $$\phi_k(X)\,\land\,\tau(X,Y)\,\to\,\phi_{k+1}(Y)\;\quad\;\text{é tautologia}$$
> Se $$\;\varphi\;$$ for indutivo e se  for $$\,\phi_0 \subseteq \varphi\,$$, então  verifica-se $$\;\phi_k\,\subseteq\,\varphi\,$$  para todo $$\,k\geq\,0$$
| A prova é feita por indução:  por hipótese a relação $$\,\phi_k\subseteq\varphi\,$$ verifica-se para $$\,k=0\,$$.  Se for $$\,\phi_k\subseteq \varphi\,$$ então $$\,\phi_{k+1}\,=\,\tau(\phi_k)\subseteq \tau(\varphi)\,\subseteq\,\varphi$$ . |

Este resultado permite dar condições suficientes para que $$\,\overline{R}\;\text{e}\;\overline{U}\,$$ sejam limites superiores das sequências $$\,\{R_i\}\,$$ e $$\,\{U_j\}\,$$ respectivamente: basta que sejam indutivos para a relação $$\,\mathsf{T}\,$$ e $$\,\mathsf{T}^{-1}\,$$ respetivamente,  verifiquem $$\,\mathsf{I}\to \overline{R}\,$$ e $$\,\mathsf{E}\to\overline{U}\,$$; se adicionalmente se verificar que  $$\,\overline{R}\;\land\; \overline{U}$$  é inconsistente então o **SFOTS** é seguro.


# “Look aheads” : propriedades de animação (*liveness*)

Considere-se o seguinte algoritmo


    assert type(z) == int and z > 0 
    0 : while z > 0
           z = z - 1
    1 : assert z == 0 

Quer-se provar que o algoritmo termina e termina corretamente usando verificação em traços infinitos; nomeadamente usando indução. Formalmente queremos provar que existe um estado onde se verifica $$\;(z=0)\;$$; isto é, temos de provar que se verifica uma *propriedade de animação* $$\;\mathsf{F}\,(z=0)$$.

Ao contrário dos SFOTS’s este não é um algoritmo que é aferido por uma *propriedade de segurança* ; isto é, uma propriedade da forma $$\,\mathsf{G}\,(\neg E)\,$$ —   “sempre no futuro não se atinge um estado de erro”. Estes são os problemas que usualmente são resolvidos por indução; de facto as técnicas de indução simples e $$k$$-indução, estão definidas para exatamente este tipo de propriedades.

Não é o caso deste problema. Pelo contrário aqui a propriedade que se pretende validar é uma *propriedade de animação*; isto é, uma propriedade  da forma  $$\,\mathsf{F}\,P\,$$ —  “eventualmente no futuro atinge-se um estado de paragem”. 

Aqui em vez do predicado $$\,E\,$$ determinando os “estados de erro”, temos um predicado $$\,P\,$$ que determina os “estados de paragem”.   Pode-se escrever $$\;\mathsf{F}\,P \;\equiv\; \neg\,\mathsf{G}\,(\neg\,P)\;$$ mas, de qualquer forma,  continua a não ser evidente como se pode usar a indução neste caso. 

A menos que exista algum predicado $$\,P^\ast\,$$ tal que a validade de  $$\,\mathsf{G}\,P^\ast\,$$ force a validade de    $$\,\mathsf{F}\,P\;$$. Se for possível construir  $$\,P^\ast\,$$, então pode-se usar indução para provar $$\,\mathsf{G}\,P^\ast\,$$ e daí concluir a validade de $$\,\mathsf{F}\,P\,$$.

Por razões que analisaremos em seguida um tal predicado, se existir, será designado por **look ahead** . Intuitivamente é uma propriedade universal ($$\,\mathsf{G}\,P^\ast\,$$ sugere que a propriedade é sempre válida em todos os estados de um traço) e por isso “olha à frente” do predicado $$\,P\,$$e de um eventual estado onde a propriedade deva ser válida. 

Infelizmente, para um predicado arbitrário $$\,P\,$$, este tipo de construção nem sempre é possível . No entanto em certas situações particulares é possível . Antes de examinarmos, neste particular problema, como se faz a construção $$\,P \,\leadsto\,P^\ast\,$$ convém construir o  respetivo FOTS.

O  $$\,\mathsf{FOTS}\,$$ que descreve este programa é  definido por

    - Um estado definido por um par de variáveis inteiras $$\,(c,z)\,$$ com o contador $$\,c\in\{0,1\}\,$$ e a variável  $$\,z\in \mathbb{Z}\,$$. Estas variáveis determinam que a lógica SMT usada é a `QF_LIA`.
    - O predicado definindo os estados iniciais $$\;\mathsf{I}\,\equiv (c = 0)\land(z > 0)\,$$
    - Neste modelo acrescenta-se o predicado  “estados de paragem”  $$\,\mathsf{P}\equiv (c = 1)\land(z=0)\,$$.
    - A relação de transição é
         $$\mathsf{T}(c,z,c',z') \equiv$$ 
                      $$\;(c=0)\land(z > 0)\land(c'=0)\land(z'=z-1) \,\lor\,$$
                        $$(c=0)\land(z=0)\land(c'=1)\land(z'=z)\,\lor\,$$
                            $$(c=1)\land(c'=c)\land(z'=z)$$


Um passo intermédio para verificar que $$\,\mathsf{P}\,$$ é um estado de paragem legítimo consistirá em verificar se, uma vez atingido um estado  $$\,s\in\mathsf{P}\,$$ , toda a transição $$\,\mathsf{T}(s,r)\,$$ conduz a um estado $$\,r\,$$que ainda é um estado de paragem. 
Por outras palavras, é necessário provar que $$\,\mathsf{P}\,$$ é um predicado indutivo o que pode ser verificado facilmente usando indução. Basta verificar se

                                        $$\mathsf{P}(c,z)\,\land\,\mathsf{T}(c,z,c',z')\,\land\,\neg\,\mathsf{P}(c',z') \quad\text{é unsat}$$

A outra questão é saber como realmente se chega a esse primeiro estado $$\,s\in\mathsf{P}\,$$ a partir de um estado inicial $$\,i\in\mathsf{I}\,$$. Aqui temos de entrar com a particularidade de o programa frisar que a variável $$\,z\,$$ toma valores inteiros positivos que inicialmente verificam $$\,z> 0\,$$ e que, em cada passo até atingir $$z=0$$, são decrementados uma unidade.
Neste caso o facto da relação  $$\,<\,$$ nos números naturais $$\,\mathbb{N}\,$$ ser  uma [ordem bem fundada](https://en.wikipedia.org/wiki/Well-founded_relation#References)  diz-nos que qualquer sequência  estritamente decrescente de números naturais  eventualmente termina em um mínimo. Nomeadamente  não existem sequências infinitas  de números naturais que sejam estritamente decrescentes.
Como neste exemplo os valores de $$\,z\,$$ não-nulos formam uma sequência estritamente decrescente,  o mínimo tem de ser forçosamente zero.
 
Por isso, basta assegurar que em cada transição o valor de $$z$$ é zero e permanece zero ou então é não-nulo e decresce. 
Formalmente: definindo o predicado

                $$P^\ast(c,z,c',z') \;\equiv\;(z > 0)\land (z' < z) \,\lor\, (z = 0)\land (z' = z)$$

o facto de os inteiros positivos formarem uma ordem bem fundada assegura que

                                           $$\mathsf{G}\,P^\ast \,\to\,\mathsf{F}\,(z=0)$$       é válido

Para assegurar que  $$\,\mathsf{G}\,\mathsf{P}^\ast\,$$  é válido usando indução (e é esse o nosso objectivo) temos que:

    - garantir que $$\;\mathsf{P}^\ast\,$$ é indutivo, e
    - nos estados iniciais  $$\,\mathsf{P}^\ast$$  é válido

Tecnicamente temos uma dificuldade com este requisito uma vez que $$\,P^\ast\,$$ não é, tal como os predicados $$\,\mathsf{I}\,,\,\mathsf{E}\,...$$ , um predicado unário que toma argumento um só estado; pelo contrário, é um predicado binário que, tal como a relação de transição $$\,\mathsf{T}\,$$ , toma como argumentos dois estados: o antecessor e sucessor da transição.

Para ver o que significa um predicado binário ser indutivo vamos adiar por momentos este exemplo e vamos considerar o caso geral de um FOTS $$\,\Sigma = \langle\,{X}\,,\,\mathsf{I}\,,\,\mathsf{T}\,,\,\mathsf{P}\,\rangle\,$$ com variáveis de estado $$\,{X}\,$$, estados iniciais $$\,\mathsf{I}\,$$, relação de transição $$\,\mathsf{T}\,$$ e estados de paragem $$\,\mathsf{P}\,$$.


----------

Considere-se um predicado binário  genérico $$\,\varphi(X,Y)\,$$  que estabelece uma relação entre o valor das variáveis $$\,X\,$$ e valores de variáveis $$\,Y\,$$.  Quando se constrói  a conjunção

                                       $$\,\varphi(X,Y)\,\land\,\mathsf{T}(X,Y)\,$$

restringe-se a relação entre variáveis cujos valores determinam o estado antes e depois de uma transição. Porém se quisermos avaliar a evolução de $$\,\varphi(X,Y)\,$$ quando ambos os seus argumentos evoluem um passo de transição, então é necessário  introduzir uma terceira variável $$\,Z\,$$ que representam os valores de $$\,Y\,$$ após uma transição; isto é, precisamos de considerar as consequências da conjunção

                                 $$\,\varphi(X,Y)\,\land\,\mathsf{T}(X,Y)\,\land\,\mathsf{T}(Y,Z)$$

O predicado $$\,\varphi\,$$ é indutivo quando a validade desta conjunção de predicados implicar a validade de $$\,\varphi(Y,Z)\,$$.  Resumidamente

> O predicado binário $$\,\varphi\,$$ é indutivo quando
>                          $$\,\varphi(X,Y)\,\land\,\mathsf{T}(X,Y)\,\land\,\mathsf{T}(Y,Z)\,\land\,\neg\,\varphi(Y,Z)\quad\text{é}\quad \mathbf{unsat}$$

Para verificar com indução a validade de uma condição de segurança da forma $$\,\mathsf{G}\,\varphi\,$$ é necessário verificar a condição anterior para assegurar que $$\,\varphi\,$$ é indutivo mas também é necessário verificar que $$\,\varphi\,$$ é válido nos estados iniciais. Como $$\,\varphi\,$$ depende do estado inicial mas também de um estado imediatamente seguinte, é necessário provar que

                                    $$\mathsf{I}(X)\,\land\,\mathsf{T}(X,X')\,\to\,\varphi(X,X')\quad\text{é tautologia}$$
----------

Regressando ao nosso exemplo, para verificar a validade de $$\,\mathsf{G}\,\mathsf{P}^\ast\,$$ temos de garantir que  $$\,\mathsf{P}^\ast\,$$ é indutivo mas também que $$\,\mathsf{P}^\ast\,$$ é válido no estado inicial e num estado que se siga. Para isso temos  de garantir
                                       $$\,\mathsf{I}(c,z)\,\land\,\mathsf{T}(c,z,c',z')\,\land\,\neg\,\mathsf{P}^\ast(c,z,c',z')\quad\text{é}\quad\mathsf{unsat}$$


----------

**Em resumo**

Dado um FOTS  $$\,\Sigma = \langle\,{X}\,,\,\mathsf{I}\,,\,\mathsf{T}\,\rangle\,$$ , e um conjunto de *estados de paragem* determinado por um predicado$$\,\mathsf{P}\,$$*,* quer-se verificar 

                                                        $$\Sigma \,\models\,\mathsf{F}\,\mathsf{P}$$ 

Segue-se a seguinte metodologia:

1. Em primeiro lugar é necessário  verificar que realmente $$\,\mathsf{P}\,$$ é um conjunto de estados de paragem: em qualquer traço de $$\,\Sigma\,$$ quando se alcança um estado onde $$\,\mathsf{P}\,$$ é válido, em todos os estados subsequentes $$\,\mathsf{P}\,$$ continuará válido.
    Para formalizar esta condição basta exigir que $$\,\mathsf{P}\,$$ seja um predicado indutivo; isto é, se $$Y\,$$denota um “clone” de $$\,X\,$$, então
                                                 $$\mathsf{P}\,\land\,\mathsf{T}\,\land\,\neg\,\mathsf{P}'$$    é    $$\mathsf{unsat}$$


2. O segundo passo consiste em encontrar (se possível) um predicado $$\,{P}^\ast$$ que verifique
                          $$\,\Sigma\,\models\,\mathsf{G}\,P^\ast\quad$$implica $$\quad \Sigma\models\,\mathsf{F}\,\mathsf{P}$$
    Normalmente esta condição não é verificável via SAT porque exige propriedades algébricas da teoria SMT de suporte (tal como a invocada no nosso exemplo: a ordem nos inteiros é bem-fundada) que não estão diretamente acessíveis na SMT.
    
3. Em terceiro lugar, o predicado $$\,P^\ast\,$$ vai ter necessidade de “ver para além do estado presente” um determinado número de passos de transição. Seja $$\,k\,$$ esse número de passos necessários. Então vão ser necessários  $$\,k+1\,$$ “clones” das variáveis $$\,X\,$$ aqui enumerados como $$\,X_1,\cdots,X_{k+1}\,$$ e o predicado $$\,P^\ast\,$$ vai ter $$\,k+1,$$ argumentos; será   $$X\equiv X_0\,$$ e   $$P^\ast(X_0,X_1,\cdots,X_{k})$$. 
4. A primeira condição é a *condição de base*: para verificar  $$\,\Sigma\,\models\,\mathsf{G}\,P^\ast\;$$,  é preciso  verificar que no estado inicial de um traço arbitrário   o predicado  $$\,P^\ast\,$$é válido: isto é,  
                $$\mathsf{I}(X_0)\;\land\;\bigwedge_{i=0}^{k-1}\,\mathsf{T}(X_{i},X_{i+1})\;\land\;\neg\,P^{\ast}(X_0,\cdots,X_{k})\qquad\text{é}\quad\mathsf{unsat}$$
5. Em segundo lugar, como se pretende que $$\,P^\ast\,$$ seja universal, vai-se exigir que o *seja indutivo*. A 2ª condição de verificação será
             $$P^\ast(X_0,X_1,\cdots,X_{k})\;\land\;\bigwedge_{i=0}^{k}\,\mathsf{T}(X_{i},X_{i+1})\;\land\;\neg\,P^\ast(X_1,\cdots,X_{k+1})\quad\text{é}\quad\mathsf{unsat}$$

Resumidamente 

    - *condição de base* :   $$\quad \mathsf{I}\,\land\,\mathsf{T}^k\,\land\,\neg\,({P}^\ast)'\quad$$é  **unsat** 
    - *passo indutivo*:       $$\quad P^\ast\,\land\,\mathsf{T}^k\,\land\,\neg\,(P^\ast)'$$  é **unsat** 

