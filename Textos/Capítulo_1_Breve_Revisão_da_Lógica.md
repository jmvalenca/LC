# Capítulo 1:  Breve Revisão da Lógica

# Domínios e Computações

$$\mathbb{N}\,$$ denota o domínio dos números naturais e  $$\mathcal{B}\,\equiv\,\{0,1\}\,$$ (ou $$\mathbf{2}$$) denota o domínio dos *bits*. O domínio $$\,\mathcal{B}^\ast \,\equiv\,\{0,1\}^\ast\,$$ denota o domínio das *strings* de bits finitas. Os domínios $$\mathbb{N}\,$$ e $$\,\mathcal{B}^\ast\,$$ são isomórficos; na maioria dos problema  é indiferente usar um ou o outro.

Neste contexto $$\,|x|\,$$ denota o *comprimento* da sequência de bits $$\,x\in\{0,1\}^\ast\,$$. Para um inteiro $$\,n\,$$, o seu *tamanho* é o comprimento da menor string $$\tilde{n}\,$$ que codifica $$\,n\,$$; isto é   ** $$\,|n|\,\equiv\,|\tilde{n}|\,$$ .

 Uma função que estabelece o isomorfismo $$\,\{0,1\}^\ast \to \mathbb{N}\,$$ é, usualmente,

                                  $$\,x\mapsto 2^{|x|}- 1 + \sum_{i=0}^{|x|-1}\,x_i\,2^i \,$$

mas outras podem ser utilizadas. [^1]

Esta função é conhecida por **enumeração lexicográfica**  das strings, uma vez  que as enumera  com se indica sem seguida   $$\varepsilon\,,\,0\,,\,1\,,\,00\,,\,01\,,\,10\,,\,11\,,\,000\,,\,001\,,\,010\,,\,011\,,\,100\,,\,101\,,\,110\,,\,111\,\cdots$$,

| **Nota**<br>        Em muitas situações o isomorfismo entre $$\,\mathbb{N}\,$$ e  $$\,\{0,1\}^\ast\,$$ está presente e por isso qualquer definição que envolva um destes domínios gera uma definição análoga envolvendo o outro domínio. <br>        <br>        Por isso no que se segue  usamos  $$\,\mathbf{2}\,$$ como abreviatura de qualquer domínio isomórfico com $$\,\{0,1\}\,$$ e usamos $$\,\varpi\,$$ para representar qualquer domínio contável isomórfico com $$\,\{0,1\}\,$$. | [^2]

A cardinalidade de domínios  cujos elementos são sequência de bits ou números naturais  permite uma classificação desses domínios. Por exemplo

    - **domínios finitos** têm como exemplo paradigmático o domínio  $$\,\mathcal{B}^n\,\equiv\,\{0,1\}^n\,$$ das *palavras* (“words”) ou *vetores* (“bit-vectors”) com exatamente $$\,n\,$$ componentes. São também exemplos de domínios finitos os domínios da forma
                                           $$[\,t\,]\;\equiv\;\{\,i\in \mathbb{N}\,|\,i < t\}$$
                    
    - **domínios contáveis** são domínios isomórficos com um subconjunto dos números naturais; i.e. domínios $$D$$ para os quais existe uma função injetiva $$\,\mathsf{inx}\,\colon\, D\to\mathbb{N}\,$$.
    - **domínios de Cantor** são classes cujos elementos são domínios contáveis.
| Na terminologia da computabilidade, <br><br>    - **objectos** são elementos de domínios contáveis, ****<br>    - **conjuntos** identificam-se com coleções de números naturais e são elementos dos domínios de Cantor<br>    - **classes** são **** coleções de conjuntos ou coleções de classes |

O paradigma de um domínio de Cantor é a classe  $$\,\{0,1\}^\infty\,$$ (ou $$\,\mathbf{2}^\infty\,$$) de todas as sequências infinitas de bits (também designadas por *streams)*

                                                       $$\,\{w_n\}_{n\in\mathbb{N}}$$ 
                                

As  *streams* $$\,w\in\{0,1\}^\infty\,$$  podem-se identificar ainda com 

                                         
    - Funções       $$\quad w \,\colon\, \varpi\,\to\, \mathbf{2}\quad$$ 
        O domínio de tais funções representa-se  por  $$\;\mathbf{2}^{\mathbb{N}}\quad\text{ou}\quad\mathbf{2}^{\varpi}$$. [^3]
        
    - Conjuntos$$\qquad\overline{w} \,\equiv\ \{n \in \mathbb{N}\,|\, w_n=1\}\quad$$.
        Genericamente  tem-se  conjuntos $$\quad\overline{w}\,\equiv\,\{x\in \omega\,|\, w_{\mathsf{inx}(x)}= 1\}$$ .
        
    - séries infinitas
                                                            $$\quad 0\cdot{w}\;\equiv\;\;\sum_{n \in \overline{w}}\; 2^{-n-1}$$  
    
    - números reais vistos como limites de sequências crescentes e limitadas de números racionais da forma $$\{2^{-n}\}$$. [^4]


## Computações 

No modelo de computação que se  segue considera-se que $$\mathbb{N}$$ (ou $$\{0,1\}^\ast\,$$) tem a ordem dos inteiros e está equipado com um conjunto de **operações primitivas:** 

        1. as constantes $$0,1$$,  
        2. relações binárias $$<\,,\,\neq\,,\,\cdots$$  
        3. os operadores binários soma $$+$$ e  concatenação de strings $$\,x\,y\,$$ ;  
            o par   $$\, (x,y)$$  é equivalente à concatenação  $$0^{|x|}\,1\,x\,y$$.
        4. o operador ternário $$\mathsf{ite}$$ (*if-then-else).* 
        

A concatenação $$\,x\,y\,$$pode também ser representada   com um operador específico:  $$\,x\|y$$.


# Funções Booleanas

