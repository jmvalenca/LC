# Capítulo 2a: Programação  Cónica


# Introdução

Dentro dos métodos de optimização usados para resolver problemas de *programação com restrições,* a chamada **Programação Linear** (LP) tem uma importância muito particular porque tem algoritmos polinomiais (de grau reduzido) para encontrar soluções óptimas de um conjunto muito grande de restrições com um número muito elevado de variáveis. De facto os melhores algoritmos de LP lidam facilmente com milhares de restrições e milhares de variáveis.
Mesmo alguns problemas que não caem na classe LP podem, por vezes, ser aproximados iterativamente por uma sequência de problemas LP cada um dos quais resolúveis  de forma eficiente.

Além disso a LP  contém um conjunto de propriedades, designadas de *propriedades de dualidade*  (que serão definidas e analisadas  mais adiante) que permitem transformar um problema LP em outros problemas  de optimização que com ele estão relacionados. Normalmente o objetivo dessa transformação é o de facilitar a construção de um bom modelo de uma situação concreta e analisar mais facilmente os resultados obtidos. 

Porém, para que esta eficiência e dualidade sejam possíveis, a classe LP é bastante restrita. Nomeadamente só é LP um problema de programação com restrições em que:


1. Todas as variáveis no problema tomam valores em $$\,\mathbb{R}\,$$ ; mesmo uma variável vectorial  no domínio $$\;\mathbb{R}^n\;$$ é vista como   uma coleção de $$\,n\,$$ variáveis $$\,x_i\,$$  no domínio $$\,\mathbb{R}\,$$. 
2. Na sua forma mais simples, um problema LP tem uma variável de decisão $$\,x\,$$ que toma valores num domínio $$\,\mathbb{R}^n\,$$ sujeita a um conjunto de restrições de dois tipos:
        1.  $$\,m\,$$ restrições afins
                                $$a_j^\top\,x \leq b_j$$    para $$\;a_j \in \mathbb{R}^{n}\;,\;b_j\in\mathbb{R}$$   e $$\,j=1..m$$
        2. $$\,n\,$$ restrições cónicas
                                $$x_i \geq 0\quad$$ para todo $$\;i=1..n\;$$
3.  O objectivo é a *minimização*  de uma função linear $$\,f\,\colon\,\mathbb{R}^n\,\to\,\mathbb{R}\;$$ definida como
                                $$f(x)\;\equiv\;c^\top x\qquad$$com $$\;c\in\mathbb{R}^n$$

Sumariamente o **problema LP** descreve-se , por defeito,  como


                                   $$\min\,\{\,c^\top x\,|\,A x \leq b\,,\,x\in \mathbb{R}_+^n\,\}$$
                    

em que $$\,A\in\mathbb{R}^{m\times n}\,$$  é a matriz cujas linhas são os vetores $$\,a_j\,$$ , $$\,b\in\mathbb{R}^m\,$$ é o vetor dos $$\,b_j\,$$ e $$\,\mathbb{R}_+^n\,$$ é o sub-domínio de $$\,\mathbb{R}^n\,$$formado pelos vetores com todas as componentes não-negativas. 

Esta formulação do LP, apesar de simples, contém todos os casos de interesse.  Mesmo quando um  problema LP se descreve com outros tipos de restrições ou critérios de optimização, é sempre possível convertê-lo num problema equivalente descrito na forma defeito.
Por exemplo


    - Relações da forma $$\,a^\top x \,\geq\, b\;$$ reescrevem-se como $$\,-a^\top x\,\leq\,-b\,$$.
    
    - Equações  $$\,a^\top x \,=\,b$$  reescrevem-se como duas restrições  $$\leq$$
                         $$(a^\top x \,=\,b)\quad\text{se e só se}\quad (a^\top x \leq b)\;\;\text{e}\;\;(-a^\top x \leq -b)$$


    - Problemas de maximização, da forma    $$\max\,\{\,c^\top x\,|\,A x \leq b\,,\,x\in \mathbb{R}_+^n\,\}$$ ,  reescrevem-se  como problemas de minimização   $$\min\,\{\,-c^\top x\,|\,A x \leq b\,,\,x\in \mathbb{R}_+^n\,\}$$    bastando, para isso, substituir a constante $$\,c\,$$ por uma outra constante $$\,-c\,$$.


    - Variáveis livres $$\,x_i\in\mathbb{R}\,$$ (sem restrição de sinal) substituem-se pela diferença $$\;x_i=x_i^+-x_i^-\,$$ de duas variáveis não-negativas $$\,x_i^+,\,x_i^-\geq 0$$ .


A **optimização** **cónica** (**CO**) generaliza este modelo de várias maneiras procurando sempre aliar as boas propriedades da LP (eficiência computacional e existência de dualidade) a uma maior capacidade descritiva de problemas reais. 
O objectivo da CO é o de introduzir a não-linearidade, de forma controlada,  tanto nas restrições como no critério de optimização. Isto porque  os problemas reais são muitas vezes descritos por modelos não-lineares. 
Infelizmente quando algo muda na descrição de um problema LP, a solução torna-se muito mais complicada. Por exemplo, como já vimos no caso da *programação inteira* (IP) ou na *programação mista* (MIP), substituir variáveis de decisão reais por variáveis inteiras faz com que a procura de soluções óptimas deixe de ser um problema $$\,\mathcal{P}\,$$ para ser um problema NP-difícil, i.e. pelo menos tão difícil como qualquer problema da classe $$\,\mathcal{NP}\,$$.  Algo semelhante ocorre quando se introduz não-linearidades incontroladas nos objectivos ou nas restrições da LP: o problema torna-se, em geral, NP-difícil: não se conhecem algoritmos polinomiais para o resolver (e, se P ≠ NP, não existem).


----------
## Notação e Terminologia 

A **optimização cónica** (aka  **programação cónica** ) ****é uma forma de contornar estas questões: essencialmente mantém a exclusividade das variáveis de decisão reais  e faz apenas uma pequena extensão à formulação do problema substituindo as restrições $$\,x\in \mathbb{R}^n_+\,$$   por restrições mais gerais da forma$$\;x\in \mathcal{K}\,$$ em que $$\,\mathcal{K}\subset \mathbb{R}^n\,$$ é uma forma particular de domínio designado por **cone convexo e fechado.**


| No que se segue as componentes de um vetor $$\,x\in \mathbb{R}^n\;$$ são enumeradas $$\;x_1,x_2,\cdots,x_n\,$$ <br>Analogamente para matrizes $$\,X\in \mathbb{R}^{n\times m}\,$$ :  os elementos  $$\,X_{i,j}\,$$ são enumerados por linhas com os índices $$\,(i,j)\,$$ variando de  $$\,(1,1)\,$$ até $$(n,m)\,$$ $$\,$$<br>                         $$X_{1,1},X_{1,2},\cdots,X_{1,m},X_{2,1},X_{2,2},\cdots\,X_{2,m},\cdots,X_{n,1},X_{n,2},\cdots,X_{n,m}$$ |

O problema da optimização cónica, na sua **forma por defeito,** passa a escrever-se como 

                                   $$\inf\,\{\,c^\top x\,|\,A x \leq b\,,\,x\in \mathcal{K}\,\}$$

em que

    -   $$\,A\in\mathbb{R}^{m\times n}\,,\,b\in\mathbb{R}^m\,,\,c\in\mathbb{R}^n\;$$ são matriz e vetores  tais como em LP  
    -   $$\,\mathcal{K}\,\subset\,\mathbb{R}^n\,$$ é um CCC (“closed, convex, cone”) de dimensão $$\,n\,$$ como a seguir se define.

O conjunto   $$\;\mathcal{F}\;\equiv\;\{\,x\in\mathbb{R}^n\,|\,A x \leq b\,,\,x\in \mathcal{K}\,\}\;$$ é o **domínio de viabilidade** .  
O problema CO diz-se **viável**  (“feasible”)  quando $$\,\mathcal{F}\,\neq\,\emptyset\;$$ e **inviável** (“unfeasible”) em caso contrário. 
A solução do problema $$\,\inf\, \{c^\top x \,|\,x\in \mathcal{F}\}\;$$é $$\,+\infty\,$$ quando o problema é inviável e é $$\,-\infty\,$$ quando o conjunto $$\,\{c^\top x \,|\,x\in \mathcal{F}\}\;$$ não tem qualquer limite inferior.


Um **cone convexo e fechado** **de dimensão** $$n$$ é um conjunto  $$\,\mathcal{K}\subset\mathbb{R}^n\,$$ que é:

        1. cone; para todo real $$\,\lambda > 0\,$$ e todo $$\,x\in\mathcal{K}\,$$ , o ponto  $$\,\lambda\,x\,$$ é elemento de $$\,\mathcal{K}$$  
        2. fechado; contém todos os limites das suas sequências convergentes, 
        3. convexo; para todos $$\,x,y\in \mathcal{K}\,$$ e todo real   $$\,0<\lambda< 1\,$$,  o ponto $$\,\lambda\,x + (1-\lambda)\,y\,$$ é  um elemento de $$\,\mathcal{K}$$ $$\,\mathcal{}$$
        4. dimensão completa; não está contido em nenhum hiper-plano em $$\,\mathbb{R}^n\,$$.

Formalmente por **cone** entende-se qualquer domínio que verifique apenas a condição (i). Porém, dado que em optimização cónica são relevantes apenas os cones que verificam todas as condições (i)-(iv),  nos casos em que isso não introduz ambiguidade e abusando da terminologia, vamos abreviar a designação “cone, convexo, fechado” para simplesmente CCC ou só **cone** .

Muitos autores exigem ainda que o cone seja **pontiagudo** (“pointed”), i.e. $$\;\mathcal{K}\cap(-\mathcal{K})=\{0\}\;$$; um cone convexo, fechado, pontiagudo e de dimensão completa diz-se **próprio**. Os cones $$\;\mathbf{0}_n\;\text{e}\;\mathbb{R}^n\;$$ , usados adiante, são casos degenerados: $$\,\mathbf{0}_n\,$$ não tem dimensão completa e  $$\,\mathbb{R}^n\,$$ não é pontiagudo. São admitidos porque são úteis na modelação (restrições de igualdade e variáveis livres).

O espaço das matrizes simétricas de dimensões $$\,n\times n\,$$ é representado por $$\,\mathcal{S}_n\,$$. 

| Dado  que uma  matriz $$\,S\in\mathcal{S}_n\,$$ necessita apenas de $$\,\frac{n\,(n+1)}2\,$$  elementos distintos,  $$\,S\,$$  pode ser representada por um vetor $$\,\lceil S\rceil\in \mathbb{R}^{n(n+1)/2}\,$$  construido por ordenação da sub-matriz triangular superior de $$\,S\,$$.<br><br>**Exemplo:**  A matriz  $$\,\begin{pmatrix} 0 & 1 & 2 \\ 1 & 3 & 4 \\ 2 & 4 & 5 \end{pmatrix}\;$$ é descrita pelo vector $$\;\begin{pmatrix} 0&1&2&3&4&5\end{pmatrix}$$ . |

Uma matriz $$\,S\in\mathcal{S}_n\,$$ é **semidefinida positiva** (**sdp**) , e escreve-se $$\,S \succeq 0\,$$, quando se verifica   $$\,\forall\,x\in\mathbb{R}^n\,\centerdot\,x^\top S\,x\,\geq 0\;$$ .  Verifica-se $$\,S\succeq 0\,$$  se e só se 

    - existe $$\,L\,$$ matriz triangular superior tal que $$\,S \equiv L^\top\times L\,$$ (factorização de *Cholesky*), ou
    - todos  os valores próprios de $$\,S\,$$ são não-negativos, ou ainda
    - existem vetores $$\,z_1,\cdots,z_n\in \mathbb{R}^n\;$$ tais que $$\;\forall\,i,j\centerdot S_{i,j} = z_i^\top z_j\;$$ (representação de *Gram*).

A definição de optimização cónica estende-se para matrizes simétricas $$\,X\,$$ de dimensão $$\,n\,$$interpretando-as como vetores de dimensão $$\,n(n+1)/2\,$$ como atrás referimos.


