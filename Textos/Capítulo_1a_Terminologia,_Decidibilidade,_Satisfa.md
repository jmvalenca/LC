# Capítulo 1a: Terminologia, Decidibilidade, Satisfabilidade e Realização.


# Introdução

Este curso dito de “lógica computacional” assenta numa abordagem à resolução de problemas que genéricamente se pode categorizar como **declarativa**; o problema é descrito num determinado formalismo lógico  que é reconhecido por uma determinado grupo de ferramentas computacionais desse reconheciento vem a solução do problema. Neste capítulo procura-se não só apresentar a terminologia que permite “declarar” o problema numa determinada linguagem lógica (terminologia), os a  critérios que balizam a viabilidade formal da abordagem (decidibilidade e satisfabilidade) como também  a sua viabilidade computacional através de uma descrição básica de como as ferramentas funcionam (realização).

# Terminologia da Lógica

Uma lógica é uma linguagem $$\mathcal{L}$$, cujos elementos se designam por **frases**.  Quando as frases formam um conjunto enumerável e finitamente gerado, a lógica diz-se **formal** e as frases designam-se por **fórmulas**.

Quando frases (mesmo “informais”) se agrupam num conjunto a que se associa uma identidade própria, esse conjunto designa-se por **conjunção**. Frases e conjunções têm o nome genérico de **asserções**. [^1] 

A lógica  tem por objetivo descrever duas noções  fundamentais que associamos  às asserções, nomeadamente a conjunções: a noção de **validade** e a noção de  **inconsistência.**

Estas noções nunca são independentes e existem relações estruturais  que as ligam. Nomeadamente


1. A conjunção vazia é sempre válida,


2. Se a linguagem for não vazia  ****então a conjunção de todas as suas frases  é inconsistente.


3. Se a linguagem contiver **negação**  então o juizo [^2]
>  “**se** $$\,\{A_1,\cdots,A_\kappa\}\,$$ é uma conjunção válida  **então**  $$\{B_1,\cdots,B_n\}\,$$ é uma conjunção válida”  
> é equivalente ao juizo
>  “a conjunção $$\,\{A_1,\cdots,A_k,\neg B_i\}\,$$ é inconsistente”


4. Numa lógica monótona , para toda a asserção $$\,A\,$$,  “**se** a conjunção $$\,\{B_1,\cdots,B_n\}\;$$ é  válida **então** a conjunção$$\;\{A,B_1,\cdots,B_n\}\;$$ é  válida” .

Este ou outro conjunto de regras lidam com **juizos**  sobre o significado das asserções. Assim são juizos construções como


    - **absurdo** 
    - <conjunção> **é válida**
    - <conjunção> **é inconsistente**
    - **se** <precedente> **então** <conclusão>

A construção **se**  $$\mathcal{P}$$**então** $$\mathcal{C}$$    ****pode ****ser interpretada de várias formas, nomeadamente

        1. sempre que  $$\mathcal{P}$$ ocorre também ocorre $$\mathcal{C}$$    $$\equiv$$    juizos  interpretados como eventos
        2. $$\mathcal{P}$$ é causa suficiente para $$\mathcal{C}$$   $$\equiv$$    juizos interpretados como  causa-efeito
        3. $$\mathcal{P}$$ é evidência que assegura $$\mathcal{C}$$     $$\equiv$$  visão epistémica dos juizos



Ambas as noções (validade e inconsistência) podem ser definidas de forma sintática e de forma semântica.


## Contexto Sintático (Teoria da Prova)

No **contexto sintático** o objetivo de uma lógica formal $$\mathcal{L}\,$$ concretiza-se através de uma **relação de inferência**  $$\,\vdash\,$$  determinada por

    -  um conjunto de **axiomas** que ****são fórmulas válidas por definição, e 
    - por um conjunto de **regras de inferência** que constroem uma nova asserção válida, a **conclusão** da regra, a partir de outras asserções, ditas as **hipóteses** da regra.


As *hipóteses* também se designam por **assunções**.  *No contexto sintático a noção de validade  é determinada por* ***provas****.* 

Sintaticamente uma prova é um grafo orientado, acíclico, com raiz  (“rooted acyclic diagram”) que tem fórmulas como nodos. A raiz do diagrama designa-se por **conclusão** da prova. 

