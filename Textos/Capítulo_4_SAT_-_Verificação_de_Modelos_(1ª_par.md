# Capítulo 4 : SAT - Verificação de Modelos  (1ª parte)

# Introdução

O uso de relações de transição $$\;\mathsf{T}\;$$ na definição de um FOTS

                                    $$\;\Sigma \;\equiv\; \langle\,\mathsf{X},\, \mathsf{I},\,\mathsf{T}\,\rangle$$ 

é a forma mais flexível de exprimir o comportamento de um sistema dinâmico; este é o modelo dos *sistemas de transição de estados* com o qual se podem representar quase todos os sistemas dinâmicos *discretos*.

Existem sistemas dinâmicos que não podem ser modelados desta forma; nomeadamente os sistemas dinâmicos *contínuos*  associados a modelos físicos ou biológicos; estes são descritos, normalmente, por equações diferenciais. 

Mesmo no contexto estrito dos sistemas discretos existem duas formas de abordagem à sua descrição: a abordagem *operacional* (aka *simulação)* e a abordagem *lógica.*

Na versão “operacional” o sistema é descrito por um algoritmo cujo comportamento **simula** o do sistema. Uma tal abordagem usa, quase sempre,  uma única variável do programa **para descrever cada variável do modelo, mas como funciona por simulação, só lida com comportamentos finitos.

A abordagem “lógica” , usada neste curso, consegue descrever tanto comportamentos finitos como infinitos através da verificação da validade de certos juízos lógicos (por exemplo, se uma determinada fórmula é ou não satisfazível).  Esta é a abordagem usada neste capítulo como, em grande medida, foi a abordagem usada no capítulo anterior.

Neste capítulo vamos restringir a análise dos sistemas dinâmicos discretos a uma única técnica lógica: o chamado “SAT Model-Checking” em que toda a verificação se baseia, essencialmente, em algoritmos de SAT: toda a formulação lógica do comportamento do sistema tem de ser feita de forma a que as propriedades desse comportamento sejam verificáveis com SAT.

Os modelos lógicos de sistemas dinâmicos têm usualmente um conjunto básico de variáveis $$\;\mathsf{X}\;$$mas a descrição das relações de transição e a formulação das propriedades do comportamento exige um elevado número de cópias (“clones”)  das variáveis base. Além disso cada transição tem de prever alterações de valor em qualquer estado do sistema; isso faz com que o número de variáveis base seja, à partida, grande. Num sistema complexo o número de variáveis base e o número de “clones” de cada uma dessas variáveis, pode conduzir a um tamanho de fórmulas que tornam quase inviável a verificação SAT.

Por isso, temos de considerar formas alternativas de descrever a lógica dos sistemas dinâmicos que não requeiram “clones” das variáveis base nem requeiram uma representação global do sistema via uma única gigantesca descrição da relação de transição.  Esta abordagem baseia-se na substituição de relações de transição globais por modelos locais (“***pré-condições mais fracas”*** *e “****pós-condições mais fortes”****)* que apresentaremos num dos próximos capítulos.


# “SAT  Model-Checking” (SAT-MC)

Na continuação da análise das propriedades dinâmicas de FOTS vamos estender a análise feita no capítulo anterior derivada de comportamentos em traços infinitos.

A verificação de propriedades lógicas de sistemas dinâmicos feita  em comportamentos ilimitados cinge-se, quase sempre, a propriedades de segurança da forma $$\,\mathsf{G}\,\mathsf{P}\,$$  em que $$\,\mathsf{P}\,$$ é um predicado nas variáveis de estado do sistema.

As primeiras técnicas que vimos no Capítulo 3 e que se podem enquadrar nesta definição são as técnicas de *indução* e suas derivadas: $$k$$-*indução*.  Recordemos que a formalização destas propriedades exigia o uso de operadores de quantificação sobre as variáveis do sistema.

Por exemplo, num FOTS  $$\,\Sigma \equiv\; \langle \mathsf{X},\mathsf{init},\mathsf{trans}\rangle\,$$ a verificação de uma propriedade de segurança $$\,\mathsf{G}\, \mathsf{P}\,$$ usando indução simples é feita verificando a validade de duas fórmulas quantificadas:

    - $$\forall\,s\,\centerdot\,\mathsf{init}(s) \,\to\,\mathsf{P}(s)$$
    - $$\forall\,s, s'\,\centerdot\, \mathsf{P}(s)\,\land\,\mathsf{trans}(s,s')\,\to\,\mathsf{P}(s')$$


----------
## Verificação usando algoritmos de **SAT** 

Os “provers” SMT não conseguem verificar a validade de fórmulas quantificadas genéricas. Porém conseguem decidir se uma fórmula $$\,{P}\,$$ não quantificada e com variáveis livres $$\,x\,$$ é ou não **satisfazível** **(sat) .**

Adicionalmente, se $$\,{P}\,$$ for satisfazível, então o algoritmo de **SAT (**i.e. ****a invocação do “solver” SMT**)** também calcula *testemunhas* ou *provas* de satisfação; isto é calcula um **modelo** (ou **atribuição** de valores a variáveis) $$\,\mathfrak{m} \,\equiv\,\{x \gets \upsilon\}\,$$  tal que se verifica  $$\,\mathfrak{m} \models {P}\,$$.

Note-se que uma fórmula satisfazível pode ter vários modelos;  **SAT** é um algoritmo determinístico que produz um desses modelos. Representamos por **SAT+** o algoritmo determinístico que produz **todos** os modelos no caso em que o número de modelos é finito.

Quando o algoritmo de **SAT**  é invocado com a fórmula ****$$\,P\,$$ como argumento 
                                          $$\mathfrak{m} \;\gets \;\mathsf{SAT}(P)$$
representamos   $$\,\mathfrak{m} = \emptyset\,$$ ou por $$\,\mathfrak{m}= \bot\,$$o  caso em que a fórmula $$\,P\,$$ é insatisfazível; se $$\,P\,$$ for satisfazível  então $$\,\mathfrak{m}\,$$é um dos modelos de $$\,P\,$$.

Genericamente ****o algoritmo **SAT**  permite responder a várias questões:


1. *A fórmula* $$\,{P}\,$$ *é uma* ***tautologia***   i.e. é válido
                             $$\models \forall\,x\,\centerdot\,P\,$$
    se e só se $$\,\neg P\,$$  é **unsat**. 
    Nomeadamente,  se  $$\, \mathfrak{m} \gets \mathsf{SAT}(\neg P)\,$$  e $$\,\mathfrak{m}\neq\emptyset\,$$, então obtém-se  uma prova de que $$\,P\,$$ não é uma tautologia. 
    Provas de satisfação da negação de $$\,P\,$$ designam-se por **contra-exemplos** de $$\,P\,$$.
    
2. *A fórmula* $$\,P\,\to\,Q\,$$ *é uma* ***tautologia***, i.e. é válido
                            $$\models\,\forall\,x\,\centerdot\,P\to Q$$ 
    se e só se $$\,P\land \neg Q\,$$ é **unsat**. 
    Nomeadamente, se $$\;\mathfrak{m} \,\gets\,\mathbf{SAT}(P\land\neg Q)\;$$ e $$\,\mathfrak{m}\neq\emptyset\,$$, então  obtém-se uma prova de que $$\;P\to Q\;$$ não é tautologia.


----------
## Notação “livre de variáveis”

Considere-se de novo o contexto de um FOTS $$\;\Sigma\;\equiv\;\langle\;\mathsf{X},\mathsf{I},\mathsf{T}\;\rangle\;$$e procuremos escrever com invocações do algoritmo **SAT** a formalização do princípio de indução simples que vimos 
para verificar a validade da fórmula temporal $$\;\mathsf{G}\,\mathsf{P}\,$$.


    - $${}\models\,\forall\,s\,\centerdot\,\mathsf{I}(s) \,\to\,\mathsf{P}(s)$$
    - $${}\models\,\forall\,s, s'\,\centerdot\, \mathsf{P}(s)\,\land\,\mathsf{T}(s,s')\,\to\,\mathsf{P}(s')$$

Esta formalização é fortemente dependente das variáveis que são usadas na quantificação. Recorde-se que a invocação do **SAT** é feita para fórmulas onde ocorre um conjunto *fixo* de variáveis *livres.* Ao invés as fórmulas $$\,\mathsf{I}(s)\,,\,\mathsf{P}(s)\,,\,\mathsf{P}(s')\,,\,\mathsf{T}(s,s')\,$$ são determinadas por variáveis *ligadas*  aos operadores de quantificação. 

Por isso é necessário adaptar o formalismo inicial da indução ao modo como as variáveis são tratadas na metodologia **SAT**.

Vamos considerar um operador $$\,\mathsf{next}\,$$ que cria variáveis novas como “clones” de variáveis existentes. Este operador está implícito na definição inicial de um FOTS quando se considera o conjunto de variáveis $$\,\mathsf{X'}\,$$ como “clones” das variáveis iniciais do sistema $$\,\mathsf{X}\,$$; de facto tem-se 

                                                 $$\mathsf{X}'\,\equiv\,\mathsf{next}(\mathsf{X})$$

Note-se que

> O operador **next** é determinístico: aplicado duas vezes ao mesmo argumento produz duas vezes o mesmo resultado.
| No contexto da “package” **pysmt**  a criação de variáveis e a funcionalidade do operador $$\,\mathbf{next}\,$$ são implementadas  pelo par de funções   `Symbol`  e `FreshSymbol`.<br>Com a primeira destas funções são criadas as variáveis base. Com a segunda função são criados os “clones”.<br><br>Existe uma diferença fundamental entre **next** e `FreshSymbol`. O operador **next** é determinístico, mas o operador `FreshSymbol` não é: cada invocação desta função produz uma variável diferente mesmo que seja aplicado aos mesmos argumentos. Por isso é mais simples usar apenas `Symbol` com nomes indexados e controlando diretamente o índice. |

Na notação que vamos usar neste capítulo  vamos designar o predicado que representa os estados iniciais por $$\,\mathsf{I}\,$$.
A fórmula $$\,\mathsf{I}\,$$  é um predicado nas variáveis livres $$\,\mathsf{X}\,$$. Se quisermos representar a mesma fórmula substituindo as variáveis $$\,\mathsf{X}\,$$por $$\,\mathsf{X}'\,$$, então  usamos a notação $$\,\mathsf{I}'\,$$.  Isto é

                                             $$\mathsf{I}'\;\equiv\;\mathsf{I}\,\{\mathsf{X}/\mathsf{next}(\mathsf{X})\}$$
| Para todo predicado $$\,\mathsf{P}\,$$ na variável $$\,\mathsf{X}\,$$,  usa-se a notação $$\;\mathsf{P}\{\mathsf{X}/\mathsf{Z}\}\;$$ para representar o predicado que se obtém substituindo em $$\;\mathsf{P}\;$$ a variável $$\,\mathsf{X}\,$$ pela expressão $$\;\mathsf{Z}\,$$. |

A mesma notação aplica-se a um qualquer predicado $$\,\mathsf{P}\,$$que tenha $$\,\mathsf{X}\,$$ como o seu conjunto de variáveis livres:  representa-se por $$\,\mathsf{P}'\,$$ a fórmula nas variáveis livres $$\,\mathsf{X}'\,$$ que se obtém de $$\,\mathsf{P}\,$$ substituindo simultaneamente cada variável $$\,\mathsf{X}\,$$pela variável correspondente $$\,\mathsf{X}'\,$$.


                                             $$\mathsf{P}'\;\equiv\;\mathsf{P}\,\{\mathsf{X}/\mathsf{next}(\mathsf{X})\}$$
----------

**Exemplo 1**
Vamos designar por $$\;\mathsf{T}\;$$ o predicado que tem variáveis livres $$\,\mathsf{X}\,$$ e $$\,\mathsf{X}'\,$$ e que representa a relação de transição.  Com estas convenções a formalização por indução simples da validade de $$\,\mathbf{G}\,\mathsf{P}\,$$ será

                - $$\mathsf{SAT}(\,\mathsf{I}\,\land\, \neg \mathsf{P}\,)\;=\;\emptyset$$
                - $$\mathsf{SAT}(\,\mathsf{P}\,\land\,\mathsf{T}\,\land\,\neg\mathsf{P'}\,)\;=\;\emptyset$$
----------

A notação segue as seguintes convenções:


- Todos os predicados unários são expressões que têm livres as variáveis $$\;\mathsf{X}\;$$.
- Todos os predicados binários são expressões que têm livres as variáveis $$\;\mathsf{X}\;$$ e $$\;\mathsf{X}'\;$$.
- Todo o predicado $$n$$-ário é uma expressão que tem livres variáveis $$\,\mathsf{X}_{0}\,,\,\mathsf{X}_{1}\,\cdots\,\mathsf{X}_{n-1}\;$$ com
                            $$\mathsf{X}_{0}\;\equiv\;\mathsf{X}\qquad$$  e $$\qquad\mathsf{X}_{i}\;\equiv\;(\mathsf{X}_{i-1})'\quad$$   para $$\;i>0$$
- Se $$\;\mathsf{P}\;$$é um predicado $$\,n$$-ário então 
                    $$\mathsf{P}'\;\equiv\,\mathsf{P}\,\{\mathsf{X}_{i}/\mathsf{X}_{i+1}\;\text{para}\;i < n\;\}$$
    Isto é: cada uma das primeiras $$n-1$$ variáveis é substituída pela variável seguinte na lista; a última variável é substituída por um novo “clone” dessa mesma variável.


Nomeadamente a variável $$\,\mathsf{X}_{i}\,$$ resulta da $$i$$-ésima invocação de **next.** Pode-se interpretar a sequência de variáveis $$\;\{\mathsf{X}_{i}\}_{i\geq 0}\;$$ como um dicionário que é construído uma só vez ; todas as invocações de um  $$\;\mathsf{X}_{i}\;$$específico obtêm-se consultando esse dicionário com a chave $$\,i\,$$.

Adicionalmente vamos considerar uma função $$\,\mathbf{top}\,$$ que aplicada a um predicado $$n$$-ário $$\,\mathsf{P}\,$$dá, como resultado, a última variável na sequência de variavéis que ocorrem em $$\,\mathsf{P}$$. 

----------

**Exemplo**
Uma sequência de transições

                                $$\,s_0 \stackrel{T}\longrightarrow s_1 \stackrel{T}\longrightarrow s_2 \cdots s_{n-1} \stackrel{T}\longrightarrow s_n\;$$ 

pode ser definida indutivamente  como potências da relação binária $$\,\mathsf{T}\,$$


                                         $$\mathsf{T}^0\;\equiv\;\mathtt{True}\quad,\quad\mathsf{T}^{n+1}\;\equiv\; \mathsf{T}\,\land\, (\mathsf{T}^{n})'\quad$$para $$\quad n \ge 0$$

Tem-se também 

                                $$\mathbf{top}(\mathsf{T}^n)\;=\;\mathsf{X}_n$$
                                

Se esta definição for aplicada a um predicado unário  $$\;\mathsf{P}\;$$ vemos que  se tem uma definição de uma sequência $$n$$-ária  $$\;\mathsf{P}^{n}\;$$  pelas relações

                                           $$\mathsf{P}^0 \;\equiv\; \mathtt{True}\qquad\text{e}\qquad \mathsf{P}^{n+1}\;\equiv\;\mathsf{P}\,\land\,(\mathsf{P}^n)'\qquad$$para $$\;n\geq 0$$
                                           
Finalmente note-se que $$\;\mathsf{P}\land\mathsf{T}\;$$ é também um predicado binário.  A esse predicado pode-se aplicar ( tal como a $$\,\mathsf{T}\,$$) a $$n$$-ésima potência . 
Pelas definições atrás e pelo facto do operador **next ser determinístico** é simples verificar que

                                                   $$(\mathsf{P}\land\mathsf{T})^n\;\equiv\; \mathsf{P}^n\,\land\,\mathsf{T}^n$$ [^1]
----------

Vimos que uma notação precisa que abstrai em relação à complexidade das variáveis simplifica a escrita de provas por indução simples. Para a descrição de uma qualquer técnica, a escrita precisa da sua especificação  é meio caminho andado para uma implementação computacional  simples e livre de erros.

Por exemplo, a definição da verificação por  $$\;k$$-**indução**  da propriedade $$\,\mathsf{G}\,\mathsf{P}\;$$ pode ser  escrita nas condições:


    - $$\mathsf{SAT}(\,\mathsf{I}\,\land\,\mathsf{T}^{k-1} \,\land\,\neg\mathsf{P}^k\,)\;=\;\emptyset\qquad$$
    - $$\mathsf{SAT}(\,\mathsf{P}^k\,\land\,\mathsf{T}^k\,\land\,\neg \mathsf{P}^{k+1}\,)\;=\;\emptyset$$
# Segurança e Acessibilidade

Como foi anteriormente referido, a verificação de propriedades lógicas de sistemas dinâmicos feita  em comportamentos ilimitados cinge-se, quase sempre, a propriedades de segurança da forma $$\,\mathsf{G}\,\mathsf{P}\,$$  em que $$\,\mathsf{P}\,$$ é uma **propriedade de segurança** expressa como um predicado nas variáveis de estado do sistema.
Como não é possível verificar fórmulas temporais genéricas, muitos modelos de sistemas dinâmicos incluem a propriedade $$\,\mathsf{P}\,$$ diretamente na formulação do próprio sistema e dispensam a lógica temporal. 
Mais exatamente é mais natural exprimir a propriedade de segurança $$\,\mathsf{P}\,$$ como a negação de uma **condição de erro** $$\,\mathsf{E}\,$$;  isto é, o sistema está num estado seguro se  não estiver num estado onde se verifique a condição de erro $$\,\mathsf{E}\,$$.

Assim  os designados **safe first order transition systems (SFOTS)** são tuplos

                                $$\Sigma\;\equiv\;\langle\,\mathcal{T}\,,\,\mathsf{X}\,,\,\mathsf{next}\,,\,\mathsf{I}\,,\,\mathsf{T}\,,\,\mathsf{E}\,\rangle$$

Recorde-se que na definição de um FOTS é essencial fixar qual é o fragmento da FOL onde o modelo se desenvolve; esse fragmento lógico é descrito numa SMT apropriada $$\;\mathcal{T}\,$$. Se a SMT $$\,\mathcal{T}\,$$ está implícita na declaração de variáveis, não é necessário incluí-la explicitamente neste tuplo.

Em seguida a definição especifica as variáveis base $$\,\mathsf{X}\,$$, o operador $$\,\mathsf{next}\,$$ que gera os vários “clones”  dessas variáveis, o predicado unário $$\;\mathsf{I}\;$$que determina os estados iniciais e o predicado binário $$\;\mathsf{T}\;$$ que define a relação de transição. Um SFOTS contém todos esses itens e ainda um predicado unário $$\;\mathsf{E}\;$$que define uma **condição de erro**.

O algoritmo de verificação num SFOTS tem objetivos distintos da verificação usada nos FOTS.
Vimos no Capítulo 3 que o algoritmo de verificação da validade de propriedades dinâmicas de um FOTS  usa dois argumentos: o *comportamento dinâmico* de um sistema $$\,\Sigma\,$$(i.e. o conjunto dos seus traços) e a *propriedade temporal* $$\,\phi\,$$ cuja validade se quer verificar nesse comportamento.  
O algoritmo  decide sobre a validade de um *juízo* da forma $$\;\Sigma \,\models \,\phi\,$$.

Ao invés   num SFOTS a propriedade de segurança (ou condição de erro) está contida na própria definição do sistema. A especificação do sistema determina o *comportamento* $$\;\Sigma\;$$ formado pelos traços mas também o subconjunto $$\,\Sigma_U\subseteq \Sigma\;$$ formado pelos traços que violam a condição de segurança.  Agora o algoritmo de verificação limita-se a  decidir se o conjunto $$\;\Sigma_U\;$$ é ou não vazio.

Para mais detalhes são necessárias algumas noções adicionais

----------

 Num SFOTS  $$\Sigma\;\equiv\;\langle\,\,\mathsf{X}\,,\,\mathsf{I}\,,\,\mathsf{T}\,,\,\mathsf{E}\,\rangle$$  a  **verificação** deriva **** das noções de **acessibilidade** e **insegurança.** 
 

> Um estado $$\,r\,$$ é **acessível (“reachable”)** em ****$$\,\Sigma\,$$ quando $$\,r\in\mathsf{I}\,$$ ou quando existe uma transição $$\;(s,r)\in \mathsf{T}\;$$ em que $$\,s\,$$ é acessível em $$\,\Sigma\,$$.


> Um estado $$\,u\,$$ é **inseguro (“unsafe”)** em $$\,\Sigma\,$$ quando $$\,u\in \mathsf{E}\,$$ ou quando existe uma transição $$\,(u,\upsilon)\in \mathsf{T}\,$$ em que $$\,\upsilon\,$$é inseguro em $$\,\Sigma\,$$.


> O SFOTS $$\,\Sigma\,$$ é **inseguro** se existe algum estado $$\,s\,$$ que seja simultaneamente acessível e inseguro. Em caso contrário o sistema $$\,\Sigma\,$$ é seguro.
----------

Por motivos que serão óbvios em seguida, é conveniente definir um novo SFOTS 


                                $$\Sigma^\top\;\equiv\;\langle\,\,\mathsf{Y}\,,\,\mathsf{E}\,,\,\mathsf{B}\,,\,\mathsf{I}\,\rangle$$

em que 

    1. A variável  $$\,\mathsf{Y}\,$$ é um “clone” da variável $$\,\mathsf{X}\,$$; 
    2. trocam-se os papéis da condição inicial e da condição de erro; isto é, $$\mathsf{E}$$ é a nova condição inicial, enquanto que $$\mathsf{I}$$  é a nova condição de erro,
    3.  a relação de transição $$\,\mathsf{B}\,$$ é a relação inversa $$\,\mathsf{T}^{-1}$$; isto é,
    

                                                     $$(r,s)\,\in\,\mathsf{B} \quad\text{se e só se}\quad (s,r)\,\in\,\mathsf{T}$$

Representando $$\,\mathsf{T}\,$$ por um predicado binário nas variáveis $$\;\mathsf{X}\;$$e $$\;\mathsf{X}'\;$$, então o predicado que representa a inversa $$\,\mathsf{B}$$ obtém-se trocando em $$\,\mathsf{T}\,$$ as variáveis: simultaneamente $$\,\mathsf{X}\,$$ é substituído por $$\,\mathsf{X}'\,$$ e $$\,\mathsf{X}'\,$$ é substituído por $$\,\mathsf{X}\,$$.

*Exemplo*
Uma atribuição    $$x \gets x -1$$  , numa linguagem imperativa,  é representada pela fórmula  
                                                      $$\mathsf{T}\;\equiv\; (x = x' + 1)$$
A transição inversa será 

                                    $$\;\mathsf{B\,\equiv\,}\mathsf{T}^{-1}\;\equiv\; (x' = x + 1)\,$$                                          
----------

Atendendo às definições de acessibilidade e insegurança conclui-se facilmente


> **Facto**
> Um estado $$\,s\,$$ é inseguro (“unsafe”) em $$\,\Sigma\,$$ se e só se $$\,s\,$$ é acessível em $$\,\Sigma^\top\,$$. Um estado $$\,s\,$$ é acessível em $$\,\Sigma\,$$ se e só se $$$$$$\,s\,$$ é inseguro em $$\,\Sigma^\top\,$$.

Este resultado permite-nos analisar as condições de segurança exclusivamente através das relações de acessibilidade em $$\,\Sigma\,$$ e $$\,\Sigma^\top\,$$.

Como caracterizar os estados acessíveis e inseguros?

A definição dos estados acessíveis  $$\,R\,$$  e dos estados inseguros $$\,U\,$$ permite construir uma definição formal destes conjuntos

    1. $$R\,$$ é o menor conjunto/predicado que verifica
        1. $$\mathsf{I}\,\land\,\neg R\quad$$ é  **unsat** 
        2. $$R\,\land\,\mathsf{T}\,\land\,\neg R'\quad$$ é **unsat** 
    2. $$U\;$$é o menor conjunto/predicado que verifica
        1. $$\mathsf{E}\,\land\,\neg U\quad$$é **unsat** 
        2. $$U\,\land\,\mathsf{T}^{-1}\,\land\, \neg U'\quad$$é **unsat** 

Estas condições são precisamente as mesmas que são usadas, nas provas por indução, para verificar se $$\,R\,$$ é invariante em $$\,\Sigma\,$$ e $$\,U\,$$ é  invariante no dual $$\,\Sigma^\top\,$$.

| É importante notar que nem todos os elementos da lógica de um SMT  $$\,\mathcal{T}\,$$ podem ser finitamente descritos; uma fórmula proposicional $$\,\phi\,$$ é finitamente representável quando pode ser descrita por um circuito finito; o tamanho do menor circuito que a descreve é a *complexidade descritiva* de $$\,\phi\,$$. Mesmo numa lógica proposicional simples com um número infinito de símbolos proposicionais, pode-se construir disjunções e conjunções contáveis que não são finitamente representáveis. Mesmo que o número de símbolos proposicionais seja finito, e por isso exista sempre, para cada fórmula $$\,\phi\,$$, uma outra fórmula $$\,\bar\phi\,$$ finitamente descritível que lhe seja equivalente,  essa fórmula mínima $$\,\bar\phi\,$$ pode não ser computável a partir da fórmula $$\,\phi\,$$.<br>Considere-se  uma disjunção contável $$\,\phi\,\equiv\,\bigvee_{n\geq 0}\phi_n\;$$ sendo $$\,\phi_n\gets\{\mathtt{True}\,,\,\mathtt{False}\}\;$$ aleatoriamente gerado com igual probabilidade. O valor de $$\,\phi\,$$ é sempre $$\,\mathtt{True}\,$$ ou $$\,\mathtt{False}\,$$ mas não é possível decidir qual. |

Neste contexto colocam-se duas questões fundamentais:

    1. É possível computar uma descrição finita dos conjuntos $$\,R\,$$ ou $$\,U\,$$a partir destas definições? 
    2. Equivalentemente, é possível computar o menor invariante de $$\,\Sigma\,$$ ou $$\,\Sigma^\top\,$$ finitamente descrito?

Infelizmente, para a maioria dos casos, com domínios infinitos, a resposta é *não*. A razão está no qualificativo  “o menor que…”  e na definição recursiva; isto implica que $$\,R\,$$ e $$\,U\,$$ são calculados como limite de sequências infinitas de fórmulas finitamente descritas mas não são, necessariamente, elas próprias finitamente descritíveis. Nos sistemas de estados finitos a resposta é *sim* (porque estabiliza num número finito de passos) mas quase sempre o cálculo é impraticável devido ao elevado número de estados.

A alternativa é computar $$\,R\,$$ e $$\,U\,$$ de forma aproximada. Isto é calcular limites superiores $$\;\bar{R}\,\supseteq\, R\;$$ e $$\;\bar{U}\,\supseteq\,U\;$$ que também sejam invariantes ; desta forma

    - se  $$\,\bar{R}\,\land\,\bar{U}\;$$ for **unsat**  também $$\;R\,\land\,U\;$$será **unsat** e concluímos que o sistema é seguro
    - se $$\;\bar{R}\,\land\,\bar{U}\;$$for **sat**  e, sendo $$\,s\,$$ um contra-exemplo, não se pode concluir se $$\,R\land U\,$$ é ou não é **unsat;** é preciso construir melhores aproximações; o conhecimento de $$\,s\,$$ pode contribuir para uma melhor resposta ser obtida.


----------

Em alternativa pode-se considerar  aproximações inferiores: $$\,\mathsf{R}_n\,\subseteq\,\mathsf{R}\;$$ e $$\,\mathsf{U}_m\,\subseteq\,\mathsf{U}\;$$.

Neste caso se, para algum par $$\,R_n\,,\,U_m\,$$ se verificar uma interseção de conjuntos, o sistema é garantidamente inseguro. Se tal não acontecer é preciso construir melhores aproximações.


1. Pode-se começar por caracterizar um traço finito com $$\,n\,$$ transições em $$\Sigma\,$$ escrito como
                        $$\mathsf{R}_n\;\equiv\; \mathsf{I}\,\land\,\mathsf{T}^n\qquad$$ e $$\qquad \mathsf{R}(Z)\;\equiv\;\bigvee_{n=0}^\infty\,\exists\;\overline{X}_n\;\centerdot\;(Z={X_n})\,\land\,\mathsf{R}_n$$
    sendo $$\;\overline{X}_n\;$$ o vetor de variáveis $$\;({X}_0,\cdots\,{X}_{n})\;$$. Acrescentamos uma nova variável $$\,Z\,$$ distinta das que ocorrem nos $$\,\mathsf{R}_n\,$$e $$\,\mathsf{U}_m\,$$.
    Usando um algoritmo **SAT**  qualquer modelo  $$\,M_n \gets \mathbf{SAT}(\mathsf{R}_n)\,$$ produz uma atribuição de valores às variáveis $$\,{X}_0,\cdots,{X}_n\,$$que descrevem estados acessíveis com $$n$$ ou menos transições.


2. Dualmente, usando o sistema $$\,\Sigma^\top\,$$um traço finito com $$\,m\,$$ transições é escrito  como
                     $$\mathsf{U}_m\;\equiv\;\mathsf{E}\,\land\,(\mathsf{T}^{-1})^m\qquad$$e $$\qquad \mathsf{U}(Z)\;\equiv\;\bigvee_{m=0}^\infty\;\exists\,\overline{Y}_m\,\centerdot\,(Z={Y}_m)\,\land\,\mathsf{U}_m$$
    sendo  $$\;\overline{Y}_m\;$$ o vetor de variáveis $$\;({Y}_0,\cdots\,{Y}_{m})\;$$.
                    
    Usando **SAT**  qualquer modelo  $$\;M^\top_m \;\gets\; \mathbf{SAT}(\mathsf{U}_m)\;$$ determina uma atribuição de valores de estado às variáveis $$\,{Y}_0,\,\cdots\,,\,{Y}_m\;$$. Tais estados são sempre inseguros porque um estado de erro é acessível a partir desses estados em $$\,m\,$$ou menos transições $$\,\mathsf{T}$$.


3. Para avaliar a segurança do sistema $$\;\Sigma\;$$ é necessário determinar se nenhum estado é simultaneamente acessível e inseguro. Para isso temos de avaliar se, para  todo o número de passos de acessibilidade $$\,n\,$$ e para todo  número de passos de acessibilidade de insegurança $$\,m\,$$  pode-se definir o predicado “query”  $$\,\mathsf{Q}_{n,m}\,$$ como

                                                 $$\mathsf{Q}_{n,m}\;\equiv\quad\mathsf{R}_n\,\land\,(X_n=Y_m) \,\land\,\mathsf{U}_m$$
     e verificar  

                                                     $$\forall\;n,m\;\centerdot\;\mathbf{SAT}(\mathsf{Q}_{n,m})\;\;=\;\emptyset$$


    Note-se que, como $$\,R_n\,$$ e $$\,U_m\,$$ usam variáveis distintas é necessário introduzir o termo $$(X_n=Y_m)\;$$ para forçar que o topo de ambas as sequências instanciem no mesmo estado.


4. A condição acima tem de se verificar para todos $$\,n,m\,$$ após ter previamente verificado que é válida para todos $$(i,j)\,$$ com $$(i+j < n+m)\,$$. Como não é possível construir um algoritmo  que percorra  um número infinito de pares $$\;(n,m)\;$$, testando para cada par a condição acima, é necessário procurar uma solução finita que verifique um número infinito de testes. É preciso construir uma **aproximação finita** a esta condição.

Recorde-se que o princípio  da indução faz precisamente este tipo de função: obter condições finitas que sejam suficientes para garantir a validade de um número infinito de testes. 

Antes vimos outra  aproximação: o $$\,\mathbf{BMC}$$. Nesta abordagem fixávamos um valor máximo  para os índices $$\,m\,$$e $$\,n\,$$, ignorando os testes a “queries” $$\,\mathsf{Q}_{n,m}\,$$ com índices superiores a esse valor.

Todo o **algoritmo de verificação de segurança**  deve seguir este princípio; nas próximas secções vamos apresentar algumas estratégias para construção de um tal algoritmo. 



----------



![Safe First Order Transition System: Reachability and Unsafety](https://paper-attachments.dropbox.com/s_5A989D97CA4E440829FBB751DB69122E4CCDE7D64C4E9E43643812B6961C48EA_1662725142499_acess-unsafe.png)

----------


# Interpolantes e Invariantes

Um algoritmo para verificação de propriedades de segurança de um SFOTS em traços ilimitados tem de definir um número finito de testes SAT que permitam verificar um número infinito de condições lógicas: normalmente uma condição por cada estado do traço.

As técnicas de $$k$$-indução são uma abordagem a esta questão mas muitas vezes não é possível usar de forma eficiente esta abordagem.
Uma segunda abordagem requer algumas noções específicas, as noções de **interpolante** e a de **invariante,** que vamos descrever em seguida.

## Interpolantes

Sejam $$\,A(x,w)\,$$ e $$\,B(w,y)\,$$ fórmulas de 1ª ordem  em que $$\,x\,$$ é uma sequência de variáveis que ocorrem só em $$\,A\,$$, $$\,y\,$$ é uma sequência de variáveis que ocorrem só em $$\,B\,$$ e $$\,w\,$$é a sequência de variáveis que ocorrem em $$\,A\;$$ e em $$\;B\,$$.

Um **interpolante** para o par $$\;(A,B)\;$$é definível quando $$\,A\,$$e $$\,B\,$$ são mutuamente inconsistentes (isto é, $$\;A\,\land\,B\;$$é insatisfazível) e, nesse caso,  é uma fórmula de 1ª ordem $$\;C\;$$ tal que:

    - $$C\;$$só contém as variáveis comuns a $$\;A\;$$e a $$\;B\;$$; neste caso serão as variáveis $$\,w\,$$.
    - Os pares $$\;(A,\neg\,C)\;$$e $$\;(C,B)\;$$ são ambos mutuamente inconsistentes.

Existe um teorema, o **teorema de Craig**, que permite provar a existência de interpolantes e vários algoritmos simples  constroem o interpolante de forma eficiente a partir de uma prova por refutação.

| Não vamos aqui apresentar o algoritmo em detalhe mas convém referir que os “solvers” SMT mais comuns (e.g.  Z3, MathSAT, …) permitem construir os interpolantes. Nomeadamente Z3 usa “Constrained Horn Clauses” (CHCs), que estudaremos na 3ª parte deste capítulo, para construir invariantes diretamente a partir da definição. O MathSAT constrói diretamente. O Z3 usa internamente técnicas de interpolação no seu motor CHC (o Spacer) |


Da definição conclui-se que 

> $$C\;$$é um interpolante para o par $$\;(A,B)\;$$se e só se $$\;\neg\,C$$ é interpolante para o par $$\;(B,A)\;$$.


![](https://paper-attachments.dropboxusercontent.com/s_5A989D97CA4E440829FBB751DB69122E4CCDE7D64C4E9E43643812B6961C48EA_1668428267697_interpolante.png)


Iremos usar os interpolantes como “aproximações superiores” dos predicados $$\;\mathsf{R}_n\;$$e $$\;\mathsf{U}_m\;$$ que vimos anteriormente. Considere-se, por exemplo, o predicado que representa


                                             $$\mathsf{Q}_{n,m}\;\equiv\;\mathsf{R}_n\,\land\,(X_n=Y_m)\,\land\,\mathsf{U}_m$$
                                

O termo $$\;\mathsf{R}_n\;$$ contém a sequência de variáveis  livres$$\,{X}_0,\cdots,{X}_n\,$$ , aqui representada por $$\;\overline{X}_n\;$$.  O termo $$\;\mathsf{U}_m\;$$ contém a sequência de variáveis livres $$\,{Y}_0,\cdots,{Y}_m\,$$, aqui representada por $$\;\overline{Y}_m\;$$.  Estes dois conjuntos de variáveis são disjuntos; só o terceiro termo, o predicado $$\;(X_n=Y_m)\;$$, contém variáveis comuns a $$\;R_n\;$$e a $$\;U_m\;$$.

A verificação da segurança do SFOTS consiste em provar que, para todos $$\,n,m\,$$, a fórmula $$\,Q_{n,m}\,$$ (que tem livres as variáveis $$\,\overline{X}_n\,$$ e as variáveis$$\,\overline{Y}_m\,$$) é insatisfazível.

                                        $$\forall\,n,m\,\centerdot\,\mathsf{SAT}(Q_{n,m})\;=\;\emptyset$$
----------

Para provar que $$\,\mathsf{Q}_{n,m}\,$$ é insatisfazível para todo $$\,n,m\,$$ vai-se usar uma estratégia similar às provas por indução. Para tal precisamos de recorrer a interpolantes e a invariantes.

Nomeadamente os interpolantes intervêm considerando que um particular$$\;Q_{n,m}\,$$ é insatisfazível. Então existe um interpolante calculável pelo algoritmo de Craig. Nomeadamente,  pela definição de interpolante, fazendo
                             $$\;A \,\equiv\, R_n\land(X_n=Y_m)\quad$$ e  $$\quad B\equiv U_m\,$$ 
e notando que $$\,Y_m\,$$ é a única variável comum a $$\,A\,$$ e a $$\,B\,$$, o algoritmo constrói $$\,C(Y_m)\,$$ tal que

    1. $$C\;$$só contém livre a variável $$Y_m$$;  isto porque $$\,Y_m\,$$ é a única variável que aparece  simultaneamente em $$\;A\;$$e $$\,B\,$$.
    2. $$A \;\land\;\neg\, C(Y_m)\quad$$ é  **unsat**   e,  dado que  $$\;A\,\equiv\,R_n\land(X_n = Y_m)\;$$,  conclui-se que $$\; R_n\,\land\,\neg\, C\{Y_m/X_n\}\;$$ é  inconsistente.
    3. $$B\,\land\,C(Y_m)\quad$$ é **unsat**  e, dado que  $$\;B\,\equiv\,U_m\;$$, conclui-se que que     $$U_m\,\land\,C\;$$  é inconsistente
    



----------
![](https://paper-attachments.dropboxusercontent.com/s_5A989D97CA4E440829FBB751DB69122E4CCDE7D64C4E9E43643812B6961C48EA_1668438992237_interpolante-1.png)

## Invariantes

Na sua formulação mais simples, os invariantes são predicados cujo valor lógico se mantém após a  execução da  transição $$\;\mathsf{T}\;$$. Na formalização do princípio da **indução simples**, um predicado $$\;\mathsf{P}\;$$é **invariante** quando
                                                              $$\mathsf{P}\,\land\,\mathsf{T}\;\to\;\mathsf{P}'\qquad$$ é tautologia 
ou, equivalentemente,

                                           $$\mathbf{SAT}(\,\mathsf{P}\,\land\,\mathsf{T}\,\land\,\neg\,\mathsf{P}'\,)\;=\;\emptyset$$
                        

A generalização da indução simples é usada na $$\;k$$**-indução.**  Neste contexto  ****$$\;\mathsf{P}\;$$ será $$\,k$$**-invariante** se 

                                     $$(\mathsf{P}\,\land\,\mathsf{T})^k\;\to\;\mathsf{P}^{k+1}\qquad$$é tautologia

ou, equivalentemente,

                                           $$\mathbf{SAT}(\,\mathsf{P}^k\,\land\,\mathsf{T}^k\,\land\,\neg\,\mathsf{P}^{k+1}\,)\;=\;\emptyset$$

Estas construções podem ser generalizadas para qualquer  predicado  $$\,n$$-ário $$\,\mathsf{P}\,$$ nas variáveis $$\;X_0,\cdots,X_{n-1}\;$$ , com $$\,n\geq 1\,$$ (como é usual, $$\,X_0\,$$coincide com a variável geradora $$\;X\;$$) e um predicado $$\,(n+1)$$-ário  $$\,\mathsf{F}\,$$  com  $$\,X_n \equiv (\mathbf{top}(\mathsf{P}))'\,$$.

Neste contexto o predicado $$\,\mathsf{P}\,$$ é **invariante** quando se verifica

                                   $$\mathsf{P}\,\land\,\mathsf{F}\,\to\,\mathsf{P}'\quad$$é tautologia

ou, equivalentemente,

                            $$\mathbf{SAT}(\,\mathsf{P}\,\land\,\mathsf{F}\,\land\,\neg\,\mathsf{P}'\,) \;=\; \emptyset$$

Finalmente se $$\;\mathsf{P}\,,\,\mathsf{Q}\;$$ são ambos predicados em $$\,\mathsf{X}\,$$,  diz-se que $$\,\mathsf{P}\;$$é **invariante relativo** a $$\,\mathsf{Q}\;$$ para a transição $$\;\mathsf{T}\;$$quando é tautologia

                                                   $$\mathsf{Q}\,\land\,\mathsf{P}\,\land\,\mathsf{T}\,\to\,\mathsf{P}'$$

A verificação, usando $$\mathsf{SAT}\,$$, desta tautologia e a sua extensão para outras noções de invariância realiza-se como nos casos anteriormente descritos. 

A noção de **invariância relativa** estende a noção mais simples adicionando um predicado extra no antecedente da transição. Isto é, para garantir que o consequente da transição verifica a propriedade $$\,\mathsf{P}\,$$,  é preciso garantir que o antecedente também verifica $$\,\mathsf{P}\,$$e, além disso, verifica a propriedade extra $$\;\mathsf{Q}\,$$.


![](https://paper-attachments.dropbox.com/s_5A989D97CA4E440829FBB751DB69122E4CCDE7D64C4E9E43643812B6961C48EA_1663155706884_invariante.png)


Que relação existe entre os invariantes de $$\;\mathsf{T}\;$$ e os invariantes da relação inversa $$\;\mathsf{B}\,\equiv\,\mathsf{T}^{-1}\;$$? 

Note-se que, para um predicado unário $$\;\mathsf{P}\;$$ser um invariante de $$\;\mathsf{T}\;$$, tem-se

                                 $$(\,\exists\,s,r\,\centerdot\;\mathsf{P}(s)\,\land\,\mathsf{T}(s,r)\,\land\,\neg\,\mathsf{P}(r)\,) \quad\equiv\quad \bot$$

Como $$\;\mathsf{T}(s,r)\,\equiv\,\mathsf{B}(r,s)\;$$ então a relação anterior pode ser escrita como

                                $$(\,\exists\,s,r\,\centerdot\;\neg\,\mathsf{P}(r)\,\land\,\mathsf{B}(r,s)\,\land\,\neg\,(\neg\,\mathsf{P}(s))\,) \quad\equiv\quad \bot$$

Isto significa que

> O predicado $$\;\mathsf{P}\;$$ é um invariante de $$\;\mathsf{T}\;$$ se e só se o predicado $$\;\neg\,\mathsf{P}\;$$ é um invariante de $$\;\mathsf{B}\,$$.


##  “Model-Checking” usando interpolantes e invariantes

Considere-se um SFOTS $$\,\Sigma\;\equiv\;\langle\,X\,,\,\mathsf{I}\,,\,\mathsf{T}\,,\,\mathsf{E}\,\rangle\;$$. Vamos supor que o sistema não é trivialmente inseguro; nomeadamente supomos que $$\;\mathsf{SAT}(\mathsf{I}\land\mathsf{E})\,=\,\emptyset$$.

Considerem-se de novo as fórmulas $$\,\mathsf{R}_n\,$$ , $$\,\mathsf{U}_m\,$$ e
                                                  $$\,\mathsf{Q}_{n,m}\,\equiv\,\mathsf{R}_n\land(X_n=Y_m)\land\mathsf{U}_m\;$$
como vimos anteriormente.  O algoritmo de “model checking” pretende verificar se para todo $$\,n,m\,$$ a fórmula $$\,\mathsf{Q}_{n,m}\,$$é insatisfazível.

O algoritmo derivado das noções de interpolante e invariante baseia-se no seguinte resultado


> Se existe um predicado unário $$\,C\,$$ que é invariante de $$\;\mathsf{T}\,$$ e, para algum par de índices $$(n,m)\,$$ verifica-se que são tautologias $$\;\mathsf{R}_n(\overline{X}_n) \,\to\,C(X_n)\;$$ e $$\;\mathsf{U}_m(\overline{Y}_m)\,\to\,\neg\,C(Y_m)\;$$  , então $$\;\mathsf{Q}_{n',m'}\;$$ é insatisfazível para todo $$\;n'\ge n\;$$ e $$\;m'\ge m\;$$.


| **Prova**<br>Se $$\,C\,$$ é invariante de $$\,\mathsf{T}\,$$, então$$\,\neg\,C\,$$ é invariante de $$\,\mathsf{B}\equiv\mathsf{T}^{-1}\;$$.  <br>Assim, por hipótese, ambas as fórmulas  $$\,C \land\mathsf{T}\to C'\;\;$$ e $$\;\;\neg\, C\land \mathsf{B}\to \neg\, C'\;$$ são tautologias. <br><br>Suponhamos que $$\;n\;$$é tal que $$\;\mathsf{R}_n \to C(X_n)\,$$é tautologia.  <br>Como $$\,C(X_n)\land\mathsf{T}(X_n,X_{n+1}) \to C(X_{n+1})\;$$é tautologia, temos as tautologias<br>                   $$\;R_{n+1}\equiv R_n\land\mathsf{T}(X_n,X_{n+1})\to C(X_n)\land\mathsf{T}(X_n,X_{n+1})\to C(X_{n+1})\;$$<br>Portanto, por indução simples, verifica-se $$\;\mathsf{R}_{n'}\to C(X_{n'})$$ é tautologia para todo $$\;n'\ge n$$.<br><br>Para os $$\,\mathsf{U}_m\,$$ procede-se do mesmo modo, atendendo que $$\,U_{m+1}\equiv U_m\land\mathsf{B}(Y_m,Y_{m+1})$$ , e prova-se por indução simples que $$\;U_{m'}\to\neg\,C(Y_{m'})\;$$para todo $$\,m'\geq m$$.<br><br>Portanto, para todos $$\;n'\ge n\;$$ e  $$\;m'\ge m\;$$ tem-se <br>                      $$\,\mathsf{Q}_{n',m'}\,\equiv\,\mathsf{R}_{n'}\land\mathsf{U}_{m'}\land(X_{n'}=Y_{m'})\;\to\;C(X_{n'})\land(X_{n'}=Y_{m'})\land\neg\,C(Y_{m'})\,\to\,\bot$$ |

![](https://paper-attachments.dropboxusercontent.com/s_5A989D97CA4E440829FBB751DB69122E4CCDE7D64C4E9E43643812B6961C48EA_1697454195382_invariante.png)


Igualmente $$\,\neg C\,$$ é invariante de $$\,\mathsf{T}^{-1}\,$$;  isto é 
             $$\;\mathsf{T}^{-1}(\neg C)\subseteq \neg C\quad$$e  $$\quad U_{m+1} \equiv U_m\,\land\,\mathsf{B}(Y_m,Y_{m+1}) \subseteq T^{-1}(U_m) \subseteq T^{-1}(\neg C) \subseteq \neg C$$
Todos os futuros $$R_{n'}\,$$ estão contidos em $$\,C\,$$ e todos os futuros $$\,U_{m'}\,$$ estão contidos em $$\,\neg C\;$$ . Portanto nunca se intersectam.

----------

O algoritmo de “model-checking” manipula as fórmulas $$\;\mathsf{R}_n,\mathsf{U}_m\;$$ fazendo crescer os índices $$\;n,m\;$$ de acordo  com as seguintes regras


1. Inicia-se $$n=m=0$$, $$\;\;\mathsf{R}_0 \equiv \mathsf{I}\;$$ e $$\;\mathsf{U}_0 \equiv \mathsf{E}$$.


2. No estado $$\,(n,m)\,$$  tem-se a certeza que em todos os estados anteriores não foi detetada nenhuma justificação para a insegurança do SFOTS. 
    Testa-se se  $$\;\mathsf{Q}_{n,m}\,\equiv\,\mathsf{R}_n\land(X_n=Y_m)\land\mathsf{U}_m\;$$ é satisfazível; se tal ocorrer  o sistema é inseguro e o algoritmo termina com a mensagem **unsafe** .


3. Se $$\;\mathsf{Q}_{n,m}\;$$ for insatisfazível calcula-se  $$\;{C}\;$$como  o interpolante do par 
                                $$\,A\,\equiv\;\mathsf{R}_n\land(X_n=Y_m)\quad\text{e}\quad B\,\equiv\,\mathsf{U}_m\,$$.
     Neste caso verificam-se as tautologias    $$\mathsf{R}_n \to C(X_n)\;$$  e $$\;\mathsf{U}_m\,\to\,\neg\, C(Y_m)\;$$.


4. Testa-se se   $$\,C\,$$ é um invariante de $$\;\mathsf{T}\,$$ verificando a  condição
                                $$\;C(X_n)\land\mathsf{T}(X_n,X_{n+1})\land\neg\,C(X_{n+1})\quad\text{é}\;\mathbf{unsat}\;$$  
    Se $$\,C\,$$  for invariante  então, pelo resultado anterior, sabe-se que $$\,\mathsf{Q}_{n',m'}\;$$ é insatisfazível para todo $$\,n'\ge n\,$$e $$\,m'\ge m\,$$ , e por isso o sistema é seguro.
     O  algoritmo termina com a mensagem **safe**.


5. Se $$\,C\,$$ não for invariante de $$\,\mathsf{T}\,$$ procura-se encontrar um majorante $$\,S \supseteq C$$ que verifique as condições do resultado referido: isto é, ser um invariante de $$\,\mathsf{T}$$   e ser disjunto de $$\,\mathsf{U}_m\,$$.
    Se for possível encontrar tal majorante $$\,S\,$$ — ver rotina em seguida — então o algoritmo termina com a mensagem **safe**. 
    
6. Se não for possível encontrar esse majorante, então  exatamente um dos índices $$\,n\,\text{ou}\,m\,$$ é incrementado, e as fórmulas $$\,\mathsf{R}_n\,,\,\mathsf{U}_m\,$$ são atualizadas  da seguinte forma
        1. São criadas novas variáveis $$\,X_{n+1}\;$$ou  $$\;Y_{m+1}\;$$.
        2. Calcula-se $$\;R_{n+1} \;\equiv\; R_n \,\land\,\mathsf{T}(X_n,X_{n+1})\quad$$ou $$\quad U_{m+1}\;\equiv\;U_m\,\land\,\mathsf{B}(Y_m,Y_{m+1})\;$$
    Repete-se o processo a partir do passo 2.
----------

A parte crítica é o passo 5. e é por isso que não está aqui especificado. Várias estratégias são possíveis.  Uma solução possível é um algoritmo iterativo que tenta encontrar um invariante $$\,S\,$$


    1. $$S\;$$ é inicializado com $$\,C(X_n)$$
    2. Faz-se $$\,A \equiv S(X_n)\,\land\,\mathsf{T}(X_n,Y_m)\,$$ e verifica-se se  $$\,A\land U_m\;$$é insatisfazível. Se for satisfazível então este  majorante falha e esta rotina termina sem sucesso. Uma estratégia diferente tem de ser testada.
    3. Se $$\,A \land U_m\;$$ for insatisfazível calcula-se um novo interpolante $$\,C^\ast(Y_m)\,$$ do par $$(A,U_m)$$.
    4. Se  $$\,C^\ast(X_n)\,\land\,\neg\,S(X_n)\;$$ for **unsat**, então $$\,S\,$$ é o invariante pretendido e  a rotina termina em sucesso retornando $$\,S\,$$.
        > Isto porque a definição de interpolante diz-nos que $$\,S(X_n)\land\mathsf{T}(X_n,Y_m)\to\,C^\ast(Y_m)\,$$ é tautologia; esta condição diz-nos que  $$\,C^\ast(Y_m)\,\to\,S(Y_m)\,$$  é também tautologia;  logo, por transitividade,     $$\,S(X_n)\land T(X_n,Y_m) \,\to\,S(Y_m)\,$$ será uma tautologia.
    5. Se $$\,C^\ast \land\neg S\;$$ for **sat**, atualiza-se $$\,S\,$$ com
                                $$\,S\;\gets\;S \,\lor\, (C^\ast\land\neg S)\,\equiv\,S\,\lor\,C^\ast$$ 
        e repete-se o processo a partir do passo (b).



| **Nota** <br>Dado que se pretende que $$\,S\,$$ seja próximo do menor invariante, a atualização de $$\,S\,$$convém que seja feita de modo a aumentá-lo “pouco”. Dado que o algoritmo SAT  aplicado a $$\,C^\ast\land\neg S\,$$  produz um ou mais modelos $$\,\mathfrak{m}\,$$ que verificam  $$\,\mathfrak{m}\models (C^\ast\land\neg S)\,$$,  basta atualizar $$\,S(X)\,$$ para   $$\,S(X) \lor (X=\mathfrak{m}(X_n))\,$$.<br>Note-se também que este processo pode não terminar e por isso convém impor um limite ao número de iterações. |

#

## Comments
[^1]: $$(\mathsf{P}\land\mathsf{T})^n\;\equiv\; \mathsf{P}^n\,\land\,\mathsf{T}^n$$ *(Resolved 2022-11-14T12:34:08.510Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2022-11-14T11:43:21.370Z): Não é verdade porque no lado direito os dois termos actualizam a variável separadamente