## Funções homogéneas 

Muitas das funções reais  não-lineares  $$\;f \,\colon\, \mathbb{R}^n\,\to\,\mathbb{R}\;$$ usadas em optimização cónica para definir restrições ou definir objectivos de optimização verificam a seguinte propriedade:

> Existe  $$\,\kappa > 0\;$$ tal que, para todo o real $$\,\lambda> 0\,$$ e todo $$\,x\in\mathbb{R}^n\;$$se verifica $$\;f(\lambda\,x)\,=\,\lambda^\kappa\,f(x)\;$$. Tal função diz-se ******homogénea** **de grau** $$\,\kappa\,$$.

Em particular um **polinómio homogéneo** de grau $$\,\kappa\,$$ é um polinómio onde todos os monómios têm grau $$\,\kappa\,$$.
Se uma função homogénea de grau $$\,\kappa\,$$  for sempre diferenciável, então verifica o designado **teorema de Euler das funções homogéneas** que estabelece a seguinte identidade 

>                                          $$f(x)\;\equiv\;(1/\kappa)\,\sum_{j=1}^n\,x_j\,(\partial f(x)/\partial x_j)$$

Este resultado será usado na secção sobre o “risk parity portfolio”: aí a função de risco $$\;\varphi(x)=\sqrt{x^\top Q\,x}\;$$  é homogénea de grau  $$\;\kappa=1\;$$, pelo que $$\;\sum_i x_i\,\partial\varphi(x)/\partial x_i=\varphi(x)\;$$, i.e. $$\;\sum_i x_i\,\varphi_i(x)'=1\;$$.

----------
# Optimização cónica “eficiente”

Mesmo controlando a não-linearidade restringindo-a à forma de um CCC genérico, o problema CO na forma por defeito não garante ainda  “boas propriedades”   análogas às da programação linear: nem a eficiência computacional nem a dualidade estão garantidas. 
Em particular, quanto à eficiência computacional, sabe-se que existem cones que verificam todas as condições exigidas na definição de CCC e que, mesmo assim, produzem problemas de optimização cónica NP-difíceis (é o caso do cone copositivo, definido adiante), i.e. pelo menos tão difíceis como qualquer problema da classe $$\,\mathcal{NP}\,$$.
Para contornar esta questão sabe-se que é suficiente restringir a classe CCC aos chamados **cones simétricos.** Não  vamos discutir uma definição formal de simetria em cones mas, em vez disso, vamos apresentar alguns exemplos de cones simétricos e discutir a forma que tomam os problemas de optimização nesses casos.

A simetria é uma condição **suficiente mas não necessária**. O que garante algoritmos de pontos interiores com complexidade polinomial é a existência de uma barreira auto-concordante computável para o cone (Nesterov e Nemirovski). Os cones potência $$\;\mathcal{K}^\text{pow}_\alpha\;$$e exponencial $$\,\mathcal{K}^\text{exp}\,$$, apresentados no fim do capítulo, não são simétricos e são resolvidos em tempo polinomial pelo Clarabel e pelo Mosek. Os cones que conduzem a problemas NP-difíceis (por exemplo o cone copositivo) são casos para os quais não se conhece uma barreira computável eficientemente.

Os exemplos mais importantes  de CCC’s  são os domínios seguintes


1. O chamado **cone zero**   $$\,\mathbf{0}^n\,$$ ; isto é, o domínio singular que tem o zero de $$\,\mathbb{}$$$$\,\mathbb{R}^n$$ como único elemento. 


2. O  **cone não-negativo** , também designado por **cone linear**,  define-se com ****
                             $$\,\mathbb{R}_+^n\,\equiv\;\{x\in\mathbb{R}^n\,|\,x_i\geq 0\,,\,i=1..n\}\;$$

      Este domínio  é o cone usado em LP.
      

3. O **cone de segunda ordem**  (SOC) é o sub-domínio de $$\,\mathbb{R}^{n}\,$$ ($$\,n>0\,$$ ) definido como

                                             $$\mathcal{K}^{\text{soc}}_{n}\;\equiv\;\{(a,x)\in\mathbb{R}_+\times\mathbb{R}^{n-1} \;|\; a \geq \|x\|\}$$    
      em que $$\,\|x\| \,=\,\sqrt{x^\top x}\,$$  é a *norma euclidiana* em $$\,\mathbb{R}^{n-1}$$. 
      
      Equivalentemente, sem introduzir uma variável especial $$\,a\,$$,  pode-se definir
                                                 $$\mathcal{K}^{\text{soc}}_{n}\;\equiv\;\{\,x\in\mathbb{R}^{n} \;|\; \sqrt{2}\,x_1 \geq \|x\|\,\}$$    

    Este é o CCC que caracteriza a classe de problemas designada por SOCP (“second order conic programming”).

      

    Note-se que, quando $$\,n=1\,$$, o  cone $$\,$$$$\,\mathcal{K}_\text{soc}\,$$ reduz-se $$\,\mathbb{R}_+\,$$. Genericamente o cone não-negativo $$\,\mathbb{R}^n_+$$ , característico das restrições de LP, é um produto de $$\,n\,$$ cones de 2ª ordem de dimensão $$1$$.  Portanto a classe de problemas  SOCP contém a classe de problemas LP.


4. O **cone de segunda ordem rodado**  (RSOC) é o sub-domínio de   $$\,\mathbb{R}^n\,$$ ($$\,n> 1\,$$) definido como

                                   $$\mathcal{K}^{\text{rsoc}}_{n}\;\equiv\;\{(a,b,z)\in\mathbb{R}_+^2\times\mathbb{R}^{n-2} \;|\; 2\,a\,b \geq \|z\|^2\,,\,a\,,\,b \geq 0\}$$    
        
        Equivalentemente, sem introduzir variáveis especiais $$\,a,b\,$$ pode-se definir
                                   $$\mathcal{K}^{\text{rsoc}}_{n}\;\equiv\;\{\,x\in\mathbb{R}^{n} \;|\; x_1+x_2 \geq \|x\|\,,\,x_1\geq 0\,,\, x_2\geq 0\}$$   
                                   
        É simples verificar que $$\,x\in \mathcal{K}^\text{soc}_n\,$$  se e só se  $$\,(a,b,z)\in\mathcal{K}^\text{rsoc}_n\,$$  com  
        

               $$\,z = (x_3,\cdots,x_n)\quad,$$        $$\,a=\frac{1}{\sqrt{2}}(x_1+x_2)\quad,\quad b = \frac{1}{\sqrt{2}}(x_1-x_2)\quad,\quad a\,,\,b \geq 0$$ 

                                   

5. O **cone semidefinido positivo (SDPC)** define-se como 
                                         $$\mathcal{K}^{\text{sdp}}_n\;\equiv\;\{\,X\in \mathcal{S}_n\;|\; X\succeq 0\,\}$$
    Este domínio define a classe de problemas SDP (“semidefinite programming”). 
    Note-se que $$\,X\,$$ é completamente descrito por um vector $$\,\lceil X \rceil\,\in\,\mathbb{R}^{\frac{n(n+1)}2}$$  e, desta forma, é possível combinar uma variável $$\,X\,$$ com outras variáveis vectoriais.


6. O produto cartesiano   $$\,\mathcal{K}_1 \times \cdots \times \mathcal{K}_N\,$$  de  um número finito de  CCCs  com variáveis distintas é também um CCC designado, naturalmente, **cone produto**.


| **Notas**<br><br>1. Uma superclasse de $$\;\mathcal{K}^\text{sdp}_n\;$$ com interesse sob o ponto de vista da complexidade dos problemas de optimização cónica é a classe $$\;\mathcal{K}_n^\text{cp}\;$$ dos **cones copositivos** definida como<br><br>                                          $$\mathcal{K}_n^\text{cp}\;\equiv\;\{\,X\in\mathcal{S}_n\,|\,x^\top X x \,\geq 0\quad \text{par todo}\quad x\in \mathbb{R}_+^n\,\}$$<br>                                          <br>      Por exemplo:     $$X\;\equiv\;\begin{pmatrix} 1 & 2 \\ 2 & 1\end{pmatrix}$$   pertence a $$\,\mathcal{K}^\text{cp}_2\;$$  mas não pertence a $$\;\mathcal{K}^\text{sdp}_2$$.       <br>  <br><br>2. Para que o cone SDP seja auto-dual com o produto interno usual $$\;\langle X,Y\rangle=\mathsf{tr}(XY)\;$$ , os elementos fora da diagonal devem ser multiplicados por $$\;\sqrt2\;$$ (operador $$\;\mathsf{svec}\;$$), de modo que $$\;\mathsf{svec}(X)^\top\mathsf{svec}(Y)=\mathsf{tr}(XY)\;$$ . O `PSDTriangleConeT` do Clarabel usa esta escala e ordena o triângulo superior **por colunas**: a matriz do exemplo da secção de notação corresponde ao vector $$\;(0,\,\sqrt2,\,3,\,2\sqrt2,\,4\sqrt2,\,5)\;$$  e não a  $$\,(0,1,2,3,4,5)\,$$.      <br><br><br>3.   Note-se que um produto de SOCs **não** é um SOC: é simplesmente um produto de SOCs (e é assim que os solvers o representam, como uma lista de cones). Já um produto de cones SDP $$\;\mathcal{K}^\text{sdp}_{n_1}\times\cdots\times\mathcal{K}^\text{sdp}_{n_N}\;$$  pode ser identificado com as matrizes diagonais por blocos de $$\;\mathcal{K}^\text{sdp}_{n_1+\cdots+n_N}$$ . |



**Observações** 


1. Existem muitos outros exemplos de cones que ocorrem em problemas de optimização cónica suportada por ferramentas como Mosek e Clarabel seguidas neste curso. Para detalhes consultar os documentos na [directoria seguinte](/scl/fo/l605hphsi8cjn5t2f9q3w/AG2v1gwxeS6A10S8R0u9zNU?rlkey=ov05k06z3q3yyfqtrw3olittb&st=so0aymwk&dl=0).


2. Os cones zero $$\,\mathbf{0}\,$$ e  $$\,\mathbb{R}^n\,$$têm um papel especial na modelação de um problema de optimização. Essencialmente uma restrição $$\,x\in\mathbf{0}\,$$ implica que existe um único valor viável como solução do problema: o vetor zero. Por outro lado uma restrição $$\,x\in \mathbb{R}^n\,$$ não impõe realmente qualquer limitação às eventuais soluções viáveis: essencialmente é como se essa restrição não existisse.
    No entanto ambas são importantes quando actuam sobre projeções do domínio de viabilidade. Por exemplo, se o domínio de viabilidade for descrito como
                                                  $$\mathcal{F}\;=\,\{\,x,y\,|\, f(x,y)\,\}$$
    então impor a restrição $$\,x=0\,$$ já não conduz a um domínio trivial. Também impor uma restrição $$\,y\in\mathbb{R}^n\,$$ sem mais qualquer outra referência a $$\,y\,$$ é equivalente a que o domínio de viabilidade possa ser escrito como   $$\mathcal{F}\;=\,\{x,y\,|\, f(x)\}$$.


3. Vimos já que um problema LP é um caso particular de um problema SOCP. Adicionalmente
    prova-se facilmente que a relação $$\,t \geq \| x \|\,$$  , que caracteriza um SOC de dimensão $$\,n+1\,$$, é equivalente à afirmação de que é semidefinida positiva de ordem $$\,n+1\,$$ a matriz
                                              $$X\;\equiv\;\begin{pmatrix} t & x^\top \\ x & t\cdot\mathsf{Id}_n\end{pmatrix}\;$$       
    sendo $$\mathsf{Id}_n\,$$ a matriz identidade de dimensão n.