![](https://paper-attachments.dropboxusercontent.com/s_6A44FE719A4E89474C4B5EFC480915F89A0894F531E9847B6D570EC6C7465160_1600962530619_prova0.png)


A relação de inferência ocorre numa prova bem construída de duas formas:

    - As “sources” do diagrama (nodos sem antecedentes)  são **axiomas** da lógica, e podem ocorrer em qualquer prova, ou então ****são **específicos** de uma determinada prova e designam-se por **assunções** dessa prova.
    - Os restantes nodos da prova são construídos por aplicação das **regras de inferência**: um nodo pertence à prova se é conclusão de uma regra de inferência cujas hipóteses pertencem à prova.

Se existe uma prova bem construída com assunções $$\,A_1,\cdots,A_\kappa\,$$e conclusão $$B$$ ,  escreve-se

                                          $$A_1,\cdots,A_\kappa \vdash B$$

No contexto sintático temos

    - *Uma fórmula é* ***válida*** *(ou* ***teorema)*** *se e só se é um axioma ou então é a conclusão de uma prova cujas assunções são válidas.*
    - Uma conjunção $$\,\Gamma\,$$ é **válida** se todas as fórmulas $$\,A\in\Gamma\,$$ são válidas
    - Uma conjunção $$\,\Gamma\,$$ é **inconsistente**  se e só se , para toda a fórmula $$\,C\in\mathcal{L}\,$$,  existe uma prova bem construída $$\,\Gamma\vdash C\,$$.


| Note-se que, sendo $$\,\Gamma\,$$ inconsistente, consegue-se provar ambas as inferências $$\,\Gamma\vdash C\,$$ e $$\,\Gamma\vdash\neg C$$ ; isto é, prova-se a partir das assunções em $$\,\Gamma\,$$ que qualquer fórmula $$\,C\,$$ e a sua negação $$\,\neg C\,$$ são conclusões bem construídas. |

    

No contexto sintático uma **teoria**  é um subconjunto da lógica  $$\,\mathcal{T}\subseteq \mathcal{L}\,$$ que é fechado pela relação de inferência; isto é,  se as assunções $$\,A_1,\cdots,A_\kappa\,$$ são elementos da teoria $$\,\mathcal{T}\,$$ e se a inferência anterior se verifica então a conclusão $$\,B\,$$ também é elemento dessa teoria $$\,\mathcal{T}$$ .



----------

**Exemplo**
As fórmulas da Lógica Proposicional são geradas por um conjunto de símbolos (ou variáveis) proposicionais $$\,\mathcal{P}\,$$, uma constante  $$\,\bot\,$$(absurdo ou $$\,\mathtt{Falso}\,$$) e a conetiva  binária $$\,\to\,$$ (implicação).

Com estas fórmulas podem ser definidas várias Lógicas Proposicionais dependendo da forma como se define a relação de inferência $$\,\vdash\,$$; nomeadamente do conjunto de axiomas e regras de inferência.

Por exemplo, a chamada *Lógica Proposicional Intuicionista* tem uma relação de inferência definida por três axiomas: 

    - $$\,\vdash\,A\to (B\to A)\qquad$$
    - $$\,\vdash (A \to B) \to (A \to (B  \to C)) \to (A \to C)$$
    - $$\,\vdash \bot \to A\qquad$$            *Ex Falso Quodlibet* 

uma abreviatura

    - $$\neg A \;\equiv\; A \to \bot$$

e uma regra de inferência

    - $$\,A\,,\,A\to B\vdash B\qquad$$*Modus Ponens* 

para quaisquer fórmulas $$A,B,C$$.


| O uso de conectivas $$\,\lor\,$$ e $$\,\land\,$$em Lógica Proposicional Intuicionista requer um novo conjunto de axiomas<br><br>    - $$(A\,\lor\,B)\,\to\,(B\,\lor\,A)$$<br>    - $$A \,\to\, (A \,\lor\, B)$$<br>    - $$(A\,\land\,B)\,\to\,(B\,\land\,A)$$<br>    - $$(A\,\land\,B)\,\to\,A$$<br>    - $$\,\,$$$$(A\to C) \,\to\,(B\to C)\,\to\,(A\lor B \to C)\;$$ “*eliminação da disjunção”*<br>    - $$A \,\to\,B\,\to\,(A\land B)$$                                          “*introdução da conjunção*” |


Um outro exemplo é a *Lógica Proposicional Clássica* cuja relação de inferência acrescenta, aos da Lógica Intuicionista, um quarto axioma.

    - $$\,\vdash\,(\neg A \to \bot) \,\to\,A\qquad$$*Reductio Ad Absurdum* [^3] 

e abreviaturas

    - $$A\,\lor\, B \;\equiv\; \neg A \, \to\, B$$
    - $$A \,\land\,B\;\equiv\;\neg\, (A\,\to\,\neg B)$$

Um terceiro exemplo é a *Lógica Proposicional Mínima*  que se obtém da intuicionista removendo o axioma “ex falso quodlibet”.

Vimos que uma teoria é qualquer conjunto de fórmulas fechado pela relação de inferência. Aqui as conectivas $$\,\bot\,$$ e  $$\,\lor\,$$ têm um paper especial . Uma teoria  $$\,\mathcal{T}\;$$ que contenha estas duas conetivas é **consistente** se não é vazia e não contém a fórmula $$\,\bot\,$$. A teoria $$\,\mathcal{T}\,$$  é **prima** se for consistente e se verifica  $$\;A\lor B \in \mathcal{T}\;\Rightarrow \;A\in\mathcal{T} \;\text{ou}\;B\in\mathcal{T}$$ para todos $$\,A,B\,$$.
 

----------
## Contexto Semântico (Teoria dos Modelos)

Provas determinam validade das fórmulas de uma forma meramente sintática.  A **semântica** da lógica, porém, determina a validade das fórmulas associando-as a estruturas matemáticas concretas: o “mundo real”.

Formalmente a semântica é definida por uma estrutura algébrica dada por um domínio $$\,W\,$$e um conjunto de relações sobre esse domínio.  Sendo $$\,n\,$$ o número de variáveis usadas numa determinada lógica $$\,\mathcal{L}\,$$, um elemento $$\,w\in W^n\,$$ designa-se por **mundo** para a interpretação de ****$$\,\mathcal{L}\,$$.

Uma **interpretação** de $$\,\mathcal{L}\,$$ é uma função $$\,\pi\,$$ que associa a cada fórmula $$\,A(x_1,\cdots,x_n)\,$$ , com $$n$$ variáveis livres,  uma relação $$\,\pi_A\subseteq W^n$$.  

Para um qualquer  $$\,w\in W^n\,$$, escreve-se $$\,w\models A\,$$  para indicar que a fórmula $$A$$ é **verdadeira** no mundo $$\,w\,$$. Note-se que   $$\,w\models A\,$$ é apenas uma outra forma de escrever
                                                     $$\,w\in \pi_A$$
interpretando $$\,\pi_A\,$$ como um conjunto de mundos. Os mundos $$\,w\,$$ nos quais $$A$$ é verdadeiro, designam-se por **modelos** de $$\,A\,$$.

Alguma notação adicional relativa a conjuntos de fórmulas  $$\,\Gamma\equiv \{A_1,\cdots,A_\kappa\}\,$$


    - Escreve-se $$\,w\models\Gamma\,$$ quando $$\,w\,$$ valida toda a fórmula  $$\,A\in \Gamma\,$$;  ou seja
                                                  $$\forall\,A\in\Gamma\;\centerdot \;w\models A$$.
        Os *modelos* de $$\,\Gamma\,$$, i.e. o conjunto dos mundos onde todos os $$\,A\in \Gamma\,$$são verdadeiros, coincide com a interseção dos conjuntos dos modelos dos vários $$A$$’s em $$\,\Gamma$$ .
                                                                           $$\pi_{\Gamma}\;\equiv\;\bigcap_{A\in \Gamma}\,\pi_{A}$$


    - Escreve-se   $$\Gamma \models B\;$$ quando, para todo $$\,\omega\,$$ , se  $$\,\omega\models \Gamma\;$$ então também  $$\,\omega\models B\,$$.
    
    - $$\,\Gamma\,$$é **inconsistente** ou **falso**  se  nenhum mundo $$\,\omega\,$$ valida $$\,\Gamma\,$$.  Ao invés, $$\,\Gamma\,$$ é **satisfazível**  se existe  um mundo $$\,\omega\,$$ que valida $$\Gamma$$.
    
    - $$\,\Gamma\,$$ é **tautológico** ou **verdadeiro**  se todo o mundo $$\,\omega\,$$ valida $$\,\Gamma\,$$.  Ao invés, $$\,\Gamma\,$$ é **refutável** se existe um mundo $$\,\omega\,$$  que não valida  $$\Gamma\,$$.



----------

**Exemplo**
A interpretação da Lógica Proposicional Clássica usa como “mundo real” o conjunto dos valores booleanos $$\,\{0,1\}\,$$ equipado com a soma $$\oplus$$ (**xor**) e a multiplicação $$\,\cdot\,$$ (**and**). 
A  estrutura algébrica assim definida é um *corpo (“*[*field*](https://en.wikipedia.org/wiki/Field_(mathematics))*”)*; mais concretamente é um [*corpo finito*](https://en.wikipedia.org/wiki/Finite_field) **representado por $$\,\mathbb{F}_2\,$$.$$\,$$
Exemplos

    - A interpretação do símbolo $$\,\bot\,$$ é a relação vazia $$\,\{\,\}\,$$. 
         i.e.,  $$\;a\models \bot\quad$$ se e só se $$\quad a\in \{\,\}$$
    - A interpretação da conetiva implicação $$\,\to\,$$  é a relação binária
                                     $$I\;\equiv\;\{(a,b)\in \mathbb{F}_2\times\mathbb{F}_2\,|\, a = a \cdot b \}$$
        i.e.  se $$\;a\models A\;\;$$ e $$\;\;b\models B\;\;$$ então $$\;\;(a,b)\models A\to B\;\;$$ se e só se $$\;(a,b)\in I\,$$.

Para a Lógica Proposicional Intuicionista usamos outro tipo de semântica: a dos “mundos possíveis”. Tomamos a lógica definida por um conjunto de símbolos proposicionais $$\,\mathcal{P}$$, variáveis $$\,\mathcal{V}\,$$ e conectivas$$\,\{\bot, \to, \land\}\,$$.  Um mundo possível é uma sequência finita de fórmulas sem variáveis  (“ground formulas”) 

                                       $$\alpha \;=\;\langle\,\alpha_0,\alpha_1,\cdots\,\alpha_n\,\rangle$$ [^4]

tal que a sequência vazia $$\,\varepsilon \,$$ é um mundo possível e nenhum $$\,\alpha_j\,$$  é conclusão de uma prova intuicionista  cujas assunções sejam fórmulas  $$\,\alpha_i\,$$ com $$\,i<j\,$$. 
Representamos por $$\,\bar\alpha\,$$ o conjunto de todas as fórmulas inferíveis  dos $$\,\alpha_j$$s; i.e. $$\,u \in \bar\alpha\,$$ sse $$\;\{\alpha_0,\cdots\,\alpha_n\}\vdash u\;$$. O mundo $$\,\alpha\,$$ é inconsistente quando $$\,\bot \in \bar\alpha\,$$. Os mundos possíveis estão  parcialmente ordenados pela relação de  prefixo: $$\,\beta \succeq \alpha\,$$ quando $$\,\alpha\,$$ é um prefixo de $$\,\beta\,$$.
Nestas circunstâncias define-se

        - se $$\alpha\;$$ é inconsistente então $$\;\alpha\models\, A\;$$ para todo $$A\,$$ (incluindo $$\,\bot\,$$).

No que se segue assume-se que $$\,\alpha\,$$ é consistente, $$\;p\in\mathcal{P}\;$$ e $$\,A,B\;$$ são fórmulas arbitrárias.

        - $$\alpha\,\models\!\!\!\!\!/\bot$$
        - $$\,\alpha \models p\;$$              quando $$\,p\in \bar\alpha$$ [^5]  
        - $$\alpha\models A\,\land\,B\quad$$quando $$\;\alpha\models A\,$$ e $$\;\alpha\models B\,$$
        - $$\alpha \models A \to B\;$$   quando para toda todo o mundo $$\,\beta\succeq \alpha$$   tal que   $$\,\beta  \models A\;$$ verifica-se  $$\;\beta \models B$$ .

É simples provar que, com esta semântica, a lógica proposicional intiucionista (sem disjunções) é monótona, correta e completa. [^6]

A introdução da disjunção e a prova da sua completude é mais complexa: o documento [+Cap_1a_disjuncao](https://paper.dropbox.com/doc/Cap_1a_disjuncao-4wycdeZqci3HSjF9M29tJ) tem uma análise desta questão.

----------


## Correção, Completude e Decidibilidade

Uma vez que numa Lógica Formal surgem duas abordagens distintas às noções de validade e inconsistência (a sintática e a semântica) faz sentido relacionar estes  dois conceitos. 
Recorde-se que a validade sintática é apenas uma relação entre conjuntos de fórmulas, mas a validade semântica é uma relação entre fórmulas e estruturas matemáticas num “mundo real”.

A **correção** de uma lógica $$\,\mathcal{L}\,$$ resume-se na frase: *“tudo o que é inferível é verdadeiro”.* Formalmente, para todo o conjunto de hipóteses $$\,\Gamma\,$$ e conclusão $$\,A\,$$, tem-se


                                  $$\Gamma\vdash A\quad$$ implica $$\quad \Gamma\models A$$
                                

Informalmente a correção exprime a confiança que se tem no mecanismo de inferência: se for possível construir uma prova então aquilo que se provou é garantidamente verdadeiro.

A **completude** é a propriedade que se resume na afirmação: *“tudo o que é verdadeiro pode ser provado”*.  Formalmente

                                $$\,\Gamma\models A\quad$$implica $$\quad \Gamma\vdash A$$
                                

Informalmente esta propriedade garante que o mecanismo de prova é suficientemente poderoso para conseguir provar como verdadeiro tudo o que realmente é verdadeiro.

Para provar que uma lógica é correta basta provar: [^7]

    -  que a interpretação de qualquer axioma é a relação total.
    - que, em cada regra de inferência, com a assunção da validade semântica das hipóteses conclui-se a validade semântica da conclusão. 
    

Nas Lógicas Proposicionais é simples usar este princípio para concluir a correção.

Já a completude é algo bastante mais difícil de  verificar e mesmo a análise de lógicas simples como a proposicional tem provas de completude que saem fora do âmbito introdutório deste capítulo.

----------

A verificação da completude e da correção assenta na capacidade de o verificador construir provas $$\,\Gamma\vdash A\,$$ ou  contra-modelos de $$\,\Gamma\models A\,$$: i.e. um modelo $$\,w\,$$ tal que $$\;w\models\Gamma\;$$e $$\;w\models\!\!\!\!\!/ A$$ . [^8]
Dado que tanto provas como modelos são, em princípio, objetos de domínios enumeráveis, é necessário saber se, a partir de descrições do par $$\,(\Gamma, A)\,$$, é possível computar a prova, o modelo ou ambos.
Mesmo que a computação direta não seja possível é indispensável saber decidir, computavelmente, se os objetos prova e modelo existem.

Estas questões, computáveis por natureza, estão na base da construção de ferramentas computacionais de apoio à lógica. Por isso estão na base dos objetivos desta disciplina. 
A noção fundamental que domina todas estas questões (nomeadamente a viabilidade dos objetivos da disciplina) é a  de **decidibilidade**; por isso vamos em seguida falar um pouco dela.


----------

Só para lógicas particularmente simples, como a Lógica Proposicional (PROP), é possível  computar diretamente provas ou modelos a partir do par assunções-conclusão $$\,(\Gamma,A)\,$$. 
Porém em lógicas de 1ª Ordem (FOL)  ou em Aritmética é necessário usar uma forma indireta de obter informação computacional sobre essas entidades. Para isso recorre-se a duas noções essenciais: a noção de **teoria**   e a noção de **decidibilidade.** Mais concretamente, a noção de **teoria decidível**. [^9]
 

Uma teoria $$\,\mathcal{T}\subseteq \mathcal{L}\,$$ diz-se **decidível** (aka **computável)** se existe um algoritmo específico de $$\,\mathcal{T}\,$$ (dito de decisão) que sob input de uma fórmula arbitrária $$\,A\in\mathcal{L}\,$$  termina sempre; adicionalmente termina com a mensagem *sucesso* ****** *quando*  $$A\in\mathcal{T}\,$$e com a mensagem *falha*  quando $$A\mathbin{\in\!\!\!\!\!/}\mathcal{T}\,$$. 

A teoria $$\,\mathcal{T}\,$$ é **semidecidível**  (aka **recursivamente enumerável**)  quando, sob um input arbitrário $$\,A\in\mathcal{L}\,$$, caso seja $$\,A\in\mathcal{T}\,$$ então o algoritmo de decisão  termina com mensagem *sucesso;* porém*,* quando $$\,$$$$\,A\mathbin{\in\!\!\!\!\!/}\mathcal{T}\,$$, o algoritmo de decisão pode ou  não terminar; se terminar então termina com a mensagem *falha*.


Para a construção computável de provas ou modelos coloca-se ainda  a questão de saber se uma teoria $$\,\mathcal{T}\,$$ é **finitamente axiomatizável (** i.e. ****a sua relação de inferência $$\,\vdash\,$$ é definida com um número finito de regras de inferência e um conjunto finito de axiomas), **recursivamente** **axiomatizável** (um conjunto recursivo de axiomas) ou nenhum deles.  A Aritmética de Peano e a de Pressburger não são finitamente axiomatizáveis mas são ambas recursivamente axiomatizáveis; isto torna-as semi-decidíveis. Poré a Aritmética de Pressburger é decidível [^10] 



----------

Ferramentas do tipo  “model checker” ou “solver”  só funcionam corretamente em teorias decidíveis. No entanto  porque existem teorias que, não sendo decidíveis ou finitamente axiomatizáveis, são importantes como descrições de problemas reais (por exemplo, a Aritmética), está-se constantemente à procura de **fragmentos decidíveis** dessas teorias. Em grande medida este é um dos objetivos da Teoria dos Modelos.

Ao longo deste curso as  propriedades  de correção, completude, decidibilidade e axiomatização finita são cruciais  para o desenvolvimento e aplicação apropriada das ferramentas computacionais que permitem resolver os “grandes” problemas modelados em lógica.

As Lógicas Proposicionais (PROP) são lógicas corretas e a lógica clássica é também completa. em que, com um número finito de variáveis proposicionais, qualquer teoria é decidível e finitamente axiomatizável. Isto traz imensas vantagens na construção de ferramentas e é por isso que estas lógicas são a base deste curso. [^11] [^12]

Quando se passa para a Lógica de 1ª Ordem (FOL) nomeadamente para a Aritmética,   já não é possível fazer a mesma afirmação. Gödel provou (1931) a incompletude da Aritmética e Church e Turing (1936) a sua indecidibilidade;  esses factos tiveram consequências quase catastróficas para a Lógica da  altura; de certa  forma pode-se afirmar que toda a Ciência da Computação nasceu da forma como Turing  os interpretou. [^13]


----------
# Algoritmos de Satisfação Proposicional

A Lógica Proposicional tem uma descrição muito simples mas os seus algoritmos principais, nomeadamente o algoritmo de  $$\,\mathsf{SAT}\,$$, exigem representações específicas  para poderem ser razoavelmente eficientes.

Nesses algoritmos são usados, essencialmente, dois tipos de representações ou estruturas de dados: **formas normais** e **diagramas de decisão binária (BDD’s)**.

Os algoritmos $$\,\mathsf{Eval}\,$$ e $$\,\mathsf{SAT}\,$$ usados  nas funções booleanas exigiam que cada função fosse apresentada com um  conjunto de bit-strings de tamanho igual ao seu número de variáveis. Cada bit-string nesse conjunto descreve um dos monómios,  representando  os expoentes das várias variáveis; a soma dos monómios está implícita na representação do conjunto de strings. 
Os algoritmos ignoram o significado lógico desses elementos e limitam-se a manipular as componentes dessa estrutura de dados.

É esta mesma abordagem que se usa nas fórmulas proposicionais: tanto as formas normais como as BDD’s são estruturas de dados e os diversos algoritmos ignoram a interpretação da estrutura e apenas se limitam a manipular as suas componentes.


## Formas Normais

Estruturalmente as formas normais são simples conjuntos de conjuntos de **literais**. 

Um **literal** é um símbolo proposicional $$\,x\,$$ ou a sua negação $$\,\neg x\,$$. Os conjuntos de literais designam-se por **cláusulas** e os conjuntos de cláusulas são as **formas normais**.

----------

**Exemplo** 
A seguinte estrutura

                                       $$\{\,\{\neg x_1, x_2 , \neg x_3, x_4\}\,,\,\{x_1,\neg x_2, \neg x_3, \neg x_4\}\,\}$$

é uma forma normal formada por duas cláusulas com 4 literais cada. [^14]

----------

Por si só uma forma normal não tem qualquer significado lógico: é apenas a estrutura de dados que os vários algoritmos manipulam. Para estabelecer uma ligação à Lógica Proposicional é preciso incluir as conetivas lógicas que ligam os vários literais numa cláusula e as várias cláusulas entre si. [^15]

Nas **Formas Normais Conjuntivas** (“conjunctive normal forms” ou **CNF**'s), as cláusulas são interpretadas como disjunções de literais e a CNF é interpretada como a conjunção das interpretações das cláusulas.

Como CNF, o exemplo acima é interpretado como a  fórmula
                                        $$(\neg x_1 \lor x_2\lor \neg x_3 \lor x_4)\,\land\, (x_1\lor \neg x_2 \lor \neg x_3 \lor \neg x_4)$$

As **Formas Normais Disjuntivas (DNF**’s**)** têm uma interpretação dual da anterior: as cláusulas são interpretadas como conjunções de literais e a DNF é interpretada como a disjunção das interpretações das cláusulas.

Como DNF, o exemplo anterior é interpretado como a fórmula

                                  $$(\neg x_1 \land x_2\land \neg x_3 \land x_4)\,\lor\, (x_1\land \neg x_2 \land \neg x_3 \land \neg x_4)$$

Toda a fórmula proposicional pode ser representada tanto como CNF como DNF. O algoritmo de construção da forma normal é relativamente fácil de descrever: percorre recursivamente a árvore sintática da fórmula. No entanto é fácil verificar que a sua complexidade no pior caso é exponencial. Nomeadamente tem complexidade exponencial no pior caso o algoritmo que a partir da CNF que descreve uma fórmula $$\,\varphi\,$$ constrói a DNF que descreve a mesma fórmula.

O algoritmo **SAT**, conhecido por **algoritmo de Davis-Putnam-Logemann-Loveland**, é o algoritmo base a partir do qual todas as melhorias de eficiência têm sido desenvolvidas. O algoritmo segue uma estratégia conhecida por **split-and-bound,** que já foi usada nas funções booleanas e vai ser usada noutras situações como veremos em seguida. [^16]


----------

**SAT**
OBJETIVO dada uma forma normal conjuntiva  $$\,F\,$$ ,  pretende-se verificar se é insatisfazível (**unsat**).

ALGORITMO

1. Simplifica-se  $$F$$, eliminando cláusulas redundantes e substituindo as restantes  por cláusulas equivalentes com menos literais. 
2. Deteta-se  na forma simplificada uma eventual solução trivial do problema. Se existir o algoritmo termina e devolve essa solução. Se não existir,  prossegue com os restantes passos.
3. Escolhe-se uma variável $$\,x\,$$ segundo um critério adequado e procede-se ao **split** de $$F$$ em duas outras formas  $$\,F_0\,\equiv\,\neg x \land F\;$$   e  $$\;F_1 \equiv x \land F\;$$.  Recursivamente aplica-se a $$\,F_0\,$$ e $$\,F_1\,$$ este mesmo algoritmo.
4. Combina-se o resultado das duas chamadas recursivas (**bound**) no resultado de $$F$$.
----------

São essenciais as formas como se concretiza cada um destes passos e como essa concretização se relaciona com a estrutura das formas normais. O passo da simplificação é onde se concentra grande parte do esforço: é necessário detetar cláusulas redundantes e remover ou simplificar cláusulas cuja informação seja nula ou já esteja contida na informação de outras cláusulas.

Neste momento do nosso curso não é muito relevante discutir estes detalhes que por si só poderiam ocupar toda a disciplina.


## Diagramas de Decisão Binária

Os Diagramas de Decisão Binária (“binary decision diagrams” ou **BDD**'s) são uma representação alternativa de fórmulas proposicionais. As BDD’s são estruturas de dados compactas com capacidade para gerar algoritmos que manipulam fórmulas proposicionais de grandes dimensões de forma muito eficiente. De facto BDD’s com uma boa ordenação das variáveis pode lidar eficientemente com fórmulas de alguns  milhares de variáveis. [^17]

No que se segue vamos considerar sempre fórmulas com $$\,n\,$$ variáveis livres enumeradas como $$\,x_1, x_2, \cdots, x_n\,$$. No conjunto das variáveis está definida uma ordem crescente com a enumeração: i.e. $$\,x_i < x_j\,$$ se e só se $$\,$$ $$\,i< j$$. Na terminologia das BDD’s diz-se que os nossos diagramas são sempre **ordenados**.

Qualquer fórmula proposicional $$\,f\,$$ , com a variável livre $$x$$,   pode-se sempre escrever como
                                                 $$f \;\equiv\; (x \land f_{x\gets 1}) \,\lor\, (\neg x \land f_{x\gets 0})$$
Obviamente,  $$\,f\,$$ é **independente de** $$x\,$$ se e só se  $$\,f_{x\gets 0}\,\equiv\,f_{x\gets 1}\,\equiv\,f$$.

Esta é a origem da descrição da fórmula $$\,f\,$$ como uma **árvore de decisão** (“decision tree” ****ou **DT**). 

Os nodos de uma árvore de decisão são sempre marcados com variáveis ou então com as constantes $$1$$ e $$0$$. De forma a sistematizar as regras de construção de árvore vamos considerar $$\,1\,$$como um símbolo proposicional que, ao contrário das outras variáveis tem um valor lógico fixo, e vamos considerar $$\,0\,$$ como a negação de $$1$$. Vamos também considerar que $$1$$ é supremum dos símbolos proposicionais na ordem que definimos nas variáveis.

A árvore que descreve ****$$f$$ é uma árvore binária que tem, como folhas, nodos marcados com símbolos $$\,1\,$$ e $$\,0\,$$ (como abreviatura de $$\neg 1$$);  a subárvore esquerda é a árvore que representa $$\,f_{x\gets 1}\,$$ e a subárvore direita é a árvore que descreve $$\,f_{x\gets 0}\,$$.


![](https://paper-attachments.dropboxusercontent.com/s_6A44FE719A4E89474C4B5EFC480915F89A0894F531E9847B6D570EC6C7465160_1602684939221_arvore-decisao-0.png)



Por exemplo a árvore de  decisão na figura seguinte


![](https://paper-attachments.dropboxusercontent.com/s_6A44FE719A4E89474C4B5EFC480915F89A0894F531E9847B6D570EC6C7465160_1602685479651_arvore-decisao-1.png)


 descreve a seguinte fórmula [^18]
     $$(x_1 \land x_2\land 0) \,\lor\,(x_1\land\neg x_2 \land x_3\land 1) \,\lor\,(x_1\land \neg x_2\land \neg x_3 \land 0)\,\lor\,(\neg x_1 \land x_3 \land 1)\,\lor\,(\neg x_1\land\neg x_3\land 0)$$
Tomando $$\,1\,$$ como um símbolo proposicional e $$\,0\,$$ como a sua negação, esta fórmula é uma DNF.
Note-se que cada cláusula da DNF representa um caminho ordenado na árvore de decisão ( $$1$$ é o supremum na ordem dos símbolos proposicionais)  sem repetição de símbolos.


----------

**Redução de árvores de decisão**
Uma árvore assim construída não é a forma mais eficiente de descrever fórmulas proposicionais. De facto é simples verificar que a mesma fórmula pode ser descrita por diferentes árvores. Para ter uma árvore única para cada fórmula proposicional é necessário usar uma simplificação designada por **redução das árvores de decisão**.

Suponhamos que uma fórmula $$\,f\,$$ tem uma árvore de decisão em que a subárvore esquerda é equivalente à subárvore direita.

![](https://paper-attachments.dropboxusercontent.com/s_6A44FE719A4E89474C4B5EFC480915F89A0894F531E9847B6D570EC6C7465160_1602689234601_diagrama-decisao-simplificar.png)


Isto é equivalente a afirmar que $$\,A \equiv f_{x\gets 1}\equiv f_{x\gets 0}\;$$ e

                                                    $$\,f \equiv x\land f_{x\gets 1} \lor \neg x \land f_{x\gets 0} \equiv A\,$$
                        Portanto, sempre que aparece uma árvore de decisão em que a subárvore esquerda equivale logicamente à subárvore direita, pode-se substituir toda a árvore pela subárvore.
                        
                Esta é a essência do algoritmo de redução de árvores. Recursivamente percorre-se a árvore do topo para as folhas reduzindo as subárvores e, depois de reduzidas, verificando se são logicamente equivalentes e, se forem, substituindo toda a árvore pela subárvore.

O resultado é uma RBDT (“reduced binary decision tree”).

O teorema fundamental é


> **Teorema:** Cada fórmula proposicional é descrita por uma única árvore de decisão ordenada e reduzida.

Como consequências temos vários corolários que nos ajudam a perceber a importância das BDD’s para o manuseamento de fórmulas proposicionais. [^19]


> **Corolário 1**: Duas fórmulas proposicionais são logicamente equivalentes se e só se são descritas pela mesma árvore de decisão ordenada e reduzida.

Como caso particular deste corolário temos as situações em que uma fórmula é inconsistente ou é uma tautologia. Como fórmulas inconsistentes são logicamente equivalentes a **Falso** (ou  $$0$$) e fórmulas tautológicas são logicamente equivalentes a **Verdadeiro**  (ou $$1$$) então


> **Corolário 2:** Uma fórmula $$\,f\,$$ é **inconsistente** se e só se a RBDT que a descreve se reduz à folha $$0\,$$e é tautológica se e só se essa árvore se reduz à folha $$1\,$$.

Este corolário mostra como o algoritmo de redução implementa um algoritmo de $$\,\mathsf{SAT}$$.


----------

Uma observação que é possível fazer é que as estruturas de dados usadas para descrever árvores binárias não são as mais adequadas para descrever RBDT’s. 

Isto porque, frequentemente, uma RBDT tem subárvores repetidas. A repetição de subárvores não só ocupa espaço desnecessário como, e principalmente, força os algoritmos que percorrem as árvores a computações repetidas e desnecessárias.

Considere-se de novo a árvore que nos serviu de exemplo inicial.


![](https://paper-attachments.dropboxusercontent.com/s_6A44FE719A4E89474C4B5EFC480915F89A0894F531E9847B6D570EC6C7465160_1602693447447_arvore-decisao-1.png)


Nesta árvore repete-se a subárvore de raiz $$\,x_3\,$$ e também as folhas $$\,0\,$$ e $$\,1\,$$. Para economizar espaço e tempo pode-se transformar a árvore  num diagrama substituindo as entidades repetidas por referências à cópia original. 
Desta forma obtém-se o diagrama, que a seguir se mostra, onde se passa de $$9$$ para $$5$$ nodos e $$8$$ para $$6$$ referências


![](https://paper-attachments.dropboxusercontent.com/s_6A44FE719A4E89474C4B5EFC480915F89A0894F531E9847B6D570EC6C7465160_1602693521516_diagrama-decisao-0.png)


O resultado designa-se por **diagrama de decisão binária** (“binary decision diagram” ou BDD). 
Existem muitas formas eficientes de implementar BDD’s tanto em “software” como em “hardware” mas quase todas se baseiam na noção de *dicionário* que nos é familiar da linguagem $$\,\mathtt{Python}$$. 
O dicionário guarda todos os diagramas do problema. Cada diagrama é representado por uma chave (por exemplo, o $$\mathtt{hash}$$ da própria estrutura) a que está associada uma folha ou então um triplo definido por uma variável e as duas chaves que identificam as subárvores já guardadas no dicionário.


----------

Com uma estrutura deste tipo é muito eficiente construir diagramas que representem  conjunções $$\,f\land g$$ e disjunções $$\,f\lor g\,$$ de fórmulas cujos diagramas estão já guardados no dicionário. 

Calcular o diagrama de $$\,\neg f\,$$ a partir do diagrama de $$f$$ é bastante fácil. A maioria dos algoritmos  armazenam um bit extra na raiz para indicar se o diagrama é “positivo”, i.e. representa a fórmula $$f$$, ou é “negativo” representando a fórmula $$\,\neg f\,$$. Por isso a negação limita-se a trocar as folhas $$\,0 \leftrightarrow 1\,$$e trocar [^20] 

Como este não é o objetivo do curso não vamos aqui fornecer detalhes desses algoritmos, que estão disponíveis na documentação complementar desta disciplina.

----------

É preciso ter em conta que apesar dos algoritmos mencionados serem eficientes, um algoritmo genérico que receba como “input” uma fórmula proposicional $$\,f\,$$ (por exemplo, como CNF) e construa a respetiva RBDT tem complexidade exponencial, no pior caso.

Por isso tentar usar  BDD’s para implementar um algoritmo SAT de que tenha uma CNF como “input” , aproveitando o facto de o algoritmo de $$\mathsf{SAT}$$ nas BDD’s reduzidas ter complexidade constante, continua a ter complexidade exponencial (no pior caso) porque a conversão $$\text{CNF} \to \text{RBDT}\,$$ tem complexidade exponencial. [^21]

Normalmente as BDD’s são usadas quando é possível criá-las a partir de outras BDD’s mais simples ou então diretamente a partir da descrição do problema que se pretende resolver. Esta é a estratégia que veremos quando se estuda “Model Checking”  em sistemas dinâmicos.


----------

A estratégia usada para modelar, usando refinamento, um problema qualquer $$\;\mathcal{P}\;$$usando formas normais difere substancialmente da estratégia usada para modelar o mesmo problema usando BDD’s.

Suponhamos que o problema $$\;\mathcal{P}\;$$se decompõe em subproblemas $$\;\langle\,\mathcal{P}_1,\cdots,\mathcal{P}_n\,\rangle\;$$e se pretende construir o modelo de $$\;\mathcal{P}$$ , na forma de uma fórmula $$\,\phi(\mathcal{P})\,$$que se submete como “input” a um algoritmo $$\mathsf{SAT}$$.

Usando formas normais a estratégia seria essencialmente formada pelos seguintes passos:

    1. Usando esta estratégia do refinamento ou partindo de soluções atómicas, constroem-se os modelos $$\;\phi(\mathcal{P}_i)\;$$ , dos diferentes subproblemas,  sob a forma de proposições. [^22]
    2. A forma como os subproblemas se compõem para construir $$\;\mathcal{P}\;$$vai permitir construir a fórmula $$\,\phi(\mathcal{P})$$. Isto é, teremos um algoritmo  $$\;\phi(\mathcal{P}_1),\cdots,\phi(\mathcal{P}_n)\,\leadsto\,\phi(\mathcal{P})\,$$.
        A fórmula $$\;\phi(\mathcal{P})\;$$ tem uma forma genérica que depende deste algoritmo. Normalmente não é uma forma normal.
    3.  Converte-se $$\,\phi(\mathcal{P})\;$$ para uma forma normal (CNF ou DNF) e submete-se o resultado ao algoritmo  $$\,\mathsf{SAT}\,$$.
    

A dificuldade desta abordagem está no último passo: resolver o problema SAT a partir da CNF ou DNF. [^23]

Em alternativa, a estratégia  usando BDD’s tem os seguintes passos: 

    1. Usando esta estratégia do refinamento ou partindo de subproblemas  atómicos, constroem-se modelos $$\;\mathsf{bdd}(\mathcal{P}_i)\;$$ dos diferentes subproblemas sob a forma de diagramas  de decisão binária ordenados  reduzidos. [^24]
    2. A forma como os subproblemas se compõem para construir $$\;\mathcal{P}\;$$pode permitir construir $$\,\mathsf{bdd}(\mathcal{P})$$. Ou seja, pode existir um algoritmo  $$\;\mathsf{bdd}(\mathcal{P}_1),\cdots,\mathsf{bdd}(\mathcal{P}_n)\,\leadsto\,\mathsf{bdd}(\mathcal{P})\,$$ que construa eficientemente o diagrama ordenado e reduzido que modela o problema $$\,\mathcal{P}$$ a partir de modelos similares dos subproblemas $$\,\mathcal{P}_i\,$$. [^25]
    3. Como o modelo $$\,\mathsf{bdd}(\mathcal{P})\,$$  já é um diagrama reduzido, a simples análise do diagrama permite concluir se é insatisfazível ou tautológico em tempo constante. [^26]

A dificuldade desta segunda abordagem está no 2º passo: pode ser que exista o algoritmo aí referido mas também pode ser que não exista tal algoritmo. Ao invés nas formas normais o 2º passo é quase sempre mais simples de realizar. [^27]

# Aritmética Linear Inteira [^28]

Para além das Lógicas Proposicionais este curso necessita de lógicas que lidam com inteiros.
Necessitamos da Aritmética que permite usar as operações básicas sobre inteiros, constantes $$0$$ e $$1$$, somas $$+$$, multiplicações $$\times$$ , as relações de igualdade $$=$$ e de ordem $$<\,$$ e funções com elas construídas.


A  **AP** é uma linguagem poderosa que usa quantificadores $$\,\exists\,$$e $$\forall\,$$ sobre os objetos da lógica (os inteiros) mas também, como no *princípio da indução*, sobre os próprios predicados.  É o princípio da indução que permite definir funções recursivas sem as quais não seria possível definir as funções básicas da aritmética (somas e multiplicações inclusive). [^29]

Por isso a $$\mathsf{AP}\,$$ é uma linguagem de 2ª ordem sobre um domínio infinito (os inteiros não-negativos)  e não é nem completa nem decidível.  Também, devido à presença do princípio da indução, não é finitamente axiomatizável.

Assim é impossível construir um algoritmo que implemente completamente a inferência da **AP** **.**

O uso de ferramentas computacionais na Aritmética implica que elas só sejam válidas em subteorias decidíveis. Tais teorias designam-se por **fragmentos decidíveis** da Aritmética.

A **LIA** (“linear integer arithmetic”) é um tal fragmento relevante não só para os problemas de Programação Inteira mas também para as aplicações dos SMT’s que são o principal objeto deste curso.

Esta lógica deriva de um exemplo importante de um fragmento decidível da **AP** designado por  [**aritmética de Presburger**](https://en.wikipedia.org/wiki/Presburger_arithmetic)**.** Esta é uma lógica com igualdade $$=$$, as constantes $$0$$ e $$1$$ e somas $$+$$ mas não multiplicações genéricas. A axiomatização inclui o princípio da indução para qualquer predicado de 1ª ordem.

A aritmética de Presburger é correta, completa e decidível. No entanto, devido à presença do princípio da indução, não pode ser definida por um conjunto finito de axiomas de 1ª ordem e, por isso, não é finitamente axiomatizável, mas é decidível por eliminação de quantificadores, embora com complexidade muito elevada (duplamente exponencial).


![](https://paper-attachments.dropboxusercontent.com/s_6A44FE719A4E89474C4B5EFC480915F89A0894F531E9847B6D570EC6C7465160_1634748219907_aritmeticas.png)


A **LIA** usada pelos **SMT** contornam esta questão não usando o princípio da indução e restringindo-se a fragmentos sem quantificadores ou com procedimentos específicos . Desta forma já é possível definir algoritmos da SAT e de inferência específicos  de cada teoria. [^30]


> A  **LIA** é uma lógica com igualdade cujos objetos são as constantes $$0$$ e $$1$$, as somas $$\,a+b\,$$, o simétrico aditivo $$\,-a\,$$, o operador binário $$\, <\,$$ (uma ordem total)  e o operador ternário  $$\,\mathbf{ite}\,$$.   O objeto $$\,\mathbf{ite}(a,b,c)\,$$ interpreta-se como
                                                  **$$\,\mathsf{if}\;a\;\mathsf{then}\;b\;\mathsf{else}\;c\,$$
**> Nesta lógica todo $$\,a\neq 0\,$$ é associado ao valor lógico $$\mathtt{True}$$ e $$0$$ é associado ao valor lógico $$\mathtt{False}$$.

Note-se que esta aritmética tem somas e subtrações mas não tem multiplicações arbitrárias $$\, a\times b\,$$.  Também não tem a relação de divisibilidade  $$\,a| b\,$$ ($$a$$ divide $$b$$) . 
Tem porém uma forma de multiplicação $$\,a\cdot c\,$$, designada por *multiplicação escalar*, cujos argumentos são um objeto arbitrário $$\,a\,$$ e uma constante $$\,c\,$$. A multiplicação escalar é apenas uma abreviatura de uma soma      

                           $$a\cdot c \;\equiv\;\left\{\begin{array}{lr}a + a + \cdots + a\quad(c\,\text{vezes}) & \text{se}\;c > 0 \\ -(a\cdot (-c)) & \text{se}\;c < 0 \\ 0 & \text{se}\;c = 0\end{array}\right.$$

**Sintaxe**
Os *predicados, designados por* “inequações lineares inteiras” com $$n$$ variáveis livres $$\,x_1,\cdots,x_n\,$$, têm a forma: 

                                                $$\phi\;\equiv\; x_1\cdot c_1 + x_2\cdot c_2+\cdots + x_n\cdot c_n \,\leq\, c_0$$

sendo $$\,c_0,c_1,c_2,\cdots,c_n\,$$ constantes inteiras. O vetor $$\,\bar{c} = (c_0,c_1,\cdots,c_n)\,$$ formado por estas $$n+1$$ constantes determina completamente o predicado.

Os predicados substituem na **LIA** os símbolos proposicionais da Lógica Proposicional. Assim 

    - *literais*  são predicados ou negações de predicados
    - *cláusulas* são conjuntos de literais interpretados como conjunções ou, alternativamente, como disjunções.
    - *fórmulas*  são conjuntos de cláusulas interpretados como conjunções ou como disjunções tal como acontece nas formas normais da Lógica Proposicional.

**Semântica**
Dependendo do tipo de problemas que se pretende resolver (veremos adiante quais) a semântica desta lógica vai ser definida, neste curso,  em três domínios distintos:

    - O domínio dos inteiros não-negativos $$\,\mathbb{N}\,$$. [^31]
    - Os inteiros binários $$\,\{0,1\}\,$$. [^32]
    - Os racionais não-negativos $$\,\mathbb{Q}_+$$.
    

Para cada um destes domínios $$\,D\,$$, um predicado $$\,\varphi\,$$ , com $$n$$ variáveis livres, vai ser interpretado num mundo $$\,w\in D^n$$ de forma a que 

> $$\;w \models \varphi\;$$ tem como valor lógico do objeto $$\,\varphi(w)\,$$ que se obtém substituindo as variáveis livres pelas componentes de $$\,w\,$$.
| No caso do domínio $$\,\mathbb{Q}_+\,$$a substituição é um pouco mais técnica porque a $$\mathsf{LIA}$$ só lida com inteiros. Por isso é necessário escrever os racionais $$\,r\,$$ como pares de inteiros $$\,r \equiv a/b$$ .                                                                                                                                            |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A interpretação das negações, conjunções e disjunções é a usual:<br><br>    - $$w\models \neg \varphi\;$$sse $$\;w\mathbin{\models\!\!\!\!\!/} \varphi$$<br>    - $$w\models \phi \land \varphi\;$$ sse $$\;w\models \phi\,\;$$ e $$\;w\models \varphi\,$$<br>    - $$w\models \phi \lor \varphi\;$$ sse $$\;w\models \phi\,\;$$ ou $$\;w\models \varphi\,$$<br><br>$$\,$$ |

# Problemas de Programação

A palavra “programação” não se restringe à interpretação usual de “programação de computadores”. Tradicionalmente a palavra significa algo mais lato: a noção de **planeamento.** É nesse sentido que iremos usar esta palavra aqui. 

O problema fundamental na lógica  $$\,\mathsf{LIA}\,$$ , tal como na lógica proposicional, é verificar se uma fórmula é inconsistente e, se não for, determinar uma **testemunha** de consistência. No contexto desta lógica, porém, o problema obedece a restrições específicas e tem uma terminologia própria:

Em primeiro lugar, o “input” do problema é sempre uma fórmula dada pela **conjunção** de predicados todos com as mesmas $$\,n\,$$ variáveis livres.


                                                     $$\varphi\;\equiv\;\phi_1\land \phi_2\land \cdots \land \phi_\kappa$$
                                

Cada predicado é determinado por um vetor de $$\,n+1\,$$ inteiros $$\,\bar{c}_{j}\,$$, com $$\,j=1..\kappa\,$$. O inteiro $$\,\bar{c}_{j,i}\,$$ é a $$i$$-ésima componente do $$j$$-ésimo vetor; estes inteiros definem, por isso, uma matriz

                                                                          $$\,{C}\in\mathbb{Z}^{\kappa\times(n+1)}\,$$ 

que descreve completamente a fórmula $$\,\varphi$$.

Consoante a semântica usada a verificação da inconsistência de uma tal fórmula $$\,\varphi\,$$, podem definir-se problemas distintos:

**Programação Inteira (IP)**

A semântica é interpretada no domínio $$\,\mathbb{N}\,$$; para uma fórmula conjuntiva com $$\,n\,$$ variáveis livres os mundos $$\,w\,$$ são vetores de $$\,n\,$$ componentes inteiras positivas; isto é $$\,w\in\mathbb{N}^n\,$$. São estas componentes que podem substituir variáveis em $$\,\varphi\,$$.

Verificar a inconsistência de $$\,\varphi\,$$ é mostrar que, para todo o mundo  $$\,w\in\mathbb{N}^n\,$$ se tem
                                                                     $$w\mathbin{\models\!\!\!\!\!/} \varphi$$
Isto é equivalente a afirmar que, para todo  $$\,w\in\mathbb{N}^n\,$$, existe algum   $$\,j\leq \kappa\,$$ tal que $$\;\phi_j(w)= 0\;$$.
Um contraexemplo da inconsistência  é, por isso,  um mundo $$\,w\,$$ tal que $$\,w \models \varphi\,$$.

Neste modelo semântico é simples verificar que a negação $$\,\neg \phi\,$$ , de um predicado $$\,\phi\,$$ definido pelo vetor $$\,(c_0,c_1,\cdots,c_n)\,$$ ,  é o predicado definido pelo vetor   $$\,(-c_0-1,-c1,\cdots,-c_n)$$.

**Programação Inteira Binária (bIP)**

A semântica é aqui interpretada no domínio $$\,\{0,1\}\subseteq \mathbb{N}\,$$.  Por isso, para uma fórmula   $$\,\varphi\,$$ com $$n\,$$variáveis livres, os mundos são vetores de bits $$\,w\in \{0,1\}^n\;$$.

Por isso todos os mundos  $$\,w\in \{0,1\}^n\;$$que validam $$\,\varphi\,$$nesta semântica binária também validam a mesma fórmula na semântica inteira; logo uma fórmula que seja consistente no problema $$\mathsf{bIP}\,$$ também será consistente no problema $$\mathsf{IP}$$.

Porém o inverso não é verdadeiro; pode existir uma fórmula $$\,\varphi\,$$ que seja inconsistente em termos de mundos $$\,w\in \{0,1\}^n\,$$ mas não seja inconsistente em mundos  $$\,w\in\mathbb{N}^n$$; basta que nenhum mundo $$\,w\in \mathbb{N}^n\,$$que verifica $$\,w\models\varphi\,$$ esteja contido em $$\,\{0,1\}^n\,$$.


| Nesta semântica existe uma forma simples de simplificar predicados. Suponhamos que um predicado é determinado  por um vetor $$\,(c_0,c_1,\cdots,c_n)\,$$; então, para um mundo  arbitrário $$\,w\in \{0,1\}^n\;$$ ,  tem-se <br><br>                         $$\phi(w)\;\equiv\; c_0 \geq w_1\cdot c_1 + \cdots + w_n\cdot c_n$$<br><br>Considere-se apenas a soma do lado direito da comparação $$\,\sigma(w) \equiv \sum_{i=1}^n\,c_i\cdot w_i\,$$. Note-se que as constantes $$c_i$$ podem ser positivas ou negativas. <br><br>O valor máximo de $$\,\sigma(w)\,$$ ocorre quando $$w_i=0$$  , se  $$c_i < 0$$,  e $$w_i=1\,$$ se $$c_i>0$$; portanto o valor máximo é $$\;\sigma_{\max} = \sum_{c_i>0}\,c_i\;$$ .  Do mesmo modo o valor mínimo de $$\,\sigma(w)\,$$ será $$\;\sigma_{\min}\equiv \sum_{c_i<0}\,c_i\;$$. Portanto<br><br>- Se  $$\,c_0 \geq \sigma_{\max}\,$$ então $$\,\phi(w)\,$$ é verdadeiro para todo $$\,w\in \{0,1\}^n\;$$.<br>- Se $$\,c_0 < \sigma_{\min}\,$$ então $$\,\phi(w)\,$$ é falso para todo $$\,w\in \{0,1\}^n\;$$.<br><br>Numa conjunção $$\,\varphi \equiv \phi_1\land\cdots\land \phi_\kappa\,$$ um predicado que é sempre verdadeiro pode ser removido da conjunção. Se existe algum predicado que é sempre falso a conjunção também é sempre falsa. |


**Programação Linear (LP)**

A semântica da $$\,\mathsf{LIA}\,$$ é aqui descrita no domínio dos números racionais positivos $$\,\mathbb{Q}_+\,$$.  O problema $$\,\mathsf{LP}$$ procura determinar se existe um mundo $$\,w\in \mathbb{Q}_+^n\,$$ que satisfaça $$\,\varphi(w)\neq 0\,$$.

Note-se que, neste domínio, $$\,\varphi(w)\,$$ se pode escrever como um sistema de inequações lineares.

                             $$\left\{\begin{array}{rclr}\sum_{i=1}^n\,C_{j,i}\,w_i &\leq& C_{j,0} & \text{para}\; j=1..\kappa\\ w_i &\geq& 0 &\text{para}\; i=1..n \end{array}\right.\quad$$
                             
Como os racionais têm a estrutura algébrica de um corpo, nomeadamente porque neles existe a possibilidade de se efetuar divisões,  é possível usar as técnicas clássicas (semelhantes à  eliminação gaussiana nas equações) para resolver sistemas de  inequações lineares. Algoritmos como [Simplex](https://en.wikipedia.org/wiki/Simplex_algorithm) e o [Método dos Pontos Interiores](https://en.wikipedia.org/wiki/Interior-point_method)   estão na origem dos métodos de otimização linear criados desde essa altura, usam precisamente estas técnicas. [^33]

Como consequência o problema $$\,\mathsf{LP}\,$$tem uma solução muito eficiente: a sua complexidade é, no pior caso, polinomial.  Pelo contrário tanto $$\,\mathsf{IP}\,$$ como $$\,\mathsf{bIP}\,$$ têm, no pior caso, complexidade exponencial. [^34] [^35]


----------
## Algoritmos para a Programação Inteira Binária

Na programação inteira binária a semântica da $$\mathsf{LIA}\,$$ é definida no domínio inteiro $$\,\{0,1\}\,$$; por isso, uma fórmula $$\,\varphi\,$$ genérica e com $$\,n\,$$ variáveis livres tem um conjunto de modelos

                                        $$\,\hat{\varphi}\;\equiv\;\{w \,|\,w\models \varphi\}$$

que é um subconjunto de $$\,\{0,1\}^n\,$$.

O problema $$\,\mathsf{PIB}\,$$ pretende determinar se $$\,\hat\varphi\,$$é vazio e, se não for, apresentar como “testemunha” um elemento desse conjunto.

Porque, aqui, $$\,\hat{\varphi}\,$$ é um subconjunto de um domínio finito, ele próprio é sempre finito.  É esta a característica principal que distingue a $$\,\mathsf{PIB}\,$$ dentro da $$\,\mathsf{PI}\,$$ genérica onde um $$\,\hat{\varphi}\,$$ genérico  pode eventualmente  ser infinito.

Uma outra característica é a ligação à Lógica Proposicional. De facto uma fórmula proposicional escrita como uma $$\,\mathsf{CNF}\,$$ pode ser sempre representada por uma fórmula conjuntiva na $$\mathsf{LIA}\,$$ através das seguintes regras de conversão.


1. Os valores booleanos $$\,\{0,1\}\,$$ são interpretados como inteiros $$\,\{0,1\}\,$$. Uma variável $$\,x\,$$ da lógica proposicional é convertida numa variável inteira $$x$$.  Um literal $$\,\neg x\,$$ é convertido na expressão inteira $$\,1-x\,$$.


2. Uma cláusula disjuntiva $$\,\mathcal{C} \,\equiv\, \{\ell_1 \lor \ell_2\lor\cdots\lor\ell_\kappa\}\;$$  é convertida no predicado
                                                     $$\phi\,\equiv\,\ell_1 + \ell_2 + \cdots + \ell_\kappa\;\geq\; 1$$
                
3. Uma CNF dada por $$\;F \equiv \,\{\mathcal{C}_1,\cdots,\mathcal{C}_r\}\,$$ é transformada na fórmula conjuntiva
                                           $$\varphi \,\equiv\, \phi_1\land \phi_2\land\cdots\land\phi_r$$ 
    em que $$\,\phi_i\,$$ é a representação da cláusula $$\,\mathcal{C}_i\,$$.
----------

**Exemplo**
Considere-se a CNF
                          $$F\,\equiv\,(x\lor\neg y\lor\neg z)\,\land\,(\neg x\lor z\lor w)$$
A conversão de cada uma das suas cláusulas é

    - $$x \lor \neg y \lor \neg z\quad\leadsto\quad x + (1-y) + (1-z) \,\geq\, 1$$
    - $$\neg x \lor z \lor w\quad\leadsto\quad (1-x) + z + w \,\geq\,1$$
    

A fórmula $$\,\varphi\,$$ que codifica $$F$$ será então (após simplificações)

             $$\varphi\,\equiv\,(-x + y + z \leq 1) \,\land\,(x-z-w \leq 0)$$

----------


## Algoritmo “branch-and-bound”

O algoritmo “split-and-bound”, apresentado para o $$\,\mathsf{SAT}\,$$de fórmulas proposicionais, pode ser adaptado diretamente ao $$\,\mathsf{bIP}\,$$tendo em atenção apenas que, como as estruturas de dados são distintas das usadas para representar CNF’s, a concretização de cada um dos 4 passos é específica da $$\,\mathsf{LIA}$$. Os passos são, no entanto, essencialmente os mesmos:


1. Simplificar a fórmula $$\,\varphi\,$$ e detetar se a fórmula simplificada é um dos casos especiais que terminam imediatamente o algoritmo.
2. Escolhe-se uma das variáveis livres $$x$$, seguindo um critério predefinido, e procede-se ao “split” construindo $$\,\varphi' \equiv \varphi_{x\gets 1}\,$$ e $$\,\varphi''\equiv \varphi_{x\gets 0}$$ .
3. Aplica-se recursivamente este mesmo algoritmo a $$\,\varphi'\,$$ e a $$\,\varphi''\,$$e recolhem-se os dois resultados.
4. Combinam-se (“bound”) os dois resultados anteriores na construção do resultado de $$\varphi$$.

Também não vamos aqui elaborar sobre os detalhes da concretização de cada um destes passos que, como dissemos, dependem da estrutura de dados usada para representar as fórmulas.
No entanto é importante notar que o algoritmo é birrecursivo e, nesses algoritmos, a  complexidade é quase sempre exponencial no pior caso. [^36] [^37]
Uma outra observação é a de que este algoritmo, por muito complexo que seja, termina sempre. De facto cada “split” reduz o número de variáveis livres em pelo menos uma unidade; eventualmente o argumento do algoritmo não tem variáveis livres; o passo $$2$$ não pode ser executado e termina.



## Algoritmo do “plano de corte”

O algoritmo “split-and-bound” é recursivo e termina; o algoritmo do plano de corte é iterativo e pode ter uma convergência de tal forma lenta que, na prática, se pode dizer que “não converge”. [^38]

O algoritmo do plano de corte constrói iterativamente a solução de um problema da “programação linear” (LP)  que aproxima o problema bIP;  verifica se essa solução está no domínio das soluções bIP e, se não estiver, modifica o problema LP e repete o processo.

Note-se que o problema de programação linear resolve-se com um algoritmo muito eficiente e por isso este passo pode ser repetido muitas vezes.

Em concreto, dada uma fórmula $$\,\varphi \equiv \phi_1 \land \cdots\land \phi_\kappa\,$$  com $$n$$ variáveis livres a aplicação da técnica do “plano de corte” segue os seguintes passos:


1. **inicialização**: constrói-se um problema LP  definido por uma fórmula $$\varphi^*\,$$ que coincide com $$\varphi$$ adicionando restrições $$\,0\leq x_i\leq 1\,$$. [^39]
2. **enquanto não termina** 
    1. Resolve o problema LP definido por $$\varphi^\ast$$ e obtém uma solução $$\,x^\ast \in [0,1]^n$$. Se não existir tal solução termina com a mensagem $$\,\texttt{unsat}$$.
    2. Se $$\,x^\ast\,$$está contido em $$\,\{0,1\}^n\,$$ (isto é, se todas as componentes $$\,x^\ast_i\,$$são inteiros $$0,1$$) termina com a mensagem $$\,\texttt{sat}\,$$e a solução $$\,x^\ast\,$$.
    3. Se $$x^\ast$$ tem componentes que não são inteiros, escolhe-se uma variável básica $$x_k$$ com valor $$x^\ast_k$$ fracionário. A linha correspondente do quadro final do Simplex exprime $$x_k$$ em função das variáveis não básicas $$y_j$$ (entre elas as variáveis de folga $$s_j\equiv c_{j,0}-\sum_i c_{j,i}\,x_i$$, uma por cada predicado de $$\varphi^\ast$$): $$x_k+\sum_j \bar{a}_j\,y_j=\bar{b}$$, com $$\bar{b}=x^\ast_k$$. Sendo $$f(a)\equiv a-\lfloor a\rfloor$$ a parte fracionária de $$a$$, constrói-se o corte de Gomory $$\phi'\;\equiv\;\sum_j f(\bar{a}_j)\,y_j\,\geq\,f(\bar{b})$$.
    4. Acrescenta-se $$\phi'$$ a $$\varphi^\ast$$ (nenhum predicado é removido) e repete-se o ciclo desde o início.

O corte $$\phi'$$ tem duas propriedades que justificam o algoritmo. Primeiro, é válido: numa solução inteira do bIP todas as variáveis $$x_i$$ e $$y_j$$ são inteiras (as folgas são inteiras porque os coeficientes dos predicados são inteiros) e, da linha do quadro, obtém-se $$\sum_j f(\bar{a}_j)\,y_j-f(\bar{b})\;=\;\lfloor\bar{b}\rfloor-x_k-\sum_j\lfloor\bar{a}_j\rfloor\,y_j$$; o lado direito é inteiro e o lado esquerdo é maior do que $$-1$$ (porque $$y_j\geq 0$$ e $$f(\bar{b})<1$$), logo ambos são $$\geq 0$$. Portanto nenhuma solução do bIP é eliminada, e a folga do próprio corte também é inteira. Segundo, o corte elimina $$x^\ast$$: em $$x^\ast$$ todas as variáveis não básicas são nulas, logo o lado esquerdo de $$\phi'$$ vale $$0<f(\bar{b})$$. Substituindo as folgas pelas suas definições, $$\phi'$$ escreve-se como uma inequação linear nas variáveis $$x_i$$ e, multiplicando pelos denominadores, como um predicado da LIA. Com uma regra adequada de escolha da linha (simplex dual lexicográfico) o método termina num número finito de iterações (Gomory, 1958); na prática a convergência é lenta e, por isso, os cortes combinam-se com o split-and-bound (branch-and-cut).

## Comments
[^1]: Quando frases (mesmo “informais”) se agrupam num conjunto a que se associa uma identidade própria, esse conjunto designa-se por **conjunção**. Frases e conjunções têm o nome genérico de **asserções**. *(Resolved 2026-11-26T17:33:09.046Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T17:04:54.973Z): Comentário geral de revisão: o texto mistura a ortografia anterior ao Acordo Ortográfico ("objectivos", "correcta", "directa", "efectuar", "optimização", "objecto") com a atual ("objetivo", "correção", "deteta"). Convém uniformizar. Há também listas numeradas que recomeçam (1., 1., 1.) e algumas marcas de negrito partidas à volta de fórmulas (p.ex. em "axiomas que são" e "provas").
[^2]: o juizo *(Resolved 2026-11-26T20:38:42.372Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T17:04:56.418Z): Gralha: "a o juízo" → "o juízo".
[^3]: *Reductio Ad Absurdum* *(Resolved 2026-11-26T21:47:33.222Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T19:52:09.583Z): O axioma (¬A→A)→A é habitualmente chamado "consequentia mirabilis" (lei de Clavius); "reductio ad absurdum" costuma designar (¬A→⊥)→A, i.e. ¬¬A→A. Funciona como axioma clássico (junto com o EFQ deriva-se a dupla negação), mas vale a pena ajustar o nome ou acrescentar uma nota.
[^4]: $$\alpha \;=\;\langle\,\alpha_0,\alpha_1,\cdots\,\alpha_n\,\rangle$$ *(Resolved 2026-11-27T09:35:36.749Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T22:23:37.905Z): Ver como definir a semântica
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T22:33:15.065Z): e como relacionar com a correção e completude
[^5]: - $$\,\alpha \models p\;$$              quando $$\,p\in \bar\alpha$$ *(Resolved 2026-11-28T22:19:09.732Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T22:07:25.630Z): Com ᾱ = "conjunto de todas as conjunções dos αⱼ", esta cláusula só torna p verdadeiro quando p está escrito literalmente na sequência; não basta que se deduza dela. Juntamente com a condição "nenhum αⱼ é derivável dos anteriores", um átomo derivável mas não escrito nunca pode vir a ser verdadeiro. Consequências:
      
      1. Um mundo não força as suas próprias fórmulas: ⟨q, q→p⟩ ⊭ q→p (p não pode ser acrescentado e não está em ᾱ).
      
      2. A semântica deixa de ser completa: ¬¬q → q é verdadeira em todos os mundos, mas não é teorema intuicionista. Prova (com 𝒫 infinito): seja α consistente com q ∉ ᾱ.
      - Se α ⊢ q: q nunca pode ser acrescentado; logo nenhuma extensão consistente força q, e α ⊨ ¬q.
      - Se α ⊢ ¬q: acrescentar q dá um mundo inconsistente; logo α ⊨ ¬q.
      - Caso contrário, com s ∈ 𝒫 novo, β = ⟨α, s, s→q⟩ é consistente, β ⊢ q e q ∉ β̄; pelo 1.º caso, β ⊨ ¬q.
      Em todos os casos há uma extensão consistente que força ¬q, logo α ⊭ ¬¬q. Portanto, num mundo consistente, α ⊨ ¬¬q implica q ∈ ᾱ, isto é, α ⊨ q; e os mundos inconsistentes forçam tudo. Logo ε ⊨ ¬¬q → q.
      
      A correção e a monotonia mantêm-se (é um modelo de Kripke legítimo, com mundos explosivos).
      
      Correção: ᾱ ≡ {B | α₀,…,αₙ ⊢ B} (fecho dedutivo, prova intuicionista). Com isso prova-se o lema da verdade, α ⊨ A sse α ⊢ A, por indução em A. No caso A → B com α ⊬ A → B: ou α ⊢ A, e o próprio α é a testemunha (α ⊬ B); ou αA é um mundo consistente (senão α ⊢ A → B por EFQ) com αA ⊬ B. Daí a completude.
[^6]: correta e completa *(Resolved 2026-11-28T22:19:52.731Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T22:07:28.509Z): Com a definição atual de ᾱ a completude é falsa (¬¬q → q fica verdadeira em todos os mundos; ver o comentário na cláusula α ⊨ p). Com ᾱ = fecho dedutivo da sequência, a afirmação fica certa. Gralha: "intucionista"; na cláusula de →, "para toda todo o mundo".
[^7]: Para provar que uma lógica é correta basta provar: *(Resolved 2026-11-26T22:24:15.516Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T21:03:27.192Z): Estas duas condições são suficientes para a correção, não necessárias. Sugestão: "Para provar que uma lógica é correta basta provar:".
[^8]: A verificação da completude e da correção assenta na capacidade de o verificador construir provas $$\,\Gamma\vdash A\,$$ ou  contra-modelos de $$\,\Gamma\models A\,$$: i.e. um modelo $$\,w\,$$ tal que $$\;w\models\Gamma\;$$e $$\;w\models\!\!\!\!\!/ A$$ . *(Resolved 2026-11-26T22:29:33.709Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T21:03:29.215Z): Γ ⊨ A não é um modelo, é uma relação. O objeto a construir é um contra-modelo: um mundo w com w ⊨ Γ e w ⊭ A. Na frase seguinte, "provas e modelos são objetos de domínios enumeráveis" vale para provas e para modelos proposicionais; em FOL há modelos não enumeráveis.
[^9]: **teoria decidível** *(Resolved 2026-11-26T22:30:33.703Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T19:52:12.537Z): A noção de teoria (subconjunto fechado pela relação de inferência) já foi definida no Contexto Sintático. Sugestão: aqui remeter para essa definição em vez de a repetir.
[^10]: Para a construção computável de provas ou modelos coloca-se ainda  a questão de saber se uma teoria $$\,\mathcal{T}\,$$ é **finitamente axiomatizável (** i.e. ****a sua relação de inferência $$\,\vdash\,$$ é definida com um número finito de regras de inferência e um conjunto finito de axiomas), **recursivamente** **axiomatizável** (um conjunto recursivo de axiomas) ou nenhum deles.  A Aritmética de Peano e a de Pressburger não são finitamente axiomatizáveis mas são ambas recursivamente axiomatizáveis; isto torna-as semi-decidíveis. Poré a Aritmética de Pressburger é decidível *(Resolved 2026-11-28T22:28:44.379Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T22:07:33.168Z): Reabre o fio resolvido sobre axiomatização: "um número finito de regras de inferência e um conjunto recursivo de axiomas" é a definição de recursivamente (efetivamente) axiomatizável, não de finitamente axiomatizável. Com esta definição, a AP e a aritmética de Presburger são "finitamente axiomatizáveis" (a indução é um esquema recursivo), o que contradiz a secção da Aritmética. Sugestão: distinguir as duas noções: finitamente axiomatizável = número finito de axiomas (AP e Presburger não são); recursivamente axiomatizável = conjunto recursivo de axiomas, incluindo esquemas (AP e Presburger são; é o que torna os teoremas semidecidíveis).
[^11]: corretas *(Resolved 2026-11-27T09:29:09.279Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T19:52:11.055Z): Com a semântica booleana (𝔽₂) apresentada, só a lógica proposicional clássica é completa. A intuicionista e a mínima, definidas atrás, são corretas mas não completas para esta semântica: p.ex. a lei de Peirce ((A→B)→A)→A é verdadeira em 𝔽₂ mas não é provável intuicionisticamente. A completude dessas lógicas exige outra semântica (Kripke, álgebras de Heyting). Sugestão: "A Lógica Proposicional Clássica é correta e completa...".
[^12]: qualquer teoria é decidível e finitamente axiomatizável. *(Resolved 2026-11-26T17:29:52.468Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T17:04:41.364Z): Afirmação demasiado forte: só vale para um número finito de variáveis proposicionais. Com infinitas variáveis, tomar como axiomas um conjunto não decidível de átomos dá uma teoria indecidível (e não finitamente axiomatizável). Sugestão: "…qualquer teoria sobre um número finito de variáveis…".
[^13]: Gödel provou (1931) a incompletude da Aritmética *(Resolved 2026-11-26T17:32:32.611Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T17:04:42.824Z): Precisão histórica: Gödel (1931) provou a incompletude da aritmética. A indecidibilidade (Entscheidungsproblem) é de Church e Turing (1936), que se apoiaram no trabalho de Gödel. Grafia: "Gödel".
[^14]: forma normal formada por duas cláusulas *(Resolved 2026-11-26T17:28:33.800Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T17:05:00.172Z): Gralhas: "forma formal" → "forma normal"; "clásulas" → "cláusulas" (o erro repete-se várias vezes nesta secção, incluindo nas definições de CNF e DNF).
[^15]: ligação à *(Resolved 2026-11-26T17:28:36.362Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T17:05:01.578Z): Gralha: "ligaçãoà" → "ligação à".
[^16]: **algoritmo de Davis-Putnam-Logemann-Loveland** *(Resolved 2026-11-26T17:28:15.315Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T17:04:44.467Z): "Putnam" (falta um n); "algorimo" → "algoritmo". Além disso, o algoritmo de Davis–Putnam original (1960) eliminava variáveis por resolução. O esquema com split recursivo aqui descrito é o DPLL (Davis–Putnam–Logemann–Loveland, 1962), que é a base dos solvers modernos (CDCL).
[^17]: De facto BDD’s com uma boa ordenação das variáveis pode lidar eficientemente com fórmulas de alguns  milhares de variáveis. *(Resolved 2026-11-28T21:30:20.509Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T17:04:46.014Z): Convém qualificar: o tamanho de um BDD depende muito da ordem das variáveis e pode ser exponencial (a multiplicação de inteiros é o exemplo clássico, exponencial para qualquer ordem). Sugestão: "…em muitos casos práticos, e com uma boa ordenação de variáveis…". Também: "uma alternativa representação" → "uma representação alternativa".
[^18]: descreve a seguinte fórmula *(Resolved 2026-11-28T20:58:43.379Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T19:52:13.971Z): Na fórmula abaixo aparece "(x_1 ∧ x_0 ∧ 0)", mas as variáveis foram enumeradas como x_1,...,x_n: provavelmente deveria ser x_2. Nota menor: a convenção de a subárvore esquerda ser f_{x←1} é a inversa da mais habitual na literatura de BDDs (ramo low/0 primeiro); não está errada, mas talvez mereça uma nota.
[^19]: importância *(Resolved 2026-11-28T20:59:35.697Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T17:05:05.212Z): Gralha: "importência" → "importância".
[^20]: Calcular o diagrama de $$\,\neg f\,$$ a partir do diagrama de $$f$$ é bastante fácil. A maioria dos algoritmos  armazenam um bit extra na raiz para indicar se o diagrama é “positivo”, i.e. representa a fórmula $$f$$, ou é “negativo” representando a fórmula $$\,\neg f\,$$. Por isso a negação limita-se a trocar as folhas $$\,0 \leftrightarrow 1\,$$e trocar *(Resolved 2026-11-28T21:03:53.700Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T21:01:53.892Z): É o contrário: a negação é a operação mais barata num ROBDD. Basta trocar as folhas 0 ↔ 1 (tempo linear no tamanho do diagrama) ou, com arestas complementadas (o "bit extra" referido na frase seguinte), tempo constante. As operações caras são f ∧ g e f ∨ g (algoritmo apply, O(|f|·|g|)), que repetidas podem crescer exponencialmente. Sugestão: "Calcular o diagrama de ¬f a partir do de f é trivial: basta trocar as folhas. Por isso a maioria das implementações guarda apenas um bit extra…"
[^21]: Por isso tentar usar  BDD’s para implementar um algoritmo SAT de que tenha uma CNF como “input” , aproveitando o facto de o algoritmo de $$\mathsf{SAT}$$ nas BDD’s reduzidas ter complexidade constante, continua a ter complexidade exponencial (no pior caso) porque a conversão $$\text{CNF} \to \text{RBDT}\,$$ tem complexidade exponencial. *(Resolved 2026-11-28T21:07:42.225Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T21:03:17.322Z): Aqui diz-se que o SAT nas BDDs tem "complexidade polinomial"; mais abaixo (estratégia com BDDs, passo 3) diz-se "tempo constante". Num ROBDD é tempo constante: basta ver se a raiz é a folha 0. Também: "um algoritmo de que tenha uma CNF" → "um algoritmo de SAT que tenha uma CNF".
[^22]: soluções atómicas *(Resolved 2026-11-26T17:24:51.917Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T17:05:06.872Z): Concordância: "soluções atómicos" → "soluções atómicas" (ou "sub-problemas atómicos", como na lista seguinte). Nota também que esta lista numera 1., 2., 1. em vez de 1., 2., 3.
[^23]: A dificuldade desta abordagem está no último passo: resolver o problema SAT a partir da CNF ou DNF. *(Resolved 2026-11-28T21:13:51.553Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T21:03:41.830Z): Para SAT não é preciso uma CNF equivalente. A transformação de Tseitin produz, em tempo linear, uma CNF equissatisfazível (com variáveis auxiliares, uma por subfórmula), e é o que os solvers usam. A explosão exponencial só acontece para a CNF equivalente e para a DNF (com a qual o SAT seria trivial). Isto muda a comparação com as BDDs: nas formas normais o passo difícil é o próprio SAT, não a conversão.
[^24]: reduzidos *(Resolved 2026-11-28T21:12:00.151Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T21:03:18.724Z): "orientados e reduzidos" → "ordenados e reduzidos" (ROBDD = reduced ordered BDD). O mesmo no passo 2.
[^25]: ordenado e reduzido *(Resolved 2026-11-28T22:55:35.127Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T22:07:41.328Z): "orientado e reduzido" → "ordenado e reduzido" (corrigido no passo 1, falta aqui).
[^26]: 3. Como o modelo $$\,\mathsf{bdd}(\mathcal{P})\,$$  já é um diagrama reduzido, a simples análise do diagrama permite concluir se é insatisfazível ou tautológico em tempo constante. *(Resolved 2026-11-26T17:24:33.344Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T17:05:08.950Z): deleted comment
[^27]: aí *(Resolved 2026-11-26T17:24:40.103Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T17:05:10.523Z): deleted comment
[^28]: Aritmética Linear Inteira *(Resolved 2026-11-28T22:31:08.435Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T19:52:22.386Z): Estrutura: o título do capítulo ("Terminologia, Decidibilidade e Satisfabilidade") não anuncia LIA nem Programação Inteira/Linear, que ocupam cerca de metade do texto. Sugestão: dividir em 1a (lógica, decidibilidade, SAT/BDD) e 1b (LIA e problemas de programação), ou ajustar o título. Também ajudaria um parágrafo inicial com os objetivos do capítulo e a ligação ao capítulo sobre funções booleanas.
[^29]: A  **AP** é uma linguagem poderosa que usa quantificadores $$\,\exists\,$$e $$\forall\,$$ sobre os objetos da lógica (os inteiros) mas também, como no *princípio da indução*, sobre os próprios predicados.  É o princípio da indução que permite definir funções recursivas sem as quais não seria possível definir as funções básicas da aritmética (somas e multiplicações inclusive). *(Resolved 2026-11-28T22:33:58.103Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T21:03:30.988Z): Na AP, + e × são símbolos primitivos com axiomas recursivos (x+0 = x, x+S(y) = S(x+y), …). A indução serve para provar propriedades, não para definir a soma e o produto. Também, no parágrafo anterior: a AP é sobre os naturais ℕ, não sobre "os inteiros".
[^30]: A **LIA** usada pelos **SMT** contornam esta questão não usando o princípio da indução e restringindo-se a fragmentos sem quantificadores ou com procedimentos específicos . Desta forma já é possível definir algoritmos da SAT e de inferência específicos  de cada teoria. *(Resolved 2026-11-28T21:34:46.698Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T21:03:32.798Z): Vago. O que os solvers SMT decidem é o fragmento sem quantificadores da LIA (NP-completo), com procedimentos específicos (Simplex + branch-and-bound/cortes), e não através de uma axiomatização finita. Sugestão: "A LIA usada pelos SMT restringe-se a fórmulas sem quantificadores, para as quais existem procedimentos de decisão eficientes na prática." Nota: na multiplicação escalar, mais abaixo, falta o caso c = 0 (a·0 ≡ 0).
[^31]: inteiros não-negativos *(Resolved 2026-11-28T21:36:30.142Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T19:52:17.510Z): Domínios: ℕ inclui o 0, por isso "inteiros não negativos" (o mesmo para ℚ₊: "racionais não negativos"). No item seguinte, {0,1} são "os inteiros binários", não "os inteiros". Nota: ℤ nunca aparece como domínio, embora a LIA inclua o simétrico aditivo −a.
[^32]: - Os inteiros binários $$\,\{0,1\}\,$$. *(Resolved 2026-11-28T22:35:15.199Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T22:07:39.627Z): Reabre o fio resolvido sobre os domínios (aplicado só ao ℕ): {0,1} são os inteiros binários, não "os inteiros"; ℚ₊ são os racionais não-negativos (inclui o 0). Na secção Programação Inteira continua "componentes inteiras positivas" (deve ser "não-negativas").
[^33]: eliminação gaussiana nas equações *(Resolved 2026-11-28T21:44:12.355Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T17:04:52.257Z): Para sistemas de inequações, a técnica clássica a citar é a eliminação de Fourier–Motzkin. A eliminação gaussiana aplica-se a equações. O Simplex (Dantzig, 1947) usa pivotagem gaussiana, mas sobre um sistema com variáveis de folga.
[^34]: Como consequência o problema $$\,\mathsf{LP}\,$$tem uma solução muito eficiente: a sua complexidade é, no pior caso, polinomial.  Pelo contrário tanto $$\,\mathsf{IP}\,$$ como $$\,\mathsf{bIP}\,$$ têm, no pior caso, complexidade exponencial. *(Resolved 2026-11-28T21:45:28.802Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T21:03:20.295Z): Dois pontos:
      1. A polinomialidade da PL não é consequência do Simplex: o Simplex é exponencial no pior caso (Klee–Minty, 1972), embora muito eficiente na prática. A PL é polinomial pelo método do elipsoide (Khachiyan, 1979) e pelos pontos interiores (Karmarkar, 1984), e a complexidade depende também do tamanho em bits dos dados. "Grau menor do que 3" só se aplica a resultados muito recentes; sugiro "tem complexidade polinomial", sem grau.
      2. NP-completo não implica complexidade exponencial (só se P ≠ NP). Sugestão: "não se conhece algoritmo polinomial para PI nem PIB; ambos são NP-completos."
[^35]: Como consequência o problema $$\,\mathsf{LP}\,$$tem uma solução muito eficiente: a sua complexidade é, no pior caso, polinomial.  Pelo contrário tanto $$\,\mathsf{IP}\,$$ como $$\,\mathsf{bIP}\,$$ têm, no pior caso, complexidade exponencial. *(Resolved 2026-11-28T22:36:55.903Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-28T22:07:38.143Z): Reabre o fio resolvido sobre este parágrafo, que não mudou: (1) "polinomial com grau menor do que 3" depende do resultado e do tamanho em bits dos dados; sugiro apenas "tem complexidade polinomial" (elipsoide, Khachiyan 1979; pontos interiores, Karmarkar 1984); o Simplex é exponencial no pior caso. (2) NP-completo não implica exponencial (só se P ≠ NP): "não se conhece algoritmo polinomial; ambos são NP-completos". (3) Siglas: aqui aparecem LP, IP e bIP; noutros sítios PL, PI, PIB e BIP.
[^36]: birrecursivo *(Resolved 2026-11-28T21:46:41.032Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T19:52:19.424Z): Ser birrecursivo não implica, por si só, complexidade exponencial (o mergesort também é birrecursivo e é O(n log n)). O que dá o pior caso exponencial é a profundidade da recursão ser n (uma variável por nível) com ramificação 2 e sem partilha de subproblemas: até 2^n chamadas.
[^37]: algoritmo *(Resolved 2026-11-28T21:46:23.747Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T17:05:12.019Z): Gralha: "algortimo" → "algoritmo".
[^38]: o algoritmo do plano de corte é iterativo e pode ter uma convergência de tal forma lenta que, na prática, se pode dizer que “não converge”. *(Resolved 2026-11-28T21:49:42.351Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T17:04:49.120Z): Discutível: com os cortes de Gomory e as regras adequadas (p.ex. simplex lexicográfico), o método termina num número finito de iterações (Gomory, 1958). O problema prático é a convergência lenta e a instabilidade numérica, razão pela qual se combina com branch-and-bound (branch-and-cut). Nota ainda: a designação habitual é "branch-and-bound".
[^39]: 1. **inicialização**: constrói-se um problema LP  definido por uma fórmula $$\varphi^*\,$$ que coincide com $$\varphi$$ adicionando restrições $$\,0\leq x_i\leq 1\,$$. *(Resolved 2026-11-28T21:55:40.134Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2026-11-26T21:03:14.790Z): A relaxação LP não pode coincidir com φ: o passo seguinte espera x* ∈ [0,1]ⁿ, mas no domínio ℚ₊ só se garante xᵢ ≥ 0. É preciso acrescentar as restrições xᵢ ≤ 1 (i = 1..n) a φ*.