A título de exemplo vamos considerar os problemas paradigmáticos das funções booleanas representadas como polinómios booleanos ou *polinómios de* [*Zhegalkin*](https://en.wikipedia.org/wiki/Zhegalkin_polynomial)*.*
Estes problemas têm variantes que ocorrem também em outras estruturas: nomeadamente nas fórmulas proposicionais e nas relações lineares inteiras.

Uma função booleana total  $$\,f\,\colon\, \{0,1\}^n \to \{0,1\}\,$$  é completamente determinada por um polinómio booleano a $$\,n\,$$ variáveis e de grau menor ou igual a $$\,n\,$$.

Todo o polinómio é definido por operações de soma e multiplicação numa estrutura algébrica apropriada (um *corpo* ou um *anel*) munido de somas e multiplicações.
Neste caso  a soma $$+$$ é  a operação **xor** de bits ****e a multiplicação  é o **and** de bits. O corpo assim definido representa-se  por $$\;\mathbb{F}_2\;$$ (*corpo finito com 2 elementos*).

**Exemplo 1**
Exemplos de polinómios com 4 variáveis serão
         $$1 + x_0\, x_2 + x_1\, x_3\quad$$, $$\quad x_0\, x_1 + x_2+ x_1\, x_2\, x_3\quad$$,$$\quad x_0 + x_1 + x_2 + x_3$$      

----------

Um polinómio $$\,f(x_0,\cdots,x_{n-1})\,$$ que verifica  $$\,f^2\,=\,f\,$$  diz-se **booleano**. 
$$f$$ é binário quando  $$f+f = 0$$.

As funções booleanas são sempre descritas por polinómios booleanos e binários. [^5]

Um polinómio diferente de zero que usa apenas multiplicações designa-se por ***monómio***. 
Cada monómio escreve-se como

                                         $$\,x_0^{e_0}\times x_1^{e_1}\times\cdots\times x^{e_{n-1}}_{n-1}$$

e, por isso,  é completamente determinado pelo vetor dos seus expoentes

                                          $$\,(e_0,e_1,\cdots,e_{n-1})$$

Nos polinómios booleanos os expoentes são sempre $$0$$ ou $$1$$ uma vez que $$\,x_i^2 = x_i\,$$, para todo $$i$$.
Por isso cada monómio é completamente determinada por um vetor de $$n$$ bits.

**Exemplo 2**
Nos monómios  com $$4$$ variáveis tem-se

    -  $$x_0\,x_2\,x_3\,=\,x_0^1\,x_1^0\,x_2^1\,x_3^1$$                              é representado pela palavra $$\,\mathtt{1011}$$
    -  $$x_1\,x_2\quad\,=\,x_0^0\,x_1^1\,x_2^1\,x_3^0$$                               é representado pela palavra $$\mathtt{0110}$$.
    -   $$1\qquad\;=\; x_0^0\,x_1^0\,x_2^0\,x_3^0\quad$$                           é representado pela palavra  $$\mathtt{0 0 0 0}$$                


----------

      
Um polinómio $$\,f(x_1,\cdots,x_n)\;$$ é uma soma de monómios e é completamente determinado pelo conjunto dos vetores de expoentes.  Por isso um polinómio booleano de **grau** $$\,n\,$$ é completamente descrito por um conjunto de palavras de bits de tamanho $$\,n\,$$(i.e. um subconjunto de $$\,\mathcal{B}^n\,$$) que se designa como o *espectro de expoentes*  de $$\,f\,$$, frequentemente representado por $$\;\Sigma_f\;$$.

----------
### Exemplo 3 [^6]

Os três polinómios no exemplo 1 acima são descritos pelos seguintes conjuntos de “strings”
          $$\{\,\mathtt{0 0 0 0}\,,\,\mathtt{1 0 1 0}\,,\,\mathtt{0 1 0 1}\}\quad$$,  $$\quad\{\mathtt{1 1 0 0}\,,\,\mathtt{0 0 1 0}\,,\,\mathtt{0 1 1 1}\}\quad$$,$$\quad\{\mathtt{1 0 0 0}\,,\,\mathtt{0 1 0 0}\,,\,\mathtt{0 0 1 0}\,,\,\mathtt{0 0 0 1}\}$$

| Note-se que com a soma **xor**  verifica-se $$\,x + x = 0\,$$ para todo $$x$$; por isso na construção do polinómio, dois monómios iguais anulam-se mútuamente. |

----------

Em alternativa um polinómio booleado  $$\,f(x_1,\cdots,x_n)\;$$ pode ser descrito pelo conjunto de pontos  $$\;z\in \mathcal{B}_n\;$$ onde toma o valor $$\;1\;$$; isto define um  conjunto

                                        $$\mathcal{S}_f\;\equiv\;\{\,z\in\mathcal{B}_n\,|\,f(z)\,=\,1\}$$$$$$

designado como *suporte*  do polinómio $$\,f\,$$


| Se fixarmos um qualquer sub-conjunto $$\,S\subseteq \mathcal{B}_n\,$$  pode-se definir uma função booleana  $$\,f_S\,$$ como<br>                                           $$f_S(x_1,\cdots,x_n)\;\equiv\;\left\{\begin{array}{lcl} 1 &\text{se}& (x_1,\cdots,x_n)\in S \\ 0 &&\text{em caso contrário}\end{array}\right.$$<br>Porque toda a função booleana é descrita por um polinómio booleano, o suporte de $$\,f_S\,$$ coincide precisamente com $$\,S\,$$. |

No que se segue dada  uma linguagem (conjunto de strings)  $$\,\mathcal{L} \subseteq \{0,1\}^n\,$$ como descrição de um polinómio booleano $$\,f\,$$  com $$n$$ variáveis , quer como suporte ou como espectro, representamos por $$\,|\mathcal{L}|\,$$ a cardinalidade desse conjunto. Se $$\,\mathcal{L}\,$$ for o espectro de $$\,f\,$$ essa cardinalidade é designada por **tamanho** de $$\,f\,$$.

Dado que o mesmo polinómio booleano $$\,f(x_1,\cdots,x_n)\,$$ pode ser igualmente representado por dois sub-conjuntos distintos de $$\,\{0,1\}^n\,$$, o espectro de expoentes $$\,\Sigma_f\,$$ e o suporte $$\,\mathcal{S}_f\,$$, deve existir um algoritmo que converta uma representação na outra. Este algoritmo é um dos define um problemas essenciais deste curso: a sua construção designa-se por *problema da satisfação* (ou, simplesmente, **SAT**).

Essencialmente o algoritmo SAT nos polinómios booleanos implementa uma função invertível que mapeia sub-conjuntos de $$\,\mathcal{B}_n\;$$ em sub-conjuntos de $$\,\mathcal{B}_n\,$$ tal que , para todo $$\,f\,$$

                            $$\mathsf{SAT}(\Sigma_f)\,\equiv\,\mathcal{S}_f\quad$$e ainda $$\quad\mathsf{SAT}^{-1}(\mathcal{S}_f)\,\equiv\,\Sigma_f$$ [^7]
| Uma propriedade de $$\,\mathsf{SAT}\,$$ que é específica dos polinómios booleanos é o facto da função $$\,\mathsf{SAT}\,$$ coincidir com a sua própria inversa (i.e. é involutiva).  <br><br>Por esse motivo faz sentido definir a noção de **função dual** de uma função booleana $$\,f\,$$ do seguinte modo<br><br>**Definição:**  o *dual* de $$\,f\,$$ é a função $$\,\bar{f}\,$$ cujo espectro de expoentes coincide com o suporte de $$\,f\,$$ e, equivalentemente, o suporte de $$\,\bar{f}\,$$ coincide com o espectro de $$\,f\,$$. |

----------

**Exemplo 4**
É interessante comparar a cardinalidade do espectro e do suporte em alguns casos de funções de ordem $$n$$:


1. A função booleana constante $$\,f=1\,$$ tem um único monómio; de facto $$\Sigma_f\equiv \{0^n\}\,$$ ; assim todo $$x\in \{0,1\}^n\,$$ satisfaz $$\;f(x)=1\;$$; por isso o suporte é dado por  $$\,\mathcal{S}_f\equiv \{0,1\}^n$$ [^8] 
    Neste caso temos uma função que  é descrita por um conjunto singular enquanto que o seu suporte é a linguagem máxima de ordem $$n$$.
    
2. A *função de Kronecker*  define-se por $$\,\delta(x)=1 \;\text{sse}\;x = 0\,$$.   O seu suporte é o conjunto singular $$\,\mathcal{S}_f \equiv\{0^n\}\,$$.

     Esta função pode-se escrever também como
                                   $$\delta(x_1,\cdots,x_n)\,=\,(1+x_1)\,(1+x_2)\,\cdots\,(1+x_n)\,$$
     que, por indução em $$n$$,  se verifica que  contém todos os monómios de ordem $$n$$. 
     Portanto o espectro de $$\,\delta\,$$ é a linguagem máxima de ordem $$n$$.
     
     Pode-se afirmar, portanto, que a função de Kronecker é dual da função constante $$\,f(x_1,\cdots,x_n)\,=1\,$$


----------

Um segundo problema, associado a uma função booleana $$\,f\,$$ determinada por um espectro $$\,\Sigma_f\,$$, é o *problema da decisão ou (valoração)*  tipicamente designado por $$\,\mathsf{EVAL}\,$$. Essencialmente $$\,\mathsf{EVAL}\,$$ é um algoritmo que toma como argumentos uma função $$\,f\,$$ descrita pelo seu espectro $$\,\Sigma_f\,$$ e  um ponto $$\,z\in\{0,1\}^n\,$$  $$\,$$e determina se $$\,z\in\,\mathcal{S}_f\,$$.

Vamos esboçar algoritmos para resolver estes dois problemas para uma função $$\,f\,$$ descrita por um espectro $$\,\Sigma_f\,$$

    - **valoração** : 
    > dado um vetor $$\,x\in \{0,1\}^n\,$$ calcular o valor de $$\,f(x)\,$$; equivalente a decidir $$\,x\in\mathcal{S}_f$$
    - **satisfação** ou **SAT**: 
    > determinar se existe algum vetor $$\,z\in \{0,1\}^n\,$$ que “valide”$$\,f\,$$; equivalente a decidir $$\,\mathsf{S}_f\neq\emptyset$$
                                     $$\,\exists\,z\in\{0,1\}^n\,\centerdot\,f(z)=1\,$$.

O **algoritmo de valoração** percorre as $$n$$ componentes de $$\,x\,$$ e, para cada uma percorre todos os elementos de $$\,\mathcal{L}$$. É um exemplo paradigmático de algoritmo determinístico.

$$\mathsf{EVAL}(n,\mathcal{L},x)\;\equiv$$

1. Testa o tipo dos argumentos: $$\,n>0\,\land\,|x|=n\,\land\, \mathcal{L}\subseteq \{0,1\}^n$$. Se falhar devolve $$0$$.
2. Para $$\,i=0,1,\cdots,n-1$$
    Se $$\,x_i=0\,$$ remover de $$\,\mathcal{L}$$ todos os expoentes  $$\,e\in \mathcal{L}\,$$ tais que  $$e_i=1$$         
3. Se  no final  $$|\mathcal{L}|\,$$ é par  o resultado  é $$0$$ ; se  é ímpar  o resultado  será $$1$$. [^9]

Os monómios da função booleana que têm o valor $$0$$ após as suas variáveis serem substituidas pelos valores $$\,x_i\,$$ são aqueles onde pelo menos um desses $$x_i$$ é zero.
No final do passo 2. foram eliminados de $$\,\mathcal{L}\,$$ todos os monómios onde uma das suas variáveis tem o valor $$0$$. Restam só os monómios que têm a valoração $$\,1\,$$; a soma final de todos estes $$1$$’s será $$\,0\,$$ se o número desses monómios for  par e será $$1$$ se for ímpar.

O algoritmo limita-se a comparar vetores de bits e verificar o valor de componentes individuais de vetores; não executa qualquer operação de soma ou multiplicação.

A sua complexidade computacional  depende crucialmente do número de monómios em $$\,f\,$$: isto é, a cardinalidade de $$\mathcal{L}$$.  No pior caso, o número de monómios é exponencial com $$n$$ :  $$\,|f|\,= O(2^n)\,$$ e a complexidade será exponencial com $$n$$.

Porém, muitas vezes o número de monómios é polinomialmente limitado com a dimensão $$n$$; nesse caso já a complexidade deste algoritmo é polinomial.


----------

 
 
O **algoritmo de satisfação** é mais complexo: mesmo quando o número de monómios é polinomialmente limitado, os melhores algoritmos de SAT têm complexidade exponencial no pior caso. Isto não significa que, no caso médio, não existam algoritmos viáveis. [^10]

A computação $$\,\mathsf{SAT}(n,f)\,$$ produz $$\,\bot\,$$ se $$\,f\,$$ não é satisfazível e produz não-deterministicamente algum $$\,x\,$$ tal que $$\,f(x)=1\,$$ quando for satisfazível.

Um polinómio $$f$$ em $$\,n\,$$ variáveis pode ser decomposto  numa soma

                                       $$f \;=\; x_0\,g + h\,$$

em que $$x_0$$ é a primeira variável e $$\,g,h\,$$ são polinómios em $$n-1$$ variáveis que não contém $$x_0$$. 

Seja $$\,\upsilon\equiv\,(x_1,\cdots,x_{n-1})\,$$  o vetor das restantes variáveis $$\,x_i\,$$.

Somando $$\,x_0\,h\,$$ duas vezes a decomposição passa a ser

                                     $$f\;=\,x_0\,(g+h) + (1+x_0)\,h$$

Isto é
                                                     $$f(x_0\,\upsilon) \,=\,\left\{\begin{array}{rcl} (g+h)(\upsilon)&\;\text{se}\;& x_0=1 \\ h(\upsilon)&\;\text{se}\;&x_0=0\end{array}\right.$$
Agora, se $$\,y\in\{0,1\}^{n-1}\,$$ é uma solução de SAT para $$\,(g+h)\,$$ então $$\,\langle 1,y\rangle\,$$ é uma solução do SAT para $$f\,$$; ao invés,  se $$\,y\,$$ é uma solução do SAT para $$\,h\,$$, então $$\,\langle 0,y\rangle\,$$ é uma solução do SAT para $$f\,$$.

Esta decomposição é a base de todos os algoritmos de SAT; o algoritmo é um exemplo paradigmático de algoritmo não determinístico que se define recursivamente

$$\mathsf{SAT}(n,f)\;\equiv$$

1. Se $$\,n=0\,$$ e $$\,f=0\,$$ devolve $$\bot$$ ; se $$\,n=0\,$$e $$f=1$$ devolve a string vazia $$\,\varepsilon\,$$.
2. Se $$n>0\,$$ obtém de $$f$$ os polinómios $$(g+h)$$ e $$h$$ , de grau $$n-1$$,  como referido atrás. [^11]
3. Calcula $$y \gets \mathsf{SAT}(n-1,g+h)\,$$ e  $$\,z\gets \mathsf{SAT}(n-1,h)\,$$.
4. Se $$\,y = \bot\,$$ e $$\,z = \bot\,$$ devolve $$\,\bot\,$$
5. Se $$\,y\neq \bot\,$$então a string  $$\, 1\,y\,$$ é resultado possível; se $$\,z\neq \bot\,$$ então  $$\, 0\,z\,$$ é resultado possível. Escolhe não-deterministicamente um dos resultados possíveis e devolve-o.


| **Nota**<br>Se $$\,f\,$$ é descrito por um conjunto de palavras de $$n$$ bits, então dividindo $$f$$ em palavras cujo $$0$$-ésimo bit  é $$1$$ ou $$0$$ constrói-se<br>                                             $$g \,=\,\{\upsilon \,|\, \mathtt{1}\,\upsilon\in f\}\quad$$e  $$\quad h = \{\upsilon \,|\,\mathtt{0}\,\upsilon \in f\}$$<br>Para calcular a descrição de $$\,(g+h)\,$$,   faz-se a construção   $$\, g\setminus h \,\cup\,h\setminus g$$.  Isto é, faz-se a união de $$\,g\,$$e $$\,h\,$$como multiconjuntos e remove-se os pares de elementos iguais. |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
|                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |


Neste algoritmo existem $$n$$ níveis de recursividade (um por variável) e, como a recursividade é dupla, a complexidade no pior caso será $$\,O(2^n)\,$$.

A computação $$\,\mathsf{SAT}(n,f)\,$$ é não determinístico mas tem não-determinismo finito; de facto o número de resultados possíveis está limitado a $$\,2^n\,$$: em cada nível de recursividade, uma execução particular do algoritmo tem um número “escolhas”  $$\leq 2$$  (passo 5).

Como qualquer algoritmo com não-determinismo finito, é sempre possível construir um algoritmo determinístico  $$\,\mathsf{SAT}^\ast\,$$ tal que $$\,\mathsf{SAT}^\ast(n,f)\,$$  devolve, como resultado, o conjunto todos os resultados possíveis de $$\,\mathsf{SAT}(n,f)\,$$.

$$\mathsf{SAT}^\ast(n,f)\;\equiv$$

1. Se $$\,n=0\,$$ e $$\,f=0\,$$ devolve o conjunto vazio $$\,\{\ \}\,$$ ; se $$\,n=0\,$$e $$f=1$$ devolve $$\,\{\varepsilon\}$$.
2. Se $$n>0\,$$ decompõe $$f$$ e obtém os polinómios $$(g+h)$$ e $$h$$ de grau $$n-1$$ como referido anteriormente.
3. Calcula $$y \gets \mathsf{SAT}^\ast(n-1,g+h)\,$$ e  $$\,z\gets \mathsf{SAT}^\ast(n-1,h)\,$$.
4. Calcula $$\,y' \gets  \{1\,a\,|\,a\in y\}\,$$ e $$\,$$$$\,z' \gets \{0\,b\,|\,b \in z\}$$
5. Devolve $$\,y'\,\cup\,z'$$


# Circuitos Booleanos e Aritméticos

Circuitos são um modelo importante para os problemas que vamos encontrar ao longo deste curso. 

A função principal de um circuito é a descrição de uma computação funcionalmente complexa através de **operações elementares** numa determinada álgebra.  Por isso, uma parte essencial da descrição do circuito é a escolha do domínio onde se vai realizar a computação e os operadores básicos desse domínio.

Outra componente do circuito é a definição da sua **topologia**; isto é, a forma como as operações básicas se combinam para construir a computação principal.

É possível descrever a topologia de várias formas mas a mais simples é através de **diagramas de operações (“gates”) e conexões (“wires”).**

## Diagramas e Grafos


| Genericamente um **diagrama** é um bi-grafo orientado, acíclico e com pelo menos uma raíz.<br><br>Um bi-grafo orientado é um grafo onde os nodos estão agrupados em dois conjuntos $$\,W\,,\,V\,$$ disjuntos e onde cada ramo tem origem em um nodo de um dos conjuntos e destino num nodo do outro conjunto.<br><br><br>![](https://paper-attachments.dropbox.com/s_C4345B51B4C2741A4C82C3A3DF4848E8816BC4CF429E8B7BF841076C5C08954D_1601237523115_bi-grafo0.png)<br><br><br>Num diagrama os nodos que não são destino de qualquer ramo designam-se por **sources** e os nodos que não são origem de qualquer ramo designam-se por **sinks**. Uma **raíz** do diagrama $$\mathcal{D}\,$$ é um “sink” $$\,r\,$$ tal que, para qualquer “source” $$\,s\,$$ existe um caminho com origem em $$\,s\,$$ e destino em $$r$$. |


Num circuito a sua **topologia** está organizada num diagrama onde os nodos estão agrupados em dois conjuntos,  **gates** e **wires,** e onde  todos os “sinks” são “wires”. As raízes do circuito designam-se por **outputs** e os “wires” que são  “sources”  do circuito designam-se por **inputs**.


![Um circuito $$\\,4\\times 2$$](https://paper-attachments.dropbox.com/s_C4345B51B4C2741A4C82C3A3DF4848E8816BC4CF429E8B7BF841076C5C08954D_1601241707821_diagram1.png)



O diagrama acima representa um circuito com 6 operadores (três somas, duas multiplicações e uma constante) e 10 conexões. [^12] 
Destas conexões, duas são  “outputs do circuito”,  quatro são  “inputs do circuito” e quatro são conexões intermédias ligando “outputs” a “inputs” de operadores. 
Nestes diagramas não existem ciclos: a informação flui sempre dos inputs para os outputs.

Genericamente, um diagrama representa apenas a *topologia do circuito;* isto é, o arranjo das “gates” e de “wires” a que estão ligados. Para completar a definição do circuito é necessária também uma descrição algébrica como veremos em seguida.

O diagrama anterior ilustra como, cada “gate” tem vários “wires” de onde flui informação (os “inputs”) e um só “wire” para onde flui informação (o seu “output”). A informação flui, sempre, na forma de elementos do domínio algébrico do circuito.

Em cada wire, a informação pode fluir  de uma só origem: o exterior do circuito ou uma só “gate”.
Analogamente, cada “wire” envia informação para o exterior do circuito ou então para uma ou mais “gates”.



O bi-grafo que descreve o diagrama anterior é representado em seguida. Note-se os dois tipos de nodos, “gates” e “wires”, que aqui são representados por símbolos distintos.


![](https://paper-attachments.dropbox.com/s_C4345B51B4C2741A4C82C3A3DF4848E8816BC4CF429E8B7BF841076C5C08954D_1601240556945_bi-grafo1.png)




## Descrição algébrica

A descrição algébrica do circuito parte de uma álgebra (um domínio e um conjunto de operadores) e associa a cada “wire” uma variável que toma valores no domínio do circuito e a cada “gate” um operador da álgebra. A descrição é formada por um conjunto de equações, uma por “gate”, da forma
                                             $$\textit{output}\,=\,\textit{operador}(\textit{input}_1,\cdots,\textit{input}_\ell)$$
Em que $$\textit{operador}\,$$ é o operador da “gate” e $$\,\textit{output}\,$$e os $$\,\textit{input}_i\,$$ denotam as variáveis associadas, respetivamente, ao “output” e aos “inputs” da “gate”.

No exemplo anterior associámos multiplicações às “gates” $$g_0$$ e $$g_1$$, somas às “gates” $$\,g_2,g_3\;\text{e}\;g_4$$e uma constante $$\,c\,$$ à “gate” $$\,g_5\,$$. As relações algébricas definidas são, neste caso, 
$$y_0 = w_0\times w_1\;,\quad y_1=w_1\times w_2\;,\quad w_0=x_0+x_1\;,\quad w_1 = x_1+x_2 \;,\quad w_2 = x_3 + w_3 \;,\quad w_3 = c$$
Como no diagrama e no bi-grafo não existem ciclos, e a informação flui sempre dos “inputs” para os “outputs” , é sempre possível manipular as relações eliminando todas as variáveis intermédias.
Neste exemplo teríamos


                          $$y_0\,=\,(x_0+x_1)\times (x_1+x_2) \quad,\quad y_1\,=\,(x_1 + x_2)\times (x_3+c)$$
                        

Após  simplificação, a descrição tem uma equação por cada variável de “output” , o lado esquerdo da equação, e no lado direito tem uma expressão  exclusivamente formada por operadores das “gates” e variáveis de “input”. [^13]

Num circuito genérico de dimensão $$\,n\times m\,$$, em que as variáveis de “input” são $$\,x_0,\cdots,x_{n-1}\,$$e as variáveis de “output” são $$\,y_0,\cdots,y_{m-1}\,$$, a descrição é definida por um sistema de equações

                           $$\,y_i\,=\,f_i(x_0,\cdots,x_{n-1})\qquad\text{para}\quad i=0,\cdots,m-1$$

sendo$$\,f_i\,$$ são expressões compostas pelos operadores das “gates” e pela variáveis dos “wires”. 




## Tipos de Circuitos

Essencialmente descrevemos um processo que, a partir da topologia do circuito $$\,n\times m\,$$  sobre o domínio $$\,X\,$$ e dos operadores elementares associados, permite construir uma função computável $$\,f\,\colon\,X^n \to X^m\,$$ .

O processo inverso designa-se por **síntese** do circuito: partindo de uma função computável do tipo $$\,f\;\colon\,X^n\to X^m\,$$pretende-se construir a descrição topológica  e a descrição algébrica que permitem definir essa função.

Obviamente podem existir vários circuitos $$\,\mathcal{C}\,$$ que construam a mesma função. Parece intuitivo afirmar que, se a descrição algébrica é simples, então a descrição topológica será complexa; e vice-versa. Por isso a síntese está associada a uma qualquer forma de optimização: por exemplo, minimizando o número de “gates”.

Existem algumas formas frequentes de circuitos:


    - **circuitos booleanos**
        O domínio é formado pelos valores lógicos $$\,X\equiv\,\{0,1\}\,$$ que também determinam as constantes. Os operadores binários elementares são as conectivas $$\,\mathbf{and}\,,\,\mathbf{or}\,$$e $$\,\mathbf{xor}\,$$, representadas por $$\,\land\,,\,\lor\,,\,\oplus\,$$.
        Quando o número de “outputs” é $$1\,$$, o circuito booleano é completamente determinado por uma única fórmula proposicional. [^14]
        
    - **circuitos booleanos vetoriais**
        A informação esta organizada em vetores de bits de um tamanho $$\ell$$ fixo. Assim o domínio é $$\,X\,\equiv\,\{0,1\}^\ell\,$$ e cada elemento desse domínio define uma constante. Os operadores binários são $$\,\land\,,\,\lor\;\text{e}\,\oplus\,$$executadas posição a posição. Cada posição $$\,0\leq i<n\,$$, define um operador unário  que seleciona, em cada $$\,x\in X\,$$, a sua componente $$x_i$$ . [^15]


    - **circuitos aritméticos** 
        A informação está organizada em inteiros positivos representáveis com $$\,\ell\,$$ bits. Formalmente o domínio é $$\,\mathbb{Z}_N \,\equiv\,\{k\in\mathbb{Z}\,|\, 0\leq k < N\}\,$$, sendo $$\,N\equiv 2^\ell$$. [^16]
        Neste domínio define-se a estrutura algébrica de um anel com soma e multiplicação modular:  $$\,x + y \bmod N\,$$ e  $$\,x\times y\bmod N\,$$. 
        Associando inteiros à sua descrição binárias estão ainda disponíveis todas as operações elementares nos circuitos booleanos vetoriais: $$\,\land\,,\lor\,,\,\oplus\,$$ e seleção de componente.
        
## Descrição de circuitos e suas complexidades 

O *tamanho de um circuito*  $$\,\mathcal{C}\,$$, representado por $$\,|\mathcal{C}|\,$$, é o seu número de “gates”.  Nesta secção vamos analisar alguns dos principais problemas definíveis através de circuitos, analisar a sua complexidade computacional e relacioná-la com o tamanho do circuito.

        

A maioria destes problemas podem  ser estudados no contexto simplificado dos circuitos booleanos com um único “output”.  Nesse caso a dimensão do circuito coincide com o número dos seus “input wires”.

Em primeiro lugar um circuito é uma entidade finita composto por um número finito de conexões e gates. Por isso, pode ser descrita, numa linguagem apropriada, por uma ‘string’ de bits.

A descrição algébrica de um circuito  permite definir recursivamente uma função que calcula os valores dos “outputs” do circuito através de uma ordenação das “gates” designada por **ordenação tipológica**. [^17]


1. Ordenamos todas as “gates” $$\,g_i\,$$ do circuito com um índice $$\,i\,$$ de tal forma que todos os os “wires” que são inputs de $$\,g_i\,$$ têm indices distintos e inferiores a $$\,i\,$$. O “wire” output de $$g_i\,$$ é $$\,w_i\,$$ identificado pelo mesmo símbolo $$\,i\,$$
2. As primeiras $$\,n\,$$ “gates” são “inputs” do circuito; por isso valcula-se
                                $$\,w_i\,\gets\,x_i\,$$      para todo   $$\,0\leq i < n$$
3. As restantes $$\,m\,$$ gates $$\,g_i\,$$     com   $$\;n \leq i < m + n\,$$ são tuplos [^18] 
                                 $$g_i \;=\; \langle \mathsf{op}_i\,,\,*args_i \rangle$$
    em que $$\,\mathsf{op}_i\,$$ é o identificador do operador que interpreta algebricamente essa “gate” e $$\,*args_i\,$$ é a lista dos índices das wires que são inputs dessa “gate”.
    Portanto o circuito introduz uma computação singular (uma por “gate”) dada por [^19]
                           $$w_i \,\gets\, f_{\mathsf{op}_i}(\{w_a \,|\,a \in args_i\})$$     para $$\quad i=n\,..\,m-1$$

Assim o circuito é completamente descrito pela sua ordenação tipológica

                                     $$\mathcal{C}\;=\;\{\langle \mathsf{op}_i\,,\,*args_i \rangle \}_{n\leq i <m}$$
            

O algoritmo $$\,\mathsf{EVAL}(\mathcal{C}, x)\;$$ calcula o “output”  $$\,w_{m-1}\,$$   percorrendo todas as “gates” do circuito de forma ordenada

                $$\mathsf{for}\quad i < n$$
                $$\quad w_i \gets x_i$$
                $$\mathsf{for}\quad n \leq i < m$$
                    $$w_i \,\gets\, f_{\mathsf{op}_i}(\{w_a \,|\,a \in args_i\})$$


Por outro lado um circuito identifica outras entidades também descritas por uma string finita. Nomeadamente


1. *Linguagem de suporte*
    O circuito $$\,\mathcal{C}\,$$ determina  um conjunto de ‘strings’
                                          $$\mathcal{L}_\mathcal{C}\;\equiv\;\{\,x\;|\; \mathsf{EVAL}(\mathcal{C},x)\,=\,1\,\}$$
    Os elementos de $$\,\mathcal{L}_\mathcal{C}\,$$ dizem-se **aceites** pelo circuito $$\,\mathcal{C}\,$$ e $$\,\mathcal{L}\,$$ designa-se por  *linguagem de suporte* de $$\,\mathcal{C}\,$$ [^20]
    A linguagem $$\,\mathcal{L}_\mathcal{C}\,$$ é de ordem $$\,n\,$$; isto é todos os seus elementos têm comprimento $$\,n\,$$. É também uma entidade finita e, por isso, também pode ser descrita por uma string de bits.
    
2. *Função booleana*
    Como vimos anteriormente, um circuito booleano $$\,\mathcal{C}\,$$ de dimensão $$\,n\,$$ com um só “output” implementa uma *função booleana* 
                                                    $$\,f_\mathcal{C}(x_1,\cdots,x_n)\,$$
    com exatamente $$\,n\,$$ variáveis. 
    Recorde-se que $$\,f_{C}\,$$, como toda a função booleana, é descrita pelo espectro de expoentes: i.e.   pelo conjunto de vetores vetor $$\,e\in \{0,1\}^n\,$$dos expoentes a $$\,n\,$$ variáveis tais que $$\,x^e\,$$ é um monómio dessa função. [^21]
    Assim,$$\,f_\mathcal{C}\,$$ identifica-se como um subconjunto de $$\,\{0,1\}^n\,$$; isto é, $$\,f_\mathcal{C}\,$$ é também uma linguagem de ordem $$\,n\,$$ e, portanto, pode ser descrita por uma string finita.


| É importante frisar que o circuito, a função que ele implementa e a linguagem de suporte são entidades distintas. A mesma função pode ser implementada por circuitos diferentes e, igualmente, uma linguagem de ordem $$\,n\,$$ é suporte de circuitos distintos. <br><br>No entanto para cada função booleana $$\,f\,$$ de ordem $$\,n\,$$ existe uma única linguagem $$\,\mathcal{S}_f\,$$formada por todos os $$\,x\in\{0,1\}^n\,$$ que satisfazem $$f$$. Essa linguagem é determinada, a partir de $$\,f\,$$, pelo algoritmo $$\,\mathsf{SAT}^\ast\,$$ que descrevemos anteriormente. |

## Comments
[^1]: mas outras podem ser utilizadas. *(Resolved 2026-11-28T23:14:51.580Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:10:48.490Z): [Revisão] (1) |n| ≡ ⌈log₂ n⌉ falha para potências de 2 e n ≤ 1 (⌈log₂ 4⌉ = 2, mas 4 precisa de 3 bits). Com a enumeração lexicográfica definida aqui, a string que codifica n tem comprimento ⌊log₂(n+1)⌋. (2) Ordem dos bits: para obter ε,0,1,00,01,… com Σ xᵢ2ⁱ, x₀ tem de ser o bit mais à direita, mas nos monómios (x₀x₂x₃ ↔ 1011) x₀ é o bit mais à esquerda. Com essa convenção: 2^|x| − 1 + Σ xᵢ 2^(|x|−1−i). (3) Gralhas próximas: "problema" → "problemas"; "com se indica sem seguida" → "como se indica em seguida".
[^2]: (no context) *(Resolved 2026-11-28T23:17:18.014Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:11:47.700Z): [Revisão] ϖ deve representar domínios isomórficos com {0,1}* (ou ℕ), não com {0,1}. "Ordinal dos contáveis" é impreciso: é o primeiro ordinal infinito ω. Mais à frente usa-se ω em vez de ϖ — uniformizar. Redação: "Em muitas situações … está sempre presente" é contraditório.
[^3]: representa-se  por *(Resolved 2026-11-28T23:18:49.147Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:11:17.395Z): [Revisão] 2^ℕ não é um ordinal: com exponenciação de ordinais, 2^ω = ω (contável). Aqui trata-se do conjunto das funções ℕ → 2 (ou da sua cardinalidade).
[^4]: números racionais da forma *(Resolved 2026-11-28T23:20:21.271Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:11:19.773Z): [Revisão] Devem ser racionais diádicos k/2ⁿ, e não apenas {2⁻ⁿ}.
[^5]: As funções booleanas são sempre descritas por polinómios booleanos e binários.
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:11:21.526Z): [Revisão] Em 𝔽₂, f+f = 0 vale sempre; f² = f só vale no quociente por xᵢ² = xᵢ. As definições de "booleano" e "binário" precisam de dizer em que anel se trabalha (ex.: ℤ[x]), senão são redundantes. Nota: os índices variam entre x₀…xₙ₋₁ e x₁…xₙ ao longo do capítulo — escolher uma convenção.
[^6]: (no context)
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:11:23.241Z): [Revisão] "Exemplo 3" está em negrito e não como título (###), por isso não aparece no índice. Nesta zona: "polinómio booleano de grau n" → "em n variáveis"; "booleado" → "booleano"; "mútuamente" → "mutuamente"; "monómio … determinada" → "determinado".
[^7]: $$\mathsf{SAT}(\Sigma_f)\,\equiv\,\mathcal{S}_f\quad$$e ainda $$\quad\mathsf{SAT}^{-1}(\mathcal{S}_f)\,\equiv\,\Sigma_f$$
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:11:14.452Z): [Revisão — importante] "SAT" designa aqui três coisas diferentes: (a) a conversão Σ_f ↦ S_f (na verdade a transformada de Möbius/ANF, que é de facto involutiva); (b) o problema de decisão S_f ≠ ∅; (c) o algoritmo não determinístico que devolve uma solução (e SAT*, que devolve todas). Sugestão: dar outro nome à conversão (ex.: M) e avisar que "dual" aqui não tem o sentido habitual f*(x) = ¬f(¬x). A frase anterior "Este algoritmo é um dos define um problemas essenciais" deve ser "Este algoritmo define um dos problemas essenciais".
[^8]: 1. A função booleana constante $$\,f=1\,$$ tem um único monómio; de facto $$\Sigma_f\equiv \{0^n\}\,$$ ; assim todo $$x\in \{0,1\}^n\,$$ satisfaz $$\;f(x)=1\;$$; por isso o suporte é dado por  $$\,\mathcal{S}_f\equiv \{0,1\}^n$$ *(Resolved 2026-11-28T23:24:50.067Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:11:49.342Z): [Revisão] "f ≡ {0ⁿ}" deve ser Σ_f ≡ {0ⁿ}. Gralha ".;". Na linha seguinte, "uma função em que a função é descrita" → "uma função cujo espectro é um conjunto singular". Na definição de Kronecker falta espaço em "sse".
[^9]: 3. Se  no final  $$|\mathcal{L}|\,$$ é par  o resultado  é $$0$$ ; se  é ímpar  o resultado  será $$1$$. *(Resolved 2026-11-28T23:26:07.754Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:11:50.864Z): [Revisão] Frase confusa. Proposta: "Se no final |L| for par devolve 0; se for ímpar devolve 1." Nota: no passo 1, devolver 0 quando o tipo falha confunde "erro" com "falso" (sugestão: devolver ⊥).
[^10]: os melhores algoritmos de SAT têm complexidade exponencial no pior caso
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:10:43.622Z): [Revisão — importante] Esta afirmação não é válida para polinómios de Zhegalkin dados pelo espectro. Como a ANF é única, f é satisfazível sse Σ_f ≠ ∅. E encontrar uma solução é polinomial: escolhe-se e ∈ Σ_f minimal para ⊆ e faz-se x = e. Os monómios que valem 1 em x são os e' ⊆ e; pela minimalidade só sobra e, logo f(x)=1. Custo O(n·|Σ_f|²). A NP-completude aparece com CNF ou circuitos, não com a ANF. Sugestão: corrigir e usar o contraste como motivação (o algoritmo recursivo ser exponencial ≠ o problema ser difícil).
[^11]: de grau
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:11:52.384Z): [Revisão] "de grau n−1" → "em n−1 variáveis" (o mesmo no passo 2 de SAT*). O grau pode ser menor.
[^12]: O diagrama acima representa um circuito
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:10:46.971Z): [Revisão — importante] Este exemplo contradiz a definição de diagrama: exige-se pelo menos uma raiz (sink alcançável de TODAS as sources) e diz-se que os outputs são as raízes. Mas y₀ = (x₀+x₁)(x₁+x₂) não depende de x₃, e y₁ = (x₁+x₂)(x₃+c) não depende de x₀, logo nenhum output é raiz. Sugestão: enfraquecer a definição (outputs = sinks) ou restringir a condição de raiz a circuitos com um só output.
[^13]: Após  simplificação, a descrição tem uma equação por cada variável de “output” , o lado esquerdo da equação, e no lado direito tem uma expressão  exclusivamente formada por operadores das “gates” e variáveis de “input”.
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:12:27.115Z): [Revisão] Mais abaixo: "sendo fᵢ são expressões … pela variáveis dos wires" → "sendo fᵢ expressões … pelas variáveis de input" (depois da eliminação só restam inputs).
[^14]: o circuito booleano é completamente determinado por uma única fórmula proposicional
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:11:53.934Z): [Revisão] É a função calculada que é descrita por uma fórmula, não o circuito. A fórmula perde a partilha de gates e pode ser exponencialmente maior.
[^15]: A informação esta organizada em vetores de bits de um tamanho $$\ell$$ fixo. Assim o domínio é $$\,X\,\equiv\,\{0,1\}^\ell\,$$ e cada elemento desse domínio define uma constante. Os operadores binários são $$\,\land\,,\,\lor\;\text{e}\,\oplus\,$$executadas posição a posição. Cada posição $$\,0\leq i<n\,$$, define um operador unário  que seleciona, em cada $$\,x\in X\,$$, a sua componente $$x_i$$ .
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:11:55.767Z): [Revisão] "Cada posição 0 ≤ i < n" → 0 ≤ i < ℓ. O seletor vai de {0,1}^ℓ para {0,1}, o que muda de domínio — vale a pena dizer. Gralha: "esta organizada" → "está organizada".
[^16]: inteiros positivos
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:11:57.419Z): [Revisão] "inteiros positivos" → "não negativos" (0 ∈ ℤ_N). Duas linhas abaixo: "descrição binárias" → "descrição binária".
[^17]: **ordenação tipológica**
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:12:19.081Z): [Revisão] "tipológica" → "topológica" (também mais abaixo: "descrito pela sua ordenação tipológica").
[^18]: 3. As restantes $$\,m\,$$ gates $$\,g_i\,$$     com   $$\;n \leq i < m + n\,$$ são tuplos
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:12:20.810Z): [Revisão — importante] Índices inconsistentes: aqui as gates vão de n ≤ i < m+n, mas depois usa-se n ≤ i < m (em C e no EVAL) e devolve-se w_{m−1}. Deve ser n ≤ i < n+m com output w_{n+m−1}. Além disso, m já designava o número de outputs (circuitos n×m) — usar outra letra. No passo 2 diz-se que as primeiras n "gates" são inputs, mas antes os inputs eram wires. Gralhas: "valcula-se" → "calcula-se"; "todos os os"; "distintos" é desnecessário.
[^19]: Portanto o circuito introduz uma computação singular (uma por “gate”) dada por
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:12:22.293Z): [Revisão] f_op({w_a ∣ a ∈ args}) com um conjunto perde a ordem e a multiplicidade dos argumentos (falha em x×x ou em operadores não comutativos). Usar um tuplo (w_a)_{a∈args}. "computação singular" → "computação elementar".
[^20]: Os elementos de $$\,\mathcal{L}_\mathcal{C}\,$$ dizem-se **aceites** pelo circuito $$\,\mathcal{C}\,$$ e $$\,\mathcal{L}\,$$ designa-se por  *linguagem de suporte* de $$\,\mathcal{C}\,$$
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:12:23.952Z): [Revisão] Na definição de L_C, restringir a x ∈ {0,1}ⁿ. Aqui "L designa-se" deve ser "L_C designa-se".
[^21]: vetores vetor
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T23:12:25.512Z): [Revisão] Palavra repetida: "vetores vetor" → "vetores". Também f_C(x₁,…,xₙ) usa índices a partir de 1, ao contrário do resto da secção.