| Para isso basta considerar o caso particular em que $$\,t=1\,$$ e verificar que, neste caso,  $$\,X\,$$ fatoriza no produto $$\;X \equiv Y^\top Y\;$$  sendo    $$\;Y \equiv \begin{pmatrix} \sqrt{1-x^\top x} & 0\\ x & \mathsf{Id}_n\end{pmatrix}$$ .  <br>Porque $$\,Y\,$$ é triangular inferior e verifica $$\,Y^\top Y = X\,$$ conclui-se que $$\,X\,$$ é PSD. De facto, para todo $$\,z\in\mathbb{R}^n\,$$ tem-se   $$z^\top X z \;=\; z^\top Y^\top Y z\;=\; (Y z)^\top\,(Y z)\;=\; \|Y z\|^2 \geq 0$$.  <br><br>A factorização acima exige  $$\;1-x^\top x\geq 0\;$$, que é exactamente a hipótese $$\;t\geq \|x\|\,\land\,t=1$$  . O caso geral $$\,t > 0\,$$ obtém-se por homogeneidade (dividindo $$\,X\,$$por $$\,t\,$$) e $$\,t=0\,$$ obriga a $$\,x=0\,$$ . <br>Fica assim provado que $$\;t\geq\|x\|\Rightarrow X\succeq 0\;$$  (i.e. a matriz é PSD, não necessariamente definida positiva).<br> Para a recíproca, se $$\;X\succeq 0\;$$ e  $$\;x\neq 0\;$$, tome-se $$\;v=(\|x\|,\,-x)\;$$ : então<br>                                  $$\;v^\top X\,v=t\|x\|^2-2\|x\|^3+t\|x\|^2=2\|x\|^2(t-\|x\|)\geq 0\;$$  <br>Logo $$\;t\geq\|x\|\;$$. |



    Por este motivo qualquer  cone SOC é um caso particular de um cone SDPC . Assim a classe dos problemas SDP  contém a classe dos problemas SOCP que, por seu turno, contém a classe dos problemas LP.


4. Em SOCP são frequentes as restrições  e critérios de optimização que incluem termos da forma  $$\,\sqrt{x^\top Q\, x} \,$$ sendo $$\,Q\in\mathbb{R}^{n\times n}\,$$ uma matriz definida positiva (i.e. semidefinida positiva e não singular).
    Sabe-se que toda a matriz $$\,Q\,$$ definida positiva se factoriza num produto de matrizes; 
                                                 $$Q \,=\,G^\top G$$
    em que $$\,G\,$$ é uma matriz triangular superior.  Esta decomposição da matriz $$\,Q\,$$ designa-se por **factorização de Cholesky.** Em Python qualquer das  bibliotecas  `NumPy` ou  `SciPy` têm algoritmos eficientes para a factorização de Cholesky para matrizes definidas positivas, mesmo muito grandes. 


| **Atenção à convenção:** `np.linalg.cholesky(Q)` devolve $$\,L\,$$ triangular inferior com $$\,Q = L\,L^\top\;$$.  Por isso  aqui se deve usar $$\,G = L^\top\;$$ (triangular superior); usar $$\,G=L\,$$ daria $$\,\|Gx\|^2=x^\top L^\top L\,x\neq x^\top Q\,x\;$$ .<br>     Para $$\,Q\,$$ apenas semidefinida (singular) a factorização do NumPy falha; pode usar-se a decomposição espectral  $$\;Q=V\Lambda V^\top\;$$e  $$\;G=\Lambda^{1/2}V^\top\;$$<br><br>Add a note |

    Uma vez calculado $$\,G\,$$ , a expressão $$\,\sqrt{x^\top Q\, x}\,$$  reescreve-se como
                $$\sqrt{x^\top Q\,x}\,=\,\sqrt{x^\top G^\top G x}\,=\,\sqrt{(G\,x)^\top (G\, x)}\,=\,\sqrt{\|G\,x\|^2}\,=\,\|G\, x\|$$


    Esta técnica aplica-se a dois tipos de optimização:


    - Um par de restrições $$\,\{\,t^2 \geq x^\top Q\,x\,,\,t \geq 0\,\}$$  reescreva-se 
        1. introduzindo uma nova variável  $$\,z\,$$ e uma restrição linear  $$\,G\,x = z\,$$
        2. substituindo a restrição quadrática $$\,t^2 \geq x^\top\,Q\, x\;$$ por $$\,t\geq \sqrt{x^\top Q\,x}\;$$  o que é equivalente a   $$\;\{\,G\,x - z = 0\,,\,t \geq \|z\|\,\}$$
    
    - Quando ocorre um critério de optimização quadrático num problema do tipo
                                               $$\inf\; \{\,x^\top Q\, x\;|\;A\,x \leq b\,,\,x\in \mathcal{K}\,\}$$  $$\,$$
        sendo $$\,\mathcal{K}\,$$ um cone. 
        Neste caso modifica-se o problema do seguinte modo
        1. introduz-se  novas variáveis $$\,t,z\,$$  sendo $$\,t\,$$ o novo critério de optimização 
        2. introduz-se restrições lineares  $$\,-G\,x + z = 0\,$$     e   restrição quadrática  $$\,t \geq \sqrt{x^\top Q\,x} \equiv \|z\|\;$$, equivalente a $$\,(t,z)\in\mathcal{K}^\text{soc}_{n+1}$$.
        Compondo o cone $$\,\mathcal{K}\,$$ do problema inicial com o novo cone $$\,\mathcal{K}_\text{soc}\,$$ o problema final será
                                   $$\inf\; \{\,t\;|\;A\,x \leq b\,,\,G\,x - z = 0\,,\,(x,t,z)\in \mathcal{K}\times \mathcal{K}^\text{soc}\,\}$$
                                

        Note-se que este problema minimiza  $$\;\sqrt{x^\top Q\,x}\;$$ e não $$\;x^\top Q\,x\;$$: o minimizante é o mesmo, mas o valor óptimo obtido é  $$\;t^\star=\sqrt{p^\star}\;$$. Quando o objectivo tem também termos lineares (p.ex. $$\;x^\top Q\,x+c^\top x\;$$) a raiz já não pode ser usada; usa-se então o cone rodado: $$\;(t,\tfrac12,Gx)\in\mathcal{K}^\text{rsoc}_{n+2}\;\Leftrightarrow\; t\geq\|Gx\|^2=x^\top Q\,x\;$$ e minimiza-se $$\;t+c^\top x\;$$.

----------



## O problema do portfolio

O problema do “portfolio” com foi apresentado por Markowitz em 1952 é um exemplo de um problema de optimização que, pelo menos na versão mais simples, pode ser convenientemente descrito por um problema de optimização cónica.

Para uma descrição mais detalhada do problema nas suas diferentes facetas pode-se consultar o documento “MOSEK Portfolio Optimization Cookbook” que está disponível na [directoria de documentos de optimização cónica desta disciplina](/scl/fo/l605hphsi8cjn5t2f9q3w/AG2v1gwxeS6A10S8R0u9zNU?rlkey=cmvlhm7mftwgpwwl3g82ck44b&st=7zlfdzwc&dl=0). 

Em traços gerais o problema, na sua versão mais simples, lida com um investidor que distribui o  seu investimento por $$\,n\,$$ empreendimentos atribuindo a cada uma fração $$\,x_i\,$$ do seu investimento global. O vetor $$\,x\in \mathbb{R}^n\,$$ das frações $$\,x_i\,$$ é designado por “portfolio”.
O retorno de cada empreendimento é uma variável aleatória $$\,R_i$$ da qual o investidor conhece o valor expectável  $$\,\mu_i\equiv \mathbb{E}[R_i]\,$$ . Os vários empreendimentos não são independentes e o investidor conhece também a covariância $$\,Q_{i,j}\,\equiv \mathbb{E}[(R_i-\mu_i)(R_j-\mu_j)]$$. 
O retorno global do “portfolio” $$\,x\,$$ é a variável aleatória $$\,R\,\equiv\,\sum_i\,x_i\,R_i$$.

Deste modo sabe-se que

    - Todas as frações $$\,x_i\,$$ são valores reais não-negativos e a sua soma é a unidade.
                    $$x_i \geq 0\quad$$para todo $$\,i=1..n\,$$    e  $$\quad\sum_i\,x_i = 1$$
    - O valor expectável do retorno  $$\,R\,$$   é   $$\;{f}(x) \,\equiv\,\sum_i\,\mu_i\, x_i\; =\; \mu^\top x$$ . 
        Este  é o proveito do investimento e por isso é algo que o investidor pretende maximizar.
    - O desvio padrão  do retorno $$\,R\,$$  é  $$\;g(x)\,\equiv\,\sqrt{\sum_i\sum_j\,Q_{i,j}\,x_i x_j}\;=\; \sqrt{x^\top Q\,x}$$ . 
        O desvio padrão é uma medida do risco associado ao “portfolio” e, por isso, é algo que o investidor pretende minimizar.
    - Sabe-se também que $$\,Q\,$$ é uma matriz simétrica, semidefinida positiva e que, usando a factorização de Cholesky, é possível determinar uma matriz $$\,G\,$$tal que $$\,Q = G^\top\,G\,$$.
    

O investidor pode escolher $$\,x\,$$ seguindo várias estratégias: 


1. maximizando o proveito $$f\,(x)\,$$ (i.e. minimizando $$\,-f(x)\,$$) mantendo o risco $$\,g(x)\,$$ limitado superiormente por um valor máximo $$\,\gamma > 0\,$$ ($$\,\gamma\;$$ é um parâmetro).
        
2. minimizando o risco  $$\,g(x)\,$$ garantindo um valor mínimo $$\,\delta\,$$ para o proveito $$\,f(x)\,$$.
        
3. uma estratégia intermédia em que minimiza uma função de retorno que alia os dois aspectos; “proveito” e “risco”
                                           $$h(x)\;\equiv\;g(x)\,-\,\lambda\,f(x)$$
    sendo $$\,\lambda \in [0,+\infty)\,$$ um parâmetro real que ajusta a importância relativa que o investidor coloca no risco e no proveito.

A formalização destes três problemas pode-se escrever da forma seguinte. Em todos estes problemas $$\;\mathsf{1}\;$$ denota o vetor de $$\,n\,$$componentes todas iguais a $$\,1\,$$.


1. O primeiro problema poderia ser escrito
                          $$\quad \inf\;\{\,-\mu^\top x\,|\,\mathsf{1}^\top\,x  = 1\;,\;x\in \mathbb{R}_+^{n}\;,\; \gamma \geq \sqrt{x^\top Q\,x}\;\}$$
                        

    Esta descrição já é um problema cónico válido: como $$\,\gamma\,$$  é um parâmetro, a restrição $$\;\gamma\geq\sqrt{x^\top Q\,x}\;$$ escreve-se $$\;(\gamma,\,Gx)\in\mathcal{K}^\text{soc}_{n+1}\;$$, que é uma restrição cónica sobre uma expressão afim em $$\,x\,$$. 
    A reformulação seguinte serve apenas para pôr o problema na forma por defeito, em que são as variáveis que pertencem aos cones e as restantes relações são lineares.
    
    Para isso introduz-se uma nova variável real $$\,t\,$$ que denota o risco, uma restrição linear $$\,t\leq\gamma\;$$e a restrição cónica $$\;t\geq\sqrt{x^\top Q\,x}\;$$ . Esta última restrição é tratada da forma que analisamos atrás:  introduz-se uma nova variável vectorial $$\,z\,$$, introduz-se a restrição linear $$\,G\,x = z \,$$ e a restrição cónica $$\,t \geq \|z\|\,$$.

    
    Resumindo o problema determinado pelos parâmetros $$\,\mu, Q, \gamma\,$$ descreve-se da seguinte forma:
                    - parâmetros:  $$\,\mu\,,\,Q \,,\,\gamma\quad$$com $$\quad Q \equiv G^\top\,G$$
                    - variáveis: $$\,x\,,\,t\,,\,z\,$$
                    - critério de optimização:    $$\,\inf\,\{-\mu^\top x\}$$
                    - restrições lineares:
                            $$\left\{\begin{array}{rcl} \mathbf{1}^\top x & = & 1 \\ t  &\leq& \gamma \\ -G\,x + z &=& 0 \end{array}\right.$$
                    - restrições cónicas:
                              $$\left\{\begin{array}{lcl} x \in \mathbb{R}^{n}_+ & \text{isto é}& \forall\,i\,\centerdot x_i \geq 0 \,\\ (t,z)  \in \mathcal{K}^\text{soc}_{n+1} & \text{isto é}& t \geq \|z\|  \end{array}\right.$$


2. No segundo problema  procura-se minimizar o risco mantendo o proveito acima de um valor mínimo $$\,\delta$$.  Sumariamente poder-se-ia escrever
                          $$\quad \inf\;\{\,{x^\top Q\,x}\;|\;\mathsf{1}^\top\,x  = 1\;,\;x\in \mathbb{R}_+^{n}\;,\; \mu^\top x \geq \delta\;\}$$
                        
    Por analogia com o problema anterior reescreva-se este problema como
                    - parâmetros:  $$\,\mu\,,\,Q \,,\,\delta\quad$$com $$\quad Q \equiv G^\top\,G$$
                    - variáveis: $$\,x\,,\,t\,,\,z\,$$
                    - critério de optimização:    $$\,\inf\,\{t\}$$
                    - restrições lineares:
                            $$\left\{\begin{array}{rcl} \mathbf{1}^\top x & = & 1 \\ -\mu^\top x & \leq & -\delta \\ -G\,x + z &=& 0 \end{array}\right.$$
                    - restrições cónicas:
                              $$\left\{\begin{array}{lcl} x \in \mathbb{R}^{n}_+ & \text{isto é}& \forall\,i\,\centerdot x_i \geq 0 \\ (t,z)  \in \mathcal{K}^\text{soc}_{n+1} & \text{isto é}& t \geq \|z\|  \end{array}\right.$$


3. O terceiro problema será analisado na secção seguinte
# Formalização KKT da optimização cónica

Recordemos a formalização “por defeito” de um problema  optimização cónica

                                   $$\inf\,\{\,c^\top x\,|\,A x \leq b\,,\,x\in \mathcal{K}\,\}$$

em que

    - $$\quad x\,$$ é o vetor de  variáveis  com valores em $$\,\mathbb{R}^n\,$$
    -   $$\,A\in\mathbb{R}^{m\times n}\,,\,b\in\mathbb{R}^m\,,\,c\in\mathbb{R}^n\;$$ são matriz e vetores  parâmetros do problema
    -   $$\,\mathcal{K}\,\subset\,\mathbb{R}^n\,$$ é um “closed, convex, cone” de dimensão $$\,n\,$$

 
Este modelo de problema CO  é, por vezes, muito restrito:  não contempla objetivos de optimização quadráticos  e não é conveniente para expressar construções como a de **problema dual** como veremos na próxima secção.

Um modelo mais geral chama-se **modelo de Karush-Kuhn-Tucker** (ou KKT) para a optimização cónica (designação usada neste texto; na literatura é mais comum “forma padrão cónica com objectivo quadrático”, reservando-se “KKT” para as condições de optimalidade que o solver resolve) e é definido como

                           $$\inf\;\{\frac{1}2\,x^\top P\,x + q^\top x\;|\; A\,x + s = b\,,\,s\in \mathcal{K}\}$$

em que :

    - $$\quad x\,$$ é o vetor de  variáveis  de decisão com valores em $$\,\mathbb{R}^n\,$$  e $$\quad s\,$$ é o vector das variáveis “slack” .
    -   $$\,A\in\mathbb{R}^{m\times n}\,,\,b\in\mathbb{R}^m\,,\,q\in\mathbb{R}^n\;$$ são matriz e vetores  parâmetros do problema e  $$\, P\in \mathcal{S}_n\;$$ é uma matriz simétrica semidefinida positiva :  i.e.  verifica-se $$\;P \succeq 0\,$$
    -   $$\,\mathcal{K}\,\subset\,\mathbb{R}^m\,$$ é um “closed, convex, cone” de dimensão $$\,m\,$$

As diferenças essenciais entre os dois modelos deriva da introdução no modelo KKT de:

-  uma distinção entre duas classes  de variáveis — de decisão e de “slack”;  as primeiras são as únicas que ocorrem no critério de optimização enquanto as segundas são as únicas que ocorrem nas restrições cónicas;  relações envolvendo variáveis de ambas as classes exprimem-se exclusivamente através de restrições lineares.
- a presença de um termo quadrático no objectivo de optimização; como caso particular pode-se ter $$\,P=0\,$$ reduzindo o problema a um de critério de optimização linear;  quando $$\,P\,$$ é nulo e os únicos cones envolvidos são o cone zero e o cone não-negativo, o problema reduz-se à programação linear LP.

 

| A maioria dos “solvers” mais modernos usados na optimização cónica, nomeadamente o `Mosek` e o `Clarabel` usados neste curso, aceitam problemas numa forma matricial deste tipo: o Clarabel exactamente nesta forma, o Mosek numa variante com cones sobre as variáveis e restrições afins cónicas.  <br>Assim o “input” para o “solver”  é o tuplo de entidades  $$\;\langle\, P\,,\,q\,,\,A\,,\,b\,,\,\mathcal{K}\,\rangle\;$$$$\,$$, que designam por estar escrito em  **notação  matricial** .<br>No entanto este formato de “input” é abstracto demais e, por vezes, é muito susceptível de erros; é conveniente que o “solver” aceite inputs  escritos numa sintaxe mais perto da forma simbólica-matemática com que os problemas se definem. Essa é a função dos “wrappers” :  ferramentas que aceitam os inputs numa **notação simbólica**  e constroem a notação matricial .<br>Infelizmente existe uma abundância excessiva de tais ferramentas, que usam sintaxes e modelos de programação distintas, o que dificulta a aprendizagem e a comunicação entre utilizadores da optimização cónica. |

 


## Problema do “portfolio” em KKT

Vamos considerar de novo o problema do portfolio escrevendo o critério de optimização de uma forma que junta  um objetivo de minimização do risco com um objectivo de maximização do proveito. Necessitamos de um critério cuja minimização obtenha ambos os objetivos.

Com objectivo quadrático (fora, portanto, da forma por defeito, que só admite objectivos lineares) o problema escreve-se

                          $$\quad \inf\;\{\,{\frac{1}2 x^\top Q\,x}-\gamma\,\mu^\top x\;|\;\mathsf{1}^\top\,x  = 1\;,\;x\in \mathbb{R}_+^{n}\;\}$$

com todas as variáveis contidas em $$\,x\,$$ e sendo $$\,Q\succeq 0\,$$.  Esta formulação do problema designa-se por **formulação de Markowitz** e é a forma mais simples de descrever este problema.
Um aspecto essencial desta formulação é o facto de o objectivo de optimização se decompor em duas componentes: a chamada  *componente risco* $$\,\mathcal{R}(x) \equiv \frac{1}2\,x^\top Q\, x\,$$ e a chamada *componente retorno* $$\,r(x)\,\equiv\,\mu^\top x\,$$. O parâmetro $$\,\gamma\,$$ é uma constante positiva que serve para ajustar  o peso relativo de cada uma destas componentes no objectivo final.


| O factor $$\,\frac{1}2\,$$ que aparece na componente risco tem uma razão que vamos descrever mais adiante. Por enquanto poderíamos ignorá-lo e considerar que a componente de risco é simplesmente $$\,x^\top Q\, x$$ |

A alternativa mais simples usa a capacidade que têm certos “solvers” da CO que lidam diretamente com certos objectivos  quadráticos. Nessas circunstâncias a não linearidade concentra-se exclusivamente no objectivo de optimização e não aparecem quaisquer restrições quadráticas.  
O problema tem descrição sumária análoga à anterior


                          $$\quad \inf\;\{\,\frac{1}2(x^\top Q\,x) -\gamma\,\mu^\top x\;|\;\mathsf{1}^\top\,x  = 1\;,\;x\in \mathbb{R}_+^{n}\;\}$$
                        

mas a sua descrição KKT é substancialmente diferente e muito mais simples


    - parâmetros:  $$\,\mu\,,\,Q \,,\,\gamma\quad$$
    - variáveis de decisão: $$\,x\,$$
    - variáveis “slack” :  $$\,r,s\,$$    
    
    - critério de optimização:    $$\,\inf\,\{\frac{1}2(x^\top Q\, x) - \lambda\,\mu^\top x\}$$

          o que origina a matriz $$\;P\equiv Q\;$$  e o vector $$\;q\equiv-\lambda\,\mu\;$$ .

    
    - restrições lineares na notação simbólica são
                $$\left\{\begin{array}{rcl} \mathsf{1}_n^\top x  + r& = & 1  \\ -x + s &=& 0 \end{array}\right.$$
        as mesmas restrições na notação matricial são definidas por
        
                            $$A\;\equiv\;\begin{pmatrix} \mathsf{1}_n^\top \\ \\ -\mathsf{Id}_n\end{pmatrix}\qquad$$e $$\qquad b\;\equiv\;\begin{pmatrix} 1 \\ \mathsf{0}_n\end{pmatrix}$$
            
    - restrições cónicas:
                              $$\{\;r \in \mathbf{0} \;,\; s  \in \mathbb{R}_+^n \quad \text{isto é} \quad \forall\,i\,\centerdot\,s_i \geq 0\;\}$$ 

        o cone do problema é então $$\;\mathcal{K}\equiv\mathbf{0}_1\times\mathbb{R}^n_+\;$$ (há uma única restrição de igualdade, logo o cone zero tem dimensão 1)


----------

Pode-se evitar o termo quadrático no critério de optimização, como fizemos antes, considerando que a matriz $$\,Q\,$$ pode ser factorizada em  $$\,Q = G^\top G\,$$   sendo $$\,G\,$$ uma matriz triangular superior com o mesmo “rank” que $$\,Q\,$$. 
Introduz-se uma nova variável de decisão $$\,\sigma\,$$ e variáveis “slack”   $$\;r,\,s,\,t,\,z\;$$
A matriz $$\,G\,$$ calcula-se com a factorização de Cholesky ; com ela escreve-se, para qualquer $$\,t>0$$

                         $$t^2 \geq x^\top Q\, x \;\Leftrightarrow \; t^2\geq  x^\top G^\top G\,x\;\Leftrightarrow\; \; t \geq \|z\|\quad$$

com $$\;-G\,x\,+z = 0\quad$$, $$\quad -x + s = 0\quad$$e $$\,-\sigma + t = 0\;$$ 

No nosso problema introduz-se uma nova variável de decisão $$\,\sigma\,$$ e  variáveis “slack” $$\;r,s,t,z\;$$ e reescreva-se 
$$\inf\;\{\,\lambda\,\sigma -\mu^\top x\,|\,\mathsf{1}_n^\top\,x + r= 1 \,,\,-x + s = 0 \,,\, -\sigma + t = 0\,,\, - G x + z = 0\,,\,r\in\mathbf{0}\,,\,s\in \mathbb{R}_+^{n}\,,\,(t,z)\in\mathcal{K}^\text{soc}_{n+1}\;\}$$

- parâmetros:  $$\,\mu\,,\,Q \,,\,\lambda\quad$$com $$\quad Q \equiv G^\top\,G$$
- variáveis de decisão: $$\,x\,,\,\sigma$$
- variáveis “slack”: $$\,\,r\,,\,s\,,\,t\,,\,z$$
- critério de optimização:    $$\,\inf\,\{\lambda\, \sigma  -\mu^\top x \}$$    
    ou, equivalentemente,  $$\;\inf\;\{q^\top (\sigma,x)\}\;$$  sendo  $$\,q \equiv (\lambda, -\mu)$$
- restrições lineares:
                            $$\left\{\begin{array}{rcl} \mathbf{1}_n^\top x + r & = & 1   \\ -x  + s &=& 0  \\ -\sigma + t & = & 0 \\ -G\,x + z & = & 0 \end{array}\right.$$  
- restrições cónicas:
                              $$\left\{\; r\in \mathbf{0} \quad,\quad s \in \mathbb{R}^n_+ \quad,\quad (t,z)  \in \mathcal{K}^\text{soc}_{n+1}  \;\right\}$$

Desta forma separamos completamente as variáveis de decisão, aquelas que aparecem no critério de optimização, das variáveis “slack”, aquelas que aparecem nas restrições cónicas. 

**Atenção:** este problema minimiza $$\;\lambda\,\sigma-\mu^\top x\;$$, com $$\;\sigma=\sqrt{x^\top Q\,x}\;$$  (desvio-padrão), e não $$\;\tfrac12\,x^\top Q\,x-\gamma\,\mu^\top x\;$$ (variância). As duas formulações percorrem a mesma fronteira eficiente, mas **não** são equivalentes para o mesmo valor do parâmetro: comparando as condições de optimalidade, as soluções coincidem quando $$\;\lambda=\sigma^\star/\gamma\;$$ , relação que depende da própria solução. Note-se ainda que, nesta secção, $$\;\gamma\,$$ é o peso do retorno e não o limite de risco usado na secção “O problema do portfolio”.

Em notação simbólica o problema pode ser descrito numa sintaxe que emule a linguagem matemática que aqui usamos. Em notação matricial é necessário descrever todas as entidades aqui usadas por vectores ou matrizes e todas as restrições lineares por operações de álgebra linear de forma a que o problema assuma forma 

                                  $$\inf\;\{\,q^\top x' \;|\; A\,x' + s' = b\;,\;\,s'\in\mathcal{K\,\}}$$

sendo $$\;x' \equiv (\sigma\,,\,x)\;$$ , $$\quad s' \equiv\,(r,s,t,z)\;$$    

As restrições lineares são determinadas pela matriz  $$\;A\in\mathbb{R}^{(2 + 2\,n)\times(1 + n)}$$ e pelo vector $$\;b\in\mathbb{R}^{2+2n}$$  definidos por blocos

    
                           $$A\;\equiv\;$$     $$\left(\begin{array}{cc} 0 & \mathsf{1}_{n}^\top\\ \\  \mathbf{0}_n & -\mathsf{Id}_{n}\\ \\ -1 & \mathbf{0}_n^\top \\ \\ \mathbf{0}_n & -G \end{array}\right)\qquad$$$$\quad b \equiv \begin{pmatrix} 1 \\ \\ \mathbf{0}_{n} \\ \\ 0 \\ \\ \mathbf{0}_{n} \end{pmatrix}$$

O cone $$\,\mathcal{K}\,$$  é o produto de três cones  $$\,\mathbf{0} \times \mathbb{R}_+^{n} \times \mathcal{K}^\text{soc}_{n+1}$$    e representa as restrições cónicas

                                          $$r = 0 \quad,\quad s \in \mathbb{R}^{n}_+\quad,\quad (t,z) \in \mathcal{K}^\text{soc}_{n+1}$$



----------

Em seguida apresenta-se implementações em [Clarabel](https://clarabel.org/stable/) destes dois problemas. 
A essência da interface Clarabel é  o facto de os problemas serem descritos de forma puramente matricial usando a representação KKT. Nomeadamente em nenhum momento é feita uma declaração específica de variáveis e toda a descrição é feita em termos das matrizes  constantes$$\,P,A\,$$ , dos vectores constantes $$\,b\,,\,q\,$$ e dos cones $$\,\mathcal{K}\,$$.



    import numpy as np
    from numpy.random import rand
    import scipy.sparse as sp
    from time import time
    import  clarabel
    # parametros
    n = 100           # dimensão do vector de decisão
    ZeroP = lambda n: sp.csc_matrix((n, n))      # matriz nula esparsa n x n
    ZeroC = lambda n: sp.csc_matrix(np.zeros(n).reshape((n,1)))
    lamb  = 1.0
    gamma = 1.0
    # Gerar sdp "Q"  ou a sua factorização de Cholesky "G"
    def QG(n, chy=False,  band=3, beta=0.1):
        G = np.identity(n) + sum([(beta**d) * np.diag(rand(n - d),k=d) for d in range(1,band+1)])
        if chy: return sp.triu(sp.csc_array(G)).tocsc()
        return sp.triu(sp.csc_array(G.T @ G)).tocsc()
    
    # Call solver
    def call(P, q,A,b,cones): 
        settings = clarabel.DefaultSettings() 
        settings.verbose = False
        solver = clarabel.DefaultSolver(P,q,A,b,cones,settings)
        solution = solver.solve()   # o Clarabel NÃO lança excepções: o resultado vem em solution.status
        if solution.status != clarabel.SolverStatus.Solved:
            print(f"Sem solução óptima: {solution.status}")   # p.ex. PrimalInfeasible, DualInfeasible
        return solution   # solution.x (primal), solution.z (dual), solution.s (slacks)
    
    ## 1º Problema
    #Objectivos quadráticos, restrições lineares 
    
    # Critério de optimização
    start = time()
    G = QG(n, chy=True); P = sp.triu(G.T @ G).tocsc()  # o MESMO Q = G'G nos dois problemas; o Clarabel minimiza (1/2) x'Px + q'x, logo P = Q (e não 0.5*Q)
    print(f"QG generation time = {1000*(time()-start):g} msec")
       
    mu = rand(n); q = -gamma * mu      # retornos esperados (os mesmos nos dois problemas)
    # Restrição de igualdade 
    Aeq = sp.csc_matrix([1.0]*n)
    beq = np.array([1.0])
    Annc = -sp.identity(n)
    bnnc = np.zeros(n)
    A = sp.vstack([Aeq, Annc]).tocsc()
    b = np.concatenate([beq, bnnc])
    # cones
    cones = [clarabel.ZeroConeT(1), clarabel.NonnegativeConeT(n)]
    #call
    call(P,q,A,b,cones)
    
    # 2º Problema
    #Objetivos lineares, restrições quadráticas
    
    # ajuste dos parâmetros
    
    start = time()
    # G já foi gerado no 1º problema: NÃO gerar outro, senão Q seria diferente
    print(f"QG generation time = {1000*(time()-start):g} msec")
    P = ZeroP(n+1)
    q = np.concatenate([np.array([lamb]), -mu])
    id_ = sp.identity(n, format="csc")
    one_ = sp.csc_matrix([1.0]*n)
    zero_ = sp.csc_matrix((1, n))
    A = sp.block_array([[[0], one_], [ZeroC(n), -id_], [[-1], zero_], [ZeroC(n), -G]]).tocsc()
    b = np.concatenate([np.array([1.0]),  np.zeros(2*n+1)])
    #cones
    cones = [clarabel.ZeroConeT(1), clarabel.NonnegativeConeT(n), clarabel.SecondOrderConeT(n+1)]
    #call
    call(P,q,A,b,cones)
    
    

A alternativa é usar  um “wrapper” que permite uma descrição simbólica do problema; nomeadamente, tal como estamos habituados a fazer com outros “solvers”, através da introdução de  variáveis que permitam criar as  expressões e relações que definem o problema.

O “wrapper” que parece ser mais apropriado é o  [CVXPY](https://www.cvxpy.org).  Este software é orientado a problemas mais gerais de “optimização convexa” da qual a “optimização cónica” é um caso particular. 
É um “wrapper” que permite usar vários “solvers”. Nas versões recentes usa o [Clarabel](https://clarabel.org/stable/) por omissão em problemas cónicos, mas num QP pode escolher o OSQP (se estiver instalado); convém por isso indicar explicitamente `prob.solve(solver=cvx.CLARABEL)`.
Essencialmente o CVXPY transforma uma descrição simbólica do problema numa notação puramente matricial que submete ao “solver” e, em seguida, recolhe os resultados e interpreta-os também de forma simbólica.
O exemplo do problema do “portfolio” que vamos apresentar corresponde apenas ao 1º problema; isto é, objectivos quadráticos e restrições lineares.


    import numpy as np
    from numpy.random import randn
    import cvxpy as cvx
    
    #Problema
    n = 1000
    # Gerar Q: A'A é "positive semi-definite" por construção
    A = randn(n, n)
    Q = cvx.psd_wrap(A.T @ A)   # psd_wrap não verifica nada: apenas declara Q como PSD
    
    q = randn(n)            
    a = np.ones(n)
    x = cvx.Variable(n)                         # variável de decisão
    obj = 0.5*cvx.quad_form(x, Q) - (q.T @ x)   # objectivo a minimizar (q faz o papel de γμ)
    res = [a.T @ x == 1, x >= 0]                # restrições
    prob = cvx.Problem(cvx.Minimize(obj), res)  # construção do problema
    
    # obtém a solução e imprime o tipo de solução obtida
    prob.solve(solver=cvx.CLARABEL)   # sem isto, num QP o CVXPY escolhe o OSQP se estiver instalado
    print(f"status = {prob.status}") 

É interessante comparar a clareza e simplicidade desta descrição simbólica com a relativa complexidade da descrição matricial. Isto tem sempre algum custo e por isso é frequente usar a descrição simbólica na fase em que se descreve um protótipo do problema e depois reverter para a descrição matricial  quando surge a necessidade de escalar o protótipo para o problema real.

----------
# Dualidade em CO

Seja $$\,\mathcal{K}\,\subset\,\mathbb{R}^n\,$$ um cone convexo e fechado de dimensão $$\,n\,$$. 
O **cone** **dual** de $$\;\mathcal{K}\;$$, representado como  $$\;\mathcal{K}^\ast\;$$  é o domínio

                                $$\mathcal{K}^\ast\,\equiv\,\{\,z\in\mathbb{R}^n\;|\;\forall\,x\in\mathcal{K}\,\centerdot\,z^\top x \geq 0\, \}$$

O **cone polar** de ****$$\,\mathcal{K}\,$$ é definido como $$\;\mathcal{K}^\circ\equiv-\mathcal{K}^\ast\;$$$$\equiv\,\{\,z\in\mathbb{R}^n\;|\;\forall\,x\in\mathcal{K}\,\centerdot\,z^\top x \leq 0\, \}$$ .

Sendo  $$\,\mathcal{K}\,$$ convexo e fechado, prova-se (teorema bipolar) que o dual do dual $$\,(\mathcal{K}^\ast)^\ast\,$$ coincide com o cone inicial. Adicionalmente  pode-se provar :


1. O dual do cone zero $$\,\mathbf{0}^n\,$$  é  $$\,$$$$\,\mathbb{R}^n\,$$
2. O cone não-negativo $$\,\mathbb{R}^n_+\;$$, o cone de segunda ordem  $$\,\mathcal{K}_\text{soc}\,$$ e o cone semidefinido positivo $$\,\mathcal{K}_\text{sdp}\,$$  são auto-duais ; isto é, coincidem com o próprio dual.
3. O cone dual do produto de cones $$\,(\mathcal{K}_1\times\cdots\times\mathcal{K}_\kappa)^\ast\,$$  coincide com o produto dos duais  $$\,\mathcal{K}_1^\ast\times\cdots\times\mathcal{K}_\kappa^\ast$$  .

A noção de dualidade em cones vai induzir uma noção análoga em problemas de optimização construídos com tais cones. 

Considere-se o seguinte par de problemas de optimização cónica  $$\;(\mathcal{P},\mathcal{D})\,$$  em que o critério de optimização é puramente linear:

----------
- parâmetros comuns:   $$\,A\in \mathbb{R}^{m\times n}\,$$, $$\,b \in \mathbb{R}^m\,$$, $$\,c\in\mathbb{R}^n\,$$, $$\,\mathcal{K}\quad$$ sendo um cone convexo e fechado,  
- variáveis de $$\,\mathcal{P}\,$$: $$\,x\in \mathbb{R}^n\,$$ é a variável de decisão e $$\,s\in \mathbb{R}^m\,$$ é a variável “slack”
- variáveis de $$\,\mathcal{D}\,$$ : $$\,z\in \mathbb{R}^m$$ é a variável de decisão  e  $$r\in \mathbb{R}^n\,$$  é a variável “slack” 
- critério de optimização de $$\,\mathcal{P}\,$$ :  minimização de $$\,c^\top x$$
- critério de optimização de $$\,\mathcal{D}\,$$ :  maximização de $$\,-b^\top z$$$$\,$$
- restrições afins  de $$\,\mathcal{P}\,$$:  $$\;A\,x + s = b$$
- restrições afins de $$\,\mathcal{D}\,$$:  $$-A^\top z + r = c$$
- restrições cónicas  de $$\,\mathcal{P}\,$$:  $$(x,s)\,\in\,\mathbb{R}^n \times \mathcal{K}$$
- restrições cónicas de $$\,\mathcal{D}\,$$ :  $$\,(z,r)\,\in\,\mathcal{K}^\ast \times \mathbf{0}^n$$
----------

Sumariamente o 1º problema, designado  por **problema primário (“primal”),**  escreve-se como

                           $$\mathcal{P} \;\equiv\; \inf\; \{\,  c^\top x\;|\; A\,x +s = b\;,\;(x,s)\in \mathbb{R}^n\times\mathcal{K} \,\}$$

O 2º problema , designado por **problema secundário (dual)**, escreve-se como

                          $$\mathcal{D} \;\equiv\; \sup\; \{\,-b^\top z\;|\; {-A}^\top z + r = c\;,\;(z,r) \in \mathcal{K}^\ast\times \mathbb{0}^n \,\}$$


| A variante da dualidade onde os problemas têm termos quadráticos no critério de optimização é bastante mais complexa porque, neste caso, no dual de um problema KKT as variáveis que ocorrem no critério de optimização também aparecem nas restrições cónicas. Por isso é preferível transformar os problemas com objectivos quadráticos em critérios lineares à custa da introdução de variáveis auxiliares. |

A solução óptima do problema primário é  representado $$\,p^\ast\,$$ e a do problema dual é representado por $$\,d^\ast\,$$. Como sempre $$\,p^\ast = +\infty\,$$ denota a situação de problema inviável enquanto que $$\,p^\ast = -\infty\,$$ representa a situação de um problema viável mas com solução ilimitada. Quando o problema é viável e tem solução finita, então $$\,p^\ast = c^\top x^\ast\,$$  sendo $$\,x^\ast\,$$ o valor optimo da variável de decisão e sendo  $$\,s^\ast = b - A x^\ast\,$$ o valor optimo da variável “slack”.
No problema dual, dado que é um problema de maximização, a situação é inversa: $$\,d^\ast = -\infty\,$$ indica que o problema é  inviável enquanto que $$\,d^\ast = +\infty\,$$ indica uma situação em que o problema é viável mas tem solução ilimitada. A terceira hipótese (solução viável finita) tem-se $$\,d^\ast = -b^\top z^\ast\,$$ sendo $$\,z^\ast\,$$ o valor optimo da variável de decisão $$\,z\,$$ e sendo $$\,r^\ast=0\,$$ o valor optimo da variável “slack”.

**1º resultado: teorema da dualidade fraca**
Verifica-se sempre $$\,d^\ast \leq p^\ast$$.

**2º resultado: teorema da dualidade forte**
Verifica-se $$\,d^\ast = p^\ast\,$$ (dualidade forte) se e só se  $$\,(s^\ast)^\top z^\ast\,=\,0$$


Note-se que as restrições dos problemas forçam a que seja
        $$(z^\ast)^\top s^\ast\,=\, (z^\ast)^\top (b - A\,x^\ast) \,=\, (z^\ast)^\top b + (-A^\top z^\ast)^\top x^\ast \,=\, b^\top z^\ast + c^\top x^\ast\,=\,p^\ast - d^\ast$$
        
A quantidade $$\,p^\ast - d^\ast\,$$  designa-se por “duality gap” . O 1º resultado diz-nos que essa quantidade é sempre não-negativa e que, com dualidade forte, deve ser nula.


**Condição de Slater**
O 2º resultado (acima) pressupõe que as soluções óptimas $$\,x^\star\,$$  e $$\,z^\star\,$$ existem, o que nem sempre acontece. Ao contrário do que sucede em LP, em optimização cónica genérica podem ocorrer duas patologias mesmo quando ambos os problemas são viáveis: um “duality gap” estritamente positivo ($$\,d^\star < p^\star\,$$), ou um valor óptimo finito que não é atingido por nenhum ponto viável. A condição de Slater é a hipótese que exclui estas patologias.

Diz-se que o problema primário $$\,P\,$$ verifica a **condição de Slater** (ou que é *estritamente viável*) quando existe  $$\,\bar{x} \in \mathbb{R}^n$$ tal que $$\,\bar{s} \equiv b - A\bar{x} \in\mathcal{K}_\text{int}\,$$

sendo $$\;\mathcal{K}_\text{int}$$ o interior do cone. Não basta que $$\,\bar{s}\,$$ pertença ao cone: tem de estar no seu interior. Nos cones clássicos isto significa:

- em  $$\mathbb{R}^n_+$$  : $$\;\bar{s}_i > 0\;$$ para todo $$\,i$$.
- em $$\;K^{soc}_n\;$$ : $$\;\bar{t} > \lVert \bar{z} \rVert$$  (desigualdade estrita);
- em $$\;K^{sdp}_n\;$$ : $$\;\bar{S} \succ 0$$ (definida positiva e não apenas semidefinida).

Analogamente, o problema dual $$\,D\,$$ verifica a condição de Slater quando existe $$\;\bar{z} \in K^\star_\text{int}\;$$ tal que $$\;-A^\top \bar{z} = c\;$$.

**Teorema (dualidade forte sob a condição de Slater)**:

- Se $$\,P\,$$ verifica a condição de Slater e $$\,p^\star\,$$ é finito, então  $$\;d^\star = p^\star\;$$ e o problema dual tem solução óptima  $$\,z^\star\;$$ (o supremo é atingido).
- Se $$\,D\,$$ verifica a condição de Slater e $$\,d^\star\,$$ é finito, então $$\,p^\star = d^\star\,$$ e o problema primário tem solução óptima $$\,x^\star\,$$.
- Se ambos verificam a condição de Slater, ambos têm soluções óptimas, $$\;p^\star = d^\star\,$$ e verifica-se a complementaridade $$\;(s^\star)^\top z^\star = 0\;$$ do 2º resultado (ver acima).

**Cones poliédricos**: o cone zero $$\,\mathbf{0}_n\,$$ tem interior vazio, pelo que, tomada à letra, a condição de Slater nunca se verificaria num modelo KKT com restrições de igualdade. A versão refinada da condição exige interior estrito apenas nas componentes do cone que não são poliédricas :$$\,K^{soc}\,,\,K^{sdp}\,,\,K^{pow}_\alpha\,,\,K^{exp}\,$$ .  Nas componentes poliédricas ($$\mathbf{0}_n\;\text{e}\;\mathbb{R}^n_+$$) basta a viabilidade. Em particular, em LP todos os cones são poliédricos e a dualidade forte verifica-se sempre que o problema é viável e $$\,p^\star\,$$ é finito.

**Contra-exemplo** (Vandenberghe e Boyd): sem a condição de Slater o “duality gap” pode ser positivo. Considere-se o problema SDP

                    $$\inf \lbrace x_1 \mid X(x) \succeq 0 \rbrace$$      com            $$X(x) \equiv \begin{pmatrix} 0 & x_1 & 0 \cr x_1 & x_2 & 0 \cr 0 & 0 & x_1 + 1 \end{pmatrix}$$

Como o elemento $$(1,1)\,$$  de $$\;X(x)\;$$ é nulo, a semi-definição positiva obriga a $$\,x_1 = 0\;$$ e portanto $$\,p^\star = 0\;$$ . Nenhum ponto viável verifica $$\;X(x) \succ 0\;$$, pelo que a condição de Slater falha. Calculando o dual obtém-se $$\;d^\star = -1\;$$: existe um “duality gap” igual a $$\,1\,$$, apesar de ambos os problemas serem viáveis.

**Exemplo** (um SDP pequeno em que a condição de Slater se verifica): considere-se o problema

                                             $$\inf \left\{x + y \;|\; \begin{pmatrix} x & 1 \\ 1 & y \end{pmatrix}\succeq 0\,\right\}$$

  
A matriz simétrica 2×2 é semidefinida positiva se e só se $$\,(x\geq 0)\,\land\,(y \geq 0)\,\land\,(x\cdot y \geq 1);$$. O domínio viável é a região convexa acima do ramo da hipérbole $$\,x\cdot y = 1\;$$no 1º quadrante e o mínimo é atingido em $$\, x = y = 1\,$$, com valor óptimo 2.

Na forma cónica padrão, com $$\;X \in \mathcal{S}^2_+\;$$, o problema primário escreve-se 

                           $$\inf \left\{\,\langle C,X\rangle \;|\;\langle A,X\rangle\,=\,b\;,\;X \succeq 0 \;\right\}$$
        

com $$\,C = \mathbf{1}_2\;,\; A = \begin{pmatrix} 0 & {1}/2 \\ {1}/2 & 0 \end{pmatrix}$$ e  $$\,b=1\,$$.  O dual é  $$\;\sup \{ b\cdot y \,|\; C-y\,A\succeq 0 \,\}$$ .
Como os valores próprios de $$\;\mathbf{1}_2 -y\,A\;$$ são $$\;1 \pm y/2\;$$, a restrição equivale a $$\;|y| \leq 2\;$$ e o óptimo dual é  $$\,y^\star = 2\;$$.

Ao contrário do contra-exemplo anterior, aqui ambos os problemas verificam a condição de Slater: $$\; X\,=\,\begin{pmatrix} 2 &1 \\ 1 & 2\end{pmatrix}\succ 0\;$$  é estritamente viável no primário e $$\,y=0\,$$ produz  $$\;C - y\,A\;=\;C\;=\;\mathbf{1}_2 \succ 0\;$$ no dual. Por isso não há “duality gap”: p *= d* = 2.


    import cvxpy as cvx
    import numpy as np
    
    X = cvx.Variable((2, 2), symmetric=True)
    C = np.eye(2)
    A = np.array([[0, 0.5], [0.5, 0]])
    
    r_eq  = cvx.trace(A @ X) == 1     # equivale a X[0,1] = 1
    r_psd = X >> 0                    # cone SDP
    
    prob = cvx.Problem(cvx.Minimize(cvx.trace(C @ X)), [r_eq, r_psd])
    prob.solve(solver=cvx.CLARABEL)
    
    print("p* =", round(prob.value, 4))              # 2
    print("X* =\n", np.round(X.value, 4))            # [[1,1],[1,1]]
    print("y* =", round(-r_eq.dual_value, 4))        # 2 (o CVXPY usa o sinal oposto)
    print("Z* =\n", np.round(r_psd.dual_value, 4))   # [[1,-1],[-1,1]]


**No problema do portfolio**:

- Na formulação de Markowitz com objectivo quadrático só intervêm os cones $$\;\mathbf{0} \times \mathbb{R}^n_+\;$$ que são poliédricos; basta existir um portfolio viável, por exemplo $$\;\bar{x} = \tfrac{1}{n}\mathbf{1}$$.
- Na formulação com o cone de 2ª ordem  e o risco limitado por $$\,\gamma\,$$,  o ponto 
                            $$\;\bar{x} = \tfrac{1}{n}\mathbf{1} \quad,\quad\bar{t} = \gamma\quad,\quad\bar{z} = G\bar{x}$$  
    é estritamente viável se e só se $$\;\gamma > \lVert G\bar{x} \rVert\;$$ . Se $$\,\gamma\,$$  for demasiado pequeno (mais exactamente, $$\,\gamma \leq \min \|G\,x\|\;$$ sobre o simplex) a condição de Slater falha e o “solver” pode reportar soluções imprecisas; aliás o problema é inviável.

Na prática a condição pode ser testada maximizando a folga $$\;\varepsilon\;$$ na restrição cónica (com $$\,G\,$$ e $$\gamma$$ definidos como atrás):


    import cvxpy as cvx
    gamma = 1
    eps = cvx.Variable()
    x = cvx.Variable(n)
    t = cvx.Variable()
    cons = [cvx.sum(x) == 1, x >= 0,
            t <= gamma,
            t - cvx.norm(G @ x) >= eps]   # folga estrita no SOC
    cvx.Problem(cvx.Maximize(eps), cons + [eps <= 1]).solve()
    print("Slater verificada" if eps.value > 1e-8 else "Slater falha")


**Certificado de correcção e problema combinado**

Estes resultados pressupõem que os valores de $$\,(p^\ast,x^\ast)\,$$ e  $$\,(d^\ast,z^\ast)\,$$ foram calculados resolvendo separadamente o problema primário e o problema secundário. Nestas circunstâncias determina-se  $$\,s^\ast = b\,{-A}\,x^\ast\,$$ e testa-se a condição $$\,$$$$\,{s^\ast}^\top z^\ast\,=\,0\;$$; a verificação da condição serve como teste da correção das soluções. Por isso o valor $$\,z^\ast\,$$ designa-se  como *certificado*  da correção.

A alternativa é resolver conjuntamente os dois problemas com o objectivo de minimizar o “duality gap”. Temos assim de criar um terceiro problema $$\;\mathcal{C}\;$$(“combined”) que junta a informação de ambos os problemas primário e dual  num problema de viabilidade.


----------
- parâmetros:   $$\,A\in \mathbb{R}^{m\times n}\,$$, $$\,b \in \mathbb{R}^m\,$$, $$\,c\in\mathbb{R}^n\,$$, $$\,\mathcal{K}\,$$ um cone convexo e fechado.
- variáveis : $$\,(x,z,s)\in \mathbb{R}^{n+m+m}\,$$ é a variável de decisão combinada 
- critério de viabilidade:  minimização de $$\,s^\top z$$ e verificação que o mínimo é $$\,0\,$$
- restrições afins:
            $$\left\{\begin{array}{rcl} c^\top x + b^\top z &=& 0 \\ A\,x + s &=& b \\ {-A}^\top\,z &=& c\end{array}\right.$$
- restrições cónicas:  $$(z,s)\,\in\,\mathcal{K}^\ast \times \mathcal{K}$$


            $$\mathcal{C}\;\equiv\;\inf_{x,z,s}\;\{\,s^\top z\;|\;c^\top x + b^\top z =0\,,\,A\,x+s = b\,,\,{-A}^\top z = c\;,\,(z,s)\in\mathcal{K}^\ast\times\mathcal{K} \,\}$$
----------

Este problema é inviável caso algum dos problemas primário ou secundário seja inviável ou ainda quando não se verificar a dualidade forte ou o óptimo não for atingido. Note-se que, pela identidade anterior, a restrição $$\;c^\top x+b^\top z=0\;$$ já obriga a $$\;s^\top z=p-d=0\;$$: o critério é constante no domínio viável e $$\;\mathcal{C}\;$$ é, um **problema de viabilidade cónica** (convexo). 
A dificuldade prática ocorre quando $$\;\mathcal{C}\;$$ for inviável:  não se sabe se isso se deve à inviabilidade de $$\,\mathcal{P}\,$$, à inviabilidade de $$\,\mathcal{D}\,$$ ou à falta de dualidade forte.
Por isso os melhores algoritmos de optimização partem deste modelo modificando-o de vários modos a fim de o poder resolver; o Clarabel, por exemplo, usa o chamado *homogeneous self-dual embedding*, que devolve ou uma solução óptima (primal e dual) ou um certificado de inviabilidade. Ver o documento sobre `Clarabel` na [diretoria da disciplina](/scl/fo/l605hphsi8cjn5t2f9q3w/AG2v1gwxeS6A10S8R0u9zNU?rlkey=cmvlhm7mftwgpwwl3g82ck44b&st=iqx9ea5y&dl=0).

Estes detalhes de resolução saem fora dos objectivos da disciplina e aqui estamos mais motivados para o uso dessas ferramentas. É importante frisar, no entanto, que a resolução do problema combinado fornece (quando existe solução óptima) não só o valor óptimo $$\,x^\ast\,$$ como o certificado de correção $$\,z^\ast\,$$.



----------


# Considerações sobre o uso da CO

Note-se que a exposição sobre os problemas de optimização cónica não faz distinção entre os cones convexos fechados e simétricos ($$\,\mathbb{R}_+^n\,,\,\mathcal{K}^\text{soc}\,,\,\mathcal{K}^\text{sdp}\,$$)  de cones convexos fechados que não são simétricos. 
A distinção foi feita apenas em termos da eficiência computacional, mas convém precisá-la: os cones simétricos garantem resoluções polinomiais, e os cones não-simétricos mais usados (potência e exponencial) também são resolvidos em tempo polinomial por métodos de pontos interiores. Existem, no entanto, cones convexos fechados (por exemplo o cone copositivo) que conduzem a problemas NP-difíceis.
Isto não significa porém que não exista a necessidade  de recorrer a outros tipos de cones — que não os três “clássicos” — pagando, obviamente, o preço do eventual acréscimo de complexidade.


| A [seguinte página](https://docs.mosek.com/cheatsheets/conic.pdf) contém um resumo dos vários cones utilizados no Mosek ; o Clarabel suporta a maior parte deles (zero, não-negativo, SOC, exponencial, potência, potência generalizado e SDP), mas não tem RSOC nativo e ordena de outro modo as componentes do cone exponencial. |



## Power Cone

O “power cone” definido por um parâmetro real $$\,0 <\alpha < 1\,$$ é definido em $$\,\mathbb{R}^{3}\,$$ como

                          $$\mathcal{K}^\text{pow}_\alpha\;\equiv\;$$ $$\{\,x\in\mathbb{R}^3\;|\; x_1^\alpha\,x_2^{1-\alpha}\,\geq\,|x_3|\;,\;x_1,x_2 \geq 0\,\}$$


| Note-se que é possível estender o cone para  $$\,\mathbb{}\mathbb{R}^n\,$$, com $$\,n> 3\,$$, introduzindo uma variável $$\,z\,$$ e as relações<br><br>                                      $$\left\{\begin{array}{rcl} x_1^\alpha x_2^{1-\alpha} & \geq& |z| \\ z &\geq& \|(x_3,\cdots,x_n)\| \\ x_1,x_2 &\geq& 0\end{array}\right.$$<br><br>Portanto um “power cone” genérico em $$\,\mathbb{R}^n\,$$ constrói-se juntando em “power cone” em $$\,\mathbb{R^3}\,$$ com um cone de 2ª ordem em $$\,\mathbb{R}^{n-1}\,$$.<br><br>Muitas restrições podem-se escrever na forma de um “power cone”.  Por exemplo,  com $$\,p\,$$ um racional,  a restrição $$\,z \geq x^p\,$$ pode ser identificada com um vários cones dependendo do valor de $$\,p\,$$:<br><br>- Para $$p>1\,$$ e $$\,z\geq 0\,$$ a restrição $$\;z \geq x^p\,$$   é equivalente a $$\,$$$$\,z^{1/p} \geq |x|\,$$ que, por seu turno, é equivalente a <br><br>                                                                  $$(z,1,x) \in \mathcal{K}^\text{pow}_{1/p}$$<br><br>- Para $$\,0 < p < 1\,$$ e $$\,x \geq 0\,$$  a restrição $$\,z \leq x^p\,$$ é equivalente a<br><br>                                                                  $$(x,1,z) \in \mathcal{K}^\text{pow}_{p}$$<br><br>- Para $$\,p < 0\;$$ e $$\,x>0\,$$  a restrição $$\,z \geq x^p\,$$ escreve-se  como<br><br>                                                             $$z^{1/(1-p)}\,x^{-p/(1-p)} \geq 1 \quad\equiv\quad (z,x,1) \in \mathcal{K}^\text{pow}_{1/(1-p)}$$<br>                                                             <br>Na [página seguinte](https://docs.mosek.com/modeling-cookbook/powo.html) são apresentados muito mais exemplos de restrições modeladas pelo “power cone”. |


**Nota sobre os exemplos.** No caso $$p>1$$ o que se modela é $$z\geq|x|^p$$, que só coincide com $$z\geq x^p$$ quando $$x\geq 0$$. No caso $$0<p<1$$ modela-se $$|z|\leq x^p$$, i.e. $$-x^p\leq z\leq x^p$$; isto basta quando $$z$$ é maximizado (hipografo de uma função côncava), mas acrescenta a restrição $$z\geq -x^p$$, que não estava no enunciado. A convenção $$\mathcal{K}^\text{pow}_\alpha=\{x\mid x_1^\alpha x_2^{1-\alpha}\geq|x_3|\}$$ é a mesma no Mosek e no Clarabel (`PowerConeT(alpha)`).

**Exemplo**
No problema do “portfolio”  com $$\;n\;$$ investimentos, o retorno ao investimento, que é um objectivo a maximizar, é modelado por uma função linear $$\,r^\top x\,$$ . O vector  $$\,r\,$$ é  constante e denota os vários retornos expectáveis de cada um dos investimentos por unidade de investimento. Aqui  $$\,r_i\,$$é o retorno expectável por unidade de investimento no item $$i$$-ésimo e é sempre constante. 

Num modelo mais realista a quantidade de investimento acaba por afectar o retorno expectável e tende a decrescer com o aumento do valor investido. Por isso uma melhoria no modelo  passa por considerar o retorno no $$i$$-ésimo item com um investimento $$\,x_i\,$$ pelo valor

                           $$\,r_i\,x_i - d_i\,x_i^{\beta_i}\,$$  $$\qquad$$com $$d_i >0\;$$,$$\;\beta_i > 1$$ 

Introduzindo variáveis $$\,z_i\,$$   pode-se acrescentar uma restrição da forma “power cone”

                                           $$\,z_i^{1/\beta_i} \geq |x_i|$$       para cada $$\;i=1..n$$

Pode-se assim definir  o critério a maximizar   como a expressão linear  $$\;\sum_{i=1}^n\,r_i\,x_i - d_i\,z_i\,$$  e acrescentar $$\,n\,$$ restrições do tipo cone de potência

                                $$(z_i,1,x_i)\,\in\,\mathcal{K}^\text{pow}_{1/\beta_i}\qquad\text{para}\quad i=1..n$$


## Cone Exponencial

O cone exponencial  é também definido em $$\;\mathbb{R}^3\;$$ como 

                            $$\mathcal{K}^\text{exp}\;\equiv\;$$ $$\mathrm{cl}\,\left\{\,x\in\mathbb{R}^3\;|\; x_1/x_2 \geq  {e^{x_3/x_2}} \,,\, x_1,x_2 >0 \,\right\}$$
| Para qualquer subconjunto $$\,\Omega\subseteq \mathbb{R}^n\,$$ represento por $$\;\mathrm{cl}\,\Omega\;$$ o seu **fecho** ; isto é, o conjunto formado pelos limites de todas as sequências em $$\;\Omega\;$$ que sejam convergentes em $$\;\mathbb{R}^n\;$$. |

O cone exponencial tem muitas aplicações em restrições que envolvem logaritmos; de facto a relação acima pode-se escrever também como

                                $$\log(x_1/x_2)\,\geq x_3/x_2$$

Na [seguinte página](https://docs.mosek.com/modeling-cookbook/expo.html) são apresentados muitos exemplos de restrições que podem ser modelados pelo cone exponencial.

**Atenção à ordem das componentes.** A definição acima segue a convenção do Mosek, $$x_1\geq x_2\,e^{x_3/x_2}$$. O Clarabel (`ExponentialConeT()`) usa a ordem inversa: $$(u,v,w)\in\mathcal{K}^\text{exp}_\text{Clarabel}\Leftrightarrow  v\,e^{u/v}\leq w,\ v>0$$ (mais o fecho). Assim $$(x_1,x_2,x_3)$$ no Mosek corresponde a $$(x_3,x_2,x_1)$$ no Clarabel; quem usa o CVXPY não tem de se preocupar com isto, porque o “wrapper” faz a conversão.



## Dualidade em $$\,\mathcal{K}^\text{pow}_\alpha\;$$ e $$\,\mathcal{K}^\text{exp}$$

Quando introduzimos dualidade na representação KKT,   definimos o **problema primário (“primal”)**  como

                           $$\mathcal{P} \;\equiv\; \inf\; \{\,  c^\top x\;|\; A\,x +s = b\;,\;(x,s)\in \mathbb{R}^n\times\mathcal{K} \,\}$$

sendo $$\,\mathcal{K}\,$$ um qualquer cone fechado e convexo . 
Definimos também o **problema secundário (dual)**  como

                          $$\mathcal{D} \;\equiv\; \sup\; \{\,-b^\top z\;|\; {-A}^\top z + r = c\;,\;(z,r) \in \mathcal{K}^\ast\times \mathbb{0}^n \,\}$$

sendo $$\,\mathcal{K}^\ast\,$$ o cone dual de $$\,\mathcal{K}\,$$.

Quando $$\,\mathcal{K}\,$$ é um dos cones $$\,\mathbb{R}^n_+\,,\,\mathcal{K}^\text{soc}_n\,,\,\mathcal{K}_n^\text{sdp}\;$$ o dual do cone coincide com o próprio cone. Sabemos também que o dual do cone zero $$\,\mathbf{0}^n\,$$ coincide com $$\,\mathbb{R}^n\,$$. Falta discutir a dualidade nestas duas classes $$\,\mathcal{K}^\text{pow}_\alpha\;$$ e $$\,\mathcal{K}^\text{exp}$$.

Prova-se que 

- O dual do cone potência em $$\,\mathbb{R}^3\,$$ é o cone 
                            $$(\mathcal{K}^\text{pow}_\alpha)^\ast \;\equiv\;\left\{\,y\in \mathbb{R}^3\;|\;(\frac{\large y_1}{\large \alpha}\,,\, \frac{\large y_2}{\large 1-\alpha}\,,\,y_3)\,\in\,\mathcal{K}^\text{pow}_\alpha\,\right\}$$
                            
- O dual do cone exponencial em $$\,\mathbb{R}^3\;$$ é o cone 
                    $$(\mathcal{K}^\text{exp})^\ast\;\equiv\;\mathrm{cl}\,\left\{ y\in\mathbb{R}^3\;|\; y_1 \geq -y_3\,e^{y_2/y_3 - 1}\,,\, y_1>0\,,\,y_3 < 0  \right\}$$



## Problema do portfolio com partilha de risco (“risk parity portfolio”)

Voltando ao problema do portfolio na formulação de Markowitz  vimos que a característica essencial é a forma como o objectivo de optimização se decompõe numa componente de risco  $$\,\mathcal{R}(x)\,\equiv\,\frac{1}2 x^\top Q\,x\;$$, que se pretende minimizar, e numa componente de retorno $$\;r(x)\equiv \mu^\top x\;$$ que se pretende maximizar. 
O problema original pode ser escrito como 

                                $$\quad \inf\;\{\,\mathcal{R}(x)-\gamma\,r(x)\;|\;\mathsf{1}^\top x  = 1\;,\;x\in \mathbb{R}_+^{n}\;\}$$

A experiência provou que este modelo é demasiado simples para descrever realisticamente situações concretas. Isto porque os parâmetros $$\,Q,\mu\,$$ são difíceis de extrair com precisão das situações concretas e a solução ótima $$\,x\,$$ é muito sensível a pequenas variações nos parâmetros .

Mas o principal problema com este modelo tem a ver com a chamada *diversificação do risco*. Este problema surge porque, mesmo mantendo um risco global $$\,\mathcal{R}\,$$ controlado,  podem existir investimentos onde o risco está exageradamente concentrado. 

A solução consiste numa mudança de estratégia na formulação do objectivo: em alternativa ao retorno $$\,r(x)\,$$ no objetivo de optimização, pretende-se controlar a distribuição do risco pelos vários investimentos de modo a que o risco global $$\,\mathcal{R}(x)\,$$ seja igualmente disperso por todos eles. Ou mais exatamente, em vez de distribuir capital $$\,x_i\,$$ pelos vários investimentos, o investidor vai distribuir risco. Esta estratégia é designada por “**risk parity”** e o problema a ela associado designa-se por **“risk parity portfolio” (RPP)**.

Para definir a estratégia usada no RPP vamos considerar a quantidade 

                                $$\;\varphi(x)\,\equiv\,\sqrt{\mathcal{R}(x)}\,$$  

como uma medida da *volatilidade relativa*  global do investimento e, para cada $$\,i\,$$, a derivada normalizada

                                       $$\varphi_i(x)' \,\equiv\,(\partial\varphi(x)/\partial x_i)/\varphi(x)\;$$   

como uma medida da sensibilidade da volatilidade $$\,\varphi(x)\,$$ a variações no investimento $$\,x_i\,$$. 
Prova-se (usando o teorema de Euler das funções homogéneas) que

    - Para qualquer função de risco homogénea de grau 2 (i.e. com φ homogénea de grau 1), como é o caso de $$\,\mathcal{R}(x)\,$$  verifica-se sempre
                                              $$\sum_i\,x_i\,\varphi_i(x)'\;=\; 1$$
                                
    - Quando $$\,$$$$\,\varphi(x)\,\equiv$$  $$\,\sqrt{x^\top Q\,x}\;$$ tem-se
                                  $$\;\varphi_i(x)'\,\;=\;\,(Q\,x)_i/\varphi(x)^2\;=\;(Q\,x)_i/(x^\top Q\,x)$$

O objectivo do problema RPP é o de escolher uma política de distribuição do risco determinada por  um vector de risco $$\,\mathsf{b}\,=\,(b_1,b_2,\cdots,b_n)\,$$  que verifica $$\;\mathsf{b}\in\mathbb{R}_+^n\;$$ e  $$\,$$$$\,\sum_i\,b_i = 1\,$$. (Exige-se bᵢ > 0 para todo i, necessário para o logaritmo e para a exactidão da relaxação adiante; supõe-se também Q ≻ 0.) O problema RPP consiste em determinar $$\,x\,$$ que verifica as restrições

                                    $$\left\{\,x\in\mathbb{R}^n_+\;,\;x_i\,\varphi_i(x)'\,=\,b_i\quad\text{para todo}\quad i=1..n\,\right\}$$

Este problema pode ser reformulado normalizando as variáveis $$\,x_i\,$$ pela volatilidade global $$\,\varphi(x) = \sqrt{x^\top Q x}\;$$ , i.e. dividindo por $$\,\varphi(x)\,$$ e não por $$\,\varphi(x)^2\,$$. Para isso defino novas variáveis $$\,z_i\,\equiv\,x_i/\sqrt{x^\top Q\,x}\,$$  e, desta forma, cada restrição $$\;x_i\,\varphi_i(x)' = b_i\,$$  transforma-se em


                            $$\left\{\,z_i \geq 0\;,\;z_i\,(Q\,z)_i \,=\,b_i\quad\text{para todo}\quad i = 1..n\,\right\}$$   
                    

Se for possível calcular os investimentos normalizados $$\,z_i\,$$, então  os investimentos não-normalizados $$\;x_i\;$$ recuperam-se como    $$\,x_i\,=\,z_i/(\sum_k\,z_k)\,$$

                                

O problema de determinar o vector $$\,z\,$$ pode ser resolvido usando várias abordagens. Uma delas baseia-se na introdução de uma nova  variável  $$\,t\in \mathbb{R}^n\,$$ relacionada com $$\;z\;$$através de restrições

                                 $$t_i \;=\; \log(z_i)\quad\text{para todo}\quad i = 1..n$$

A solução deste sistema de equações equivale (ver nota seguinte) ao problema de minimização

                            $$\inf_{z,t}\;\left\{ \frac{1}2 z^\top Q\, z\,-\,\mathsf{b}^\top t \;|\;t_i = \log z_i \quad\text{para todo}\;i=1..n \right\}$$
                    

que, por seu turno, pode ser re-escrito como um problema de optimização cónica

                           $$\inf_{z,t}\;\left\{ \frac{1}2 z^\top Q\, z\,-\,\mathsf{b}^\top t \;|\; (z_i,1,t_i)\in\mathcal{K}^\text{exp}  \quad\text{para todo}\;i=1..n \right\}$$

Note-se que $$(z_i,1,t_i)\in\mathcal{K}^\text{exp}$$ significa $$z_i\geq e^{t_i}$$, i.e. $$t_i\leq\log z_i$$: é uma **relaxação** da igualdade $$t_i=\log z_i$$. A relaxação é exacta no óptimo porque $$b_i>0$$ e o objectivo decresce quando $$t_i$$ aumenta, pelo que o óptimo satura $$t_i=\log z_i$$. No Clarabel, por causa da ordem das componentes, o mesmo cone escreve-se $$(t_i,1,z_i)$$.

                                

Conclui-se, assim, que é possível  — usando o cone exponencial — transformar o problema RPP num  problema de optimização cónica.


| **Nota**<br><br>1. Se $$\;f(z)\;$$ é uma qualquer função real convexa e diferenciável, então os pontos onde se anula o gradiente de $$\,f(z)\,$$, isto é  $$\;\nabla f(z^\ast)=0\;$$  ,  são exactamente os seus minimizantes (os pontos onde o ínfimo é atingido). <br>2. Os ínfimos $$\,f(z)\,$$  obtêm-se quando todas as derivadas parciais $$\,\partial f(z)/\partial z_i\;$$  são iguais a zero; isto é, obtêm-se resolvendo o sistema de equações<br><br>                                                      $$(\partial f(z)/\partial z_i)_{z=z^\ast}\;=\;0\quad\text{para todo}\quad i=1..n$$<br><br>3. Neste problema a função  $$\;f(z)\;$$ é<br><br>                                      $$\;f(z) = \frac{1}2\,z^\top Q\,z - \sum_i\, b_i\,\log{z_i}$$<br><br>4. Calculando as derivadas parciais e igualando-as a zero obtemos as equações<br><br>                                         $$\partial f(z)/\partial z_i\;=\;(Q\,z)_i - b_i/z_i \;=\; 0$$    para todo      $$i=1..n$$<br><br>5. Portanto o problema de encontrar um ínfimo para $$\;f(z)\;$$ é equivalente a resolver o sistema de equações<br><br>                                             $$z_i\,(Q\,z)_i\;=\; b_i\quad\text{para todo}\quad i = 1..n$$ |

 
 Resolver RPP usando CVXPY  e Clarabel
 

    import numpy as np
    from numpy.random import rand
    import cvxpy as cvx
    from time import time
    
    n = 10
    # Gerar Q: A'A é "positive semi-definite" por construção (psd_wrap não verifica nada, apenas declara)
    start = time()
    A = rand(n, n)
    Qm = A.T @ A
    Q = cvx.psd_wrap(Qm)
    print(f"tempo de geração de Q = {1000*(time()-start):g} mseg")
    
    # coeficientes de risco
    b = rand(n) ; b = b / sum(b)  # normaliza "b" para somar 1.0
    # variáveis de decisão
    z = cvx.Variable(n)     # portfolio normalizado pela volatilidade global 
    t = cvx.Variable(n)     # no óptimo t_i = log z_i (relaxação pelo cone exponencial)  
    
    obj = 0.5*cvx.quad_form(z, Q) - (b.T @ t)       # objectivo a minimizar
    res = [cvx.exp(t) <= z]                         # restrição conica (exp)
    prob = cvx.Problem(cvx.Minimize(obj), res)      # construção do problema
    
    # obtém a solução, calcula o tempo de execução e o "portfolio"
    start_1 = time()
    prob.solve(solver=cvx.CLARABEL)
    print(f'status = {prob.status}')
    print(f'tempo de resolução = {1000 * (time() - start_1):g} mseg')
    
    # Denormalização e verificação: as contribuições relativas para o risco devem igualar b
    x = z.value / z.value.sum(); rc = x * (Qm @ x) / (x @ Qm @ x); print(f'portfolio = {x}\ncontribuições = {rc}\nb = {b}')
    

