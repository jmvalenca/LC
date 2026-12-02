# Capítulo 5: Sistemas Híbridos

# Introdução

Os **sistemas ciber-físicos** formam uma classe de sistemas dinâmicos cujo comportamento alia uma **componente discreta**, análoga a uma máquina de estados, a uma **componente contínua**, análoga a um sistema de controlo automático.

A componente discreta traduz o nível de comportamento de controlo e é modelada por um sistema de transições $$\,\Sigma\,$$ definido da forma usual por um espaço de estados $$\,\mathcal{Q}\,$$, uma relação de transição $$\,{\delta}\,$$ e um estado inicial $$\,m_0 \in \mathcal{Q}\,$$. Como veremos em seguida, os estados de $$\,\Sigma\,$$ são tradicionalmente referidos como “locais” (nomenclatura herdada dos CFAs) ou “modos”.

A componente contínua traduz o nível de comportamento local*.* Trata-se de comportamentos específicos de cada um dos locais $$\,m\in\mathcal{Q}\,$$. Os comportamentos locais são usualmente determinados por leis físicas e, por isso, são modelados por equações ou relações, aqui designadas por *fluxos ou “flows”,* envolvendo grandezas contínuas  que evoluem no tempo e as suas derivadas em ordem ao tempo 

Adicionalmente, o comportamento local lida explicitamente com uma ou mais grandezas que modelam o *tempo*. Ao contrário dos sistemas de transição, onde as transições de estado existem sem ligação a nenhum referencial de tempo (um “relógio”), no modelo híbrido existe pelo menos um “relógio mestre” em relação ao qual todos os eventos e mudanças de estado estão ligados.

Neste capítulo vamos descrever duas classes de sistemas ciber-físicos: a primeira usa uma estrutura análoga à dos CFAs (discutidos no Capítulo 3) em que os locais têm um comportamento descrito por relações diferenciais e grandezas contínuas; a segunda define sistemas compostos por vários subsistemas da classe anterior, cujo comportamento global é regido pelo sincronismo entre os comportamentos dos subsistemas. Especificamente temos:


1. Os **autómatos híbridos (“hybrid automata”, HA)** são modelos particulares de sistemas ciber-físicos em que a componente discreta é definida por uma máquina de estados finita (FSM) e a componente contínua é descrita por equações ou relações diferenciais. 
    Nestes sistemas existe um único referencial de tempo global a todos os comportamentos locais. A característica essencial dos HA, que os distingue dos sistemas híbridos mais genéricos, é a ausência de concorrência interna. Como o referencial de tempo é global, existe uma única linha de tempo onde todas as transições de estado ocorrem. Por isso, a semântica de um HA pode ser sempre definida por traços.
2. Os **sistemas híbridos (“hybrid systems”, HS)** são modelos constituídos por vários HA que, em princípio, evoluem de forma “quase-independente”; a única dependência manifesta-se no sincronismo de duas ou mais transições em autómatos distintos. Nestes sistemas cada componente HA pode ter o seu próprio relógio, mas existe sempre um referencial de tempo (“relógio mestre”) com o qual os restantes relógios sincronizam.

Estas duas classes de sistemas ciber-físicos não esgotam o espetro de modelos formais ou semiformais usados para prever ou verificar o comportamento destes sistemas (ver comentário no final desta secção). São, no entanto e na minha opinião, as que melhor se adequam aos formalismos apresentados ao longo deste curso e as que cobrem a grande maioria dos sistemas de grande dimensão onde esta metodologia tem sido aplicada.

----------

Antes de apresentarmos uma definição formal e de analisarmos o comportamento, vamos ilustrar ambos os modelos com um exemplo simples:


> Modelar um sistema de controlo de temperatura (de um reactor, de uma casa, etc.) efetuado por um termostato e uma fonte de calor e um contador para medir a  energia consumida.

Este sistema vai ser modelado por dois autómatos híbridos: um para descrever  o termostato e a fonte de calor e outro para descrever o contador.

O primeiro é representado no seguinte diagrama:



![Termostato](https://paper-attachments.dropbox.com/s_A16D79961A8A1FC72AC9AC9B6749FAB1A13BCEF32FBE0C651477CBE0C60D69C2_1605896609351_termostato0.png)


O contador tem um diagrama análogo mas relações mais simples


![Contador](https://paper-attachments.dropbox.com/s_A16D79961A8A1FC72AC9AC9B6749FAB1A13BCEF32FBE0C651477CBE0C60D69C2_1605893552188_termostato-contador.png)


A FSM em cada um destes autómatos tem três estados identificados do mesmo modo: **INIT** , **OFF** e **ON**. Na terminologia dos autómatos híbridos os estados da FSM designam-se por **estados de controlo** ou **modos de funcionamento** (ou, simplesmente, **modos**). Numa versão mais geral de um “Control Flow Automaton” *modos* tomam a designação de **locais**. [^1]

Os autómatos têm, associados às transições, marcas designadas por **eventos**. Cada transição é marcada por um e só um evento mas transições diferentes podem ser marcadas pelo mesmo evento. Neste exemplo ambos os autómatos têm o mesmo conjunto de eventos: $$\,\{\mathbf{init},\mathbf{off},\mathbf{on}\}\,$$.

A componente contínua de um HA é determinada por dois tipos de predicados: **flows** e **jumps**.
Existe um **flow** para cada modo e um **jump** para cada transição.

Ambos os predicados são definidos sobre um conjunto de variáveis contínuas, uma das quais denota o **tempo**. Neste exemplo, para além de dois tempos distintos ($$t\,$$ e $$\,\tau\,$$  um para cada autómato), temos a variável $$\,x\,$$ , que no termostato denota a temperatura que se pretende controlar, e a variável $$\,c\,$$, que no contador denota o valor acumulado dos custos de energia. 
Genericamente, em  cada autómato híbrido,  denotemos por $$\,\mathsf{X}\,$$ o vetor contendo todas as variáveis contínuas. No termostato tem-se $$\,\mathsf{X}\equiv (x,t)\,$$ e no contador $$\,\mathsf{X}\equiv (c,\tau)\,$$.

O  **flow** de um determinado modo de funcionamento é um conjunto de relações envolvendo a variável $$\,\mathsf{X}\,$$ e o vetor $$\,\dot{\mathsf{X}}\,$$ das suas derivadas em ordem ao tempo. Este predicado estabelece restrições na forma como os valores das variáveis evoluem com o tempo.

Os **jumps**, tal como os eventos, estão associados às transições. São predicados onde ocorrem as variáveis $$\,\mathsf{X}\,$$ (antes da transição) e $$\,\mathsf{X'}\,$$ (após a transição). Quando uma variável $$\,x'\in \mathsf{X}'\,$$ não aparece no “jump”  está implícita uma equação  $$\,x' = x\,$$ indicando que o valor da variável $$\,x\,$$ não é modificado no acto de transição.

Neste modelo o papel dos eventos tem duas facetas:

    - servem para caracterizar os traços do sistema e definir propriedades temporais nesses traços.
    - servem para sincronizar as transições de um autómato com as transições de outro qualquer autómato que pertença ao mesmo sistema híbrido.
    

Os eventos são a única informação que é global a todo o sistema híbrido. Toda a outra informação tal como as variáveis de estado ou os modos são locais a cada autómato dentro do sistema. 

Em particular, algo que é importante referir, é o facto de cada autómato híbrido ter o seu tempo próprio e as derivadas nesse autómato serem feitas em ordem a esse tempo. Todo o sincronismo entre os relógios internos de cada autómato tem de ser feito através do sincronismo de eventos.

Neste sistema cada um dos relógios locais $$\,t\,,\,\tau\,$$ pode servir de “relógio mestre”; a escolha de um deles vai depender da forma como este sistema interage com outros sistemas fora deste modelo.

Alguns comentários sobre este exemplo


1. No autómato **termostato** os fluxos (“flows”) associados a cada um dos seus modos são baseados em uma variável $$\,x\,$$ , que representa a temperatura controlada,  e em uma variável $$\,t\,$$ que denota o tempo.
| Neste modelo  assume-se que, por arrefecimento natural, a temperatura controlada decresce à taxa  instantânea de  $$\,20\%\,$$ (isto é $$\,\frac{1}{5}\,$$). Quando o sistema está no estado $$\,\mathsf{ON}\,$$ a temperatura controlada sobe, como causa  exclusiva desse facto,  5 unidades de temperatura por cada unidade de tempo. |

    1. O modo **INIT** existe para inicializar as variáveis através do fluxo $$\,(t=0)\land(x=20)$$.
    2. No modo **OFF**  o fluxo é $$\,(\dot{x} = -\frac{1}5\, x)\land (x\geq 18)\,$$. O primeiro termo indica que a temperatura decresce proporcionalmente à temperatura:  à taxa instantânea de $$20\%$$ . O segundo termo indica um limite mínimo de $$\,18\,$$unidades de temperatura: se o limite for ultrapassado  o modo deixa de evoluir.
    3. No modo **ON** o fluxo é $$\,(\dot{x} = 5-\frac{1}5\, x)\land (x\leq 22)\,$$. No primeiro predicado o acréscimo de temperatura por unidade de tempo é 5 menos $$\,20\%\,$$da temperatura; estes termos cancelam-se quando a temperatura for $$\,25\,$$. Porém o segundo predicado do fluxo impõe um limite superior de $$22$$ e, se o limite for ultrapassado, o modo deixa de evoluir.
    4. Quando um modo deixa de evoluir,  todas as variáveis excepto o tempo deixam de evoluir.


2. No autómato **contador** existem três modos que, por acaso têm o mesmo nome que os modos do autómato “termostato” mas isso não indica nenhuma ligação entre as duas classes de modos.
    1. No modo **INIT** inicializam-se as variáveis com o fluxo $$\,(c=0)\land(\tau = 0)\,$$. 
    2. No modo **OFF** o tempo $$\tau$$ evolui mas o contador está parado (já que o fluxo é $$\,\dot{c}=0\,$$). 
    3. No modo **ON** o tempo e o contador evoluem exatamente do mesmo modo ($$\,\dot{c}=1\,$$).
    
3. Os “jumps” , em qualquer dos autómatos, não modificam o valor das variáveis: no “termostato” está implícito um predicado $$\,(x=x')\land(t=t')\,$$ em cada transição e no “contador” está igualmente implícito $$\,(c=c')\land(\tau = \tau')\,$$ em cada transição.


4. As transições no “termostato” são controladas   por predicados. O predicado $$\,(x<19)\,$$ permite a transição  $$\,\text{OFF}\to\text{ON}\,$$ enquanto que  $$\,(x\geq 21)\,$$ permite a transição $$\,\text{ON}\to\text{OFF}\,$$. As transições no autómato “contador”  são activadas pelo sincronismo com os eventos que partilham com o “termostato”.


5. O sistema é ativado pelo evento $$\,\mathbf{init}\,$$;  esse evento é partilhado também com um agente/autómato externo (um “switch”) que controla o início do seu funcionamento. 

 

Dissemos que os eventos são a única informação global de um sistema híbrido e, por isso, partilhada pelos diferentes autómatos que o constituem. Neste exemplo o conjunto $$\,\{\mathbf{init},\mathbf{on},\mathbf{off}\}\,$$é essa informação global; ao contrário dos identificadores dos modos, os identificadores dos eventos identificam a mesma entidade em qualquer dos autómatos do sistema.
O significado que se pretende capturar é o da simultaneidade: 

> todas as transições, nos diferentes autómatos do sistema, marcadas com o mesmo evento ocorrem simultaneamente.

Como resultado de transições diferentes para o mesmo evento, em cada autómato as variáveis alteram os valores de forma distinta.


----------

Existem outras abordagens à modelação e verificação de sistemas ciber-físicos. Uma das mais influentes define uma **lógica específica** para o efeito: a *lógica dinâmica diferencial* (dL, “differential dynamic logic”), proposta por A. Platzer e implementada no demonstrador de teoremas **KeYmaera** e no seu sucessor **KeYmaera X**. Nesta abordagem o sistema é descrito por um *programa híbrido*, escrito numa linguagem imperativa com atribuições, testes, escolha não-determinística, composição sequencial, repetição e equações diferenciais com restrições de domínio. As propriedades são fórmulas modais, como [α]φ (“em todos os estados alcançáveis pelo programa α verifica-se φ”), e a verificação é feita por dedução, num cálculo de sequentes com regras próprias para as equações diferenciais (por exemplo, invariantes diferenciais), em geral de forma interativa. A partir da dL desenvolveu-se uma família de lógicas aparentadas, como a lógica de jogos diferenciais (dGL), a lógica de refinamento diferencial (dRL) e a dL quantificada (QdL) para sistemas distribuídos. Uma apresentação completa desta abordagem encontra-se em A. Platzer, *Logical Foundations of Cyber-Physical Systems*, Springer, 2018.

**Esta não é a abordagem seguida neste capítulo.** Os autómatos e sistemas híbridos que iremos apresentar não recorrem a uma lógica específica: são uma extensão simples dos modelos FOTS (Capítulo 4) e CFA (Capítulo 3) que estudámos anteriormente, e a sua verificação reutiliza as técnicas baseadas em SAT/SMT já apresentadas.

Porém, para isso, a componente contínua do comportamento necessita de ser integrada na abordagem FOTS/CFA através de um mecanismo que designamos por **discretização**. A função deste mecanismo é a de transformar comportamentos contínuos, descritos por variáveis contínuas (incluindo o tempo) e equações diferenciais, em sistemas discretos do tipo FOTS/CFA, que usam relações de transição de estados para descrever as trajetórias definidas por essas equações.

# Definição e descrição dos autómatos híbridos

Para ser possível verificar propriedades temporais nestes sistemas dinâmicos vamos apresentar um processo sistemático para converter um autómato ou um sistema híbrido num FOTS e transferir para tal modelo as propriedades que se pretendem verificar.

## Definição

Um **autómato híbrido** $$\;\mathcal{A}\;\equiv\;\langle\mathsf{X},\Sigma,F,J,E\rangle\;$$  consiste nas seguintes componentes:

- Um conjunto de variáveis contínuas $$\,\mathsf{X}\,$$, uma das quais designa o tempo. Clones $$\,\dot{\mathsf{X}}\,$$ e $$\,\mathsf{X}'\,$$ denotam, respetivamente, o conjunto das respetivas derivadas em ordem ao tempo, nas transições contínuas, e “no próximo estado” nas transições discretas. 
    O conjunto $$\,\mathsf{X}\,$$ contém sempre uma variável (normalmente representada por $$\,t,\tau\,...\,)$$ que  designa o *tempo*.  
- Uma máquina de estados finita $$\;\Sigma\,\equiv\;\langle Q,\delta,I\rangle\,$$  cujos estados $$\,m\in Q\,$$ se designam por **modos** ou **locais** e  cujas transições $$\,\sigma\in \delta\,$$ se designam por **“jumps”** . Como em qualquer FSM,  a definição completa-se com o conjunto de estados iniciais $$\,I\,$$.
- Um dicionário $$\,F\,$$ que associa cada modo $$\,m\in Q\,$$a um predicado $$\,\mathsf{flow}_m\,$$cujas variáveis livres pertencem a $$\;\mathsf{X}\cup\dot\mathsf{X}\;$$.
- Um dicionário $$\,J\,$$que associa cada  $$\;\sigma\in\delta\;$$a um predicado $$\;\mathsf{switch}_\sigma\;$$cujas variáveis livres pertencem a $$\,$$$$\;\mathsf{X}\cup\mathsf{X}'\;$$.
- Um conjunto finito $$\,E\,$$ de símbolos, designados por “eventos” e uma função $$\,\mathsf{ev}\colon \delta \to E\;$$que associa cada “jump” a um evento. 

**Restrições**

1. O conjunto de estados iniciais $$\,I\,$$ tem um único elemento $$\,\mathsf{INIT}\,$$.
2. O conjunto de eventos $$\,E\,$$ contém o evento $$\,\mathsf{init}\,$$, que marca todas as transições com origem $$\,\mathsf{INIT}$$ , e o evento $$\,\mathsf{blocked}\,$$que marca todas as pseudo-transições bloqueadas.
3. O fluxo $$\,\mathsf{flow}_{\mathsf{INIT}}\,$$ tem apenas as variáveis livres em $$\,\mathsf{X}\,$$.



| **Nota** <br>As definições de autómato híbrido diferem em alguns pormenores dependendo das fontes. A versão aqui apresentada parece-me a mais simples  que capta todos os comportamentos que tipicamente estão associados a estes sistemas dinâmicos. |

## Descrição do autómato híbrido através de um FOTS 

Um modelo de comportamento de um autómato híbrido deve ser um sistema de transições de 1ª ordem (FOTS)

                                          $$\mathcal{H}\;\equiv\;\langle\,Z\,,\,\mathbf{T}\,,\,\mathbf{I}\,\rangle$$


1. As variáveis de estado $$\,Z\,$$  têm valores com a forma de um triplo 

                                               $$\;z\,=\,(m,x,t)\,$$

    em que $$\,m\in Q\,$$ é o modo ativo neste estado,  $$\,x\,$$ é o estado das variáveis contínuas (com excepção do tempo) e  $$\,t\,$$ denota o estado do relógio local.
| Como primeira aproximação vamos considerar o autómato isolado sem sincronismo com qualquer outro autómato. Por isso, por enquanto, vamos ignorar o papel dos eventos. |



2. A relação $$\mathbf{I}\,$$ , dadas as restrições impostas na inicialização do autómato híbrido é  
                        $$\mathbf{init}(m,x,t) \equiv\;(m = \mathsf{INIT})\,\land\,\mathsf{flow}_\mathsf{INIT}(x)\,\land\,(t=t_0)$$
    sendo $$\,t_0\,$$ uma constante que define o valor inicial do relógio local.
    
3. A relação de transição $$\,\mathbf{T}\,$$ é um predicado nas variáveis $$\,Z\,$$ e $$\,Z'\,$$ que agrega três tipos de transições:
    1. **transições contínuas**  dentro de um mesmo modo $$\,m\,$$, designadas por $$\,\mathbf{timed}_m\,$$, e determinados pelas relações de fluxo $$\,\mathsf{flow}_m\,$$.
    2. **transições discretas** entre dois modos  $$\,m, m'\,$$, designadas por $$\,\mathbf{untimed}_{(m,m')}$$, e determinadas pelos “jumps”  $$\,\mathsf{jump}_{(m,m')}\,$$ .  
    3. pseudo-transições $$\,\mathbf{blocked}_m\,$$ que corresponde ao bloqueio (não evolução) de todas as componentes do estado excepto o tempo.


    Concretamente
    1. As transições $$\;\mathbf{timed}_m\;$$ indexadas pelos modos $$\,m\in Q\,$$ têm a forma
                                                   $$\,(m,x,t) \,\stackrel{\tau}{\;\longrightarrow\;}\,(m,x',t')\,$$
        e estão associadas a uma duração temporal $$$$$$\,\tau \,\equiv\,t'-t> 0\,$$.
        A transição ocorre sse existe uma função diferenciável  $$\,y\,$$  que verifica   $$\,\mathsf{flow}_m(y,\dot{y})\,$$  no intervalo de tempo $$\,[0,\tau]\,$$,   com $$\,y(0)=x\,$$ e $$\,y(\tau)=x'\,$$.
        
    2. As transições $$\,\mathbf{untimed}_{(m,m')}^{(e)}$$  indexadas pelos   “jumps”  $$(m,m')\in\delta\,$$ 
                                                   $$\,(m,x,t) \,\stackrel{e,\tau}{\longrightarrow}\,(m',x',t')$$
        estão associadas a um evento $$\,e\in E\,$$  e a uma duração temporal $$\,\tau\,\equiv\,t'-t \geq 0\,$$.
        As transições são  agrupadas por eventos
                                  $$\mathbf{untimed}_{m,m'}^{(e)}(x,x')\;\equiv\;\mathsf{switch}_{(m,m')}(x,x')\;$$  
        sendo     $$e = \mathsf{ev}(m,m')$$


    c. As transições $$\,\mathbf{blocked}_m\,$$indexadas pelos modos $$\,m\in Q\,$$ têm a forma
                                $$(m,x,t) \;\stackrel{b,\infty}{\;\longrightarrow\;} (m,x,\infty)$$
        em que $$\,b\,$$ é o evento $$\,\mathsf{blocked}\,$$.


| Aqui $$\,\infty\,$$ é um símbolo  que denota  um valor positivo  (inteiro, racional ou real) que é limite superior de todos os outros valores usados no modelo. |



4. Uma vez definidas todas estas transições,  a relação de transição global é


            $$\mathbf{T}\;\equiv\;(\bigvee_{m\in Q}\,\mathbf{timed}_m)\,\lor\,(\bigvee_{m\in Q}\,\mathbf{blocked}_m)\, \lor\,( \bigvee_{e\in E}\,\bigvee_{(m,m')\in\delta}\,\mathbf{untimed}^{(e)}_{(m,m')})\,$$


    Para a análise do comportamento individual de um único autómato híbrido esta é a forma usual de construir a relação de transição no FOTS. Porém, quando se descreve um sistema híbrido formado por vários autómatos é necessário lidar diretamente com as transições $$\,\mathbf{untimed}^{(e)}\,$$para os diferentes eventos.

Como sempre, um traço é uma sequência infinita de estados$$\,z \equiv \langle z_0,\cdots,z_i,\cdots\rangle\,$$ que definem transições

                                                      $$\,z_i\;\stackrel{-\,,\tau_i}{\longrightarrow}\;z_{i+1}$$

de um dos dois primeiros tipos acima.  O traço é **divergente** quando a série $$\;\sum_{i\geq 0}\tau_i\;$$ diverge; equivalentemente, quando a série não for limitada.


| No estudo de sistemas ciber-físicos realistas só são relevantes os traços divergentes. Um traço em que a série $$\;\sum_{i\geq 0}\tau_i\;$$ converge ou quase (no sentido em que cresce muito lentamente) não é um bom modelo porque indica “que há um fim do tempo”.<br>Computacionalmente as transições de estado vão-se tornando cada vez mais frequentes sem que exista uma evolução realista do relógio |



## Discretização das transições contínuas


Para codificar as transições “timed” recordemos que, para uma duração temporal $$\,\tau >  0\,$$ num modo $$\,m\,$$, com $$\,z = (m,x,t)\,$$e $$\,z'=(m,x',t+\tau)\,$$, existe a transição

                                                  $$\mathbf{timed}_m(z,z')$$ 

se e só se existe uma função $$\,y\,$$diferenciável no intervalo $$\,[0,\tau]\,$$ tal que $$\,y(0)= x\,$$,  $$y(\tau) = x'\,$$
e, para todo $$\,s\in [0,\tau]\,$$ é válida  $$\,\mathsf{flow}_m(y(s),\dot{y}(s))\,$$. 


    

Construir uma forma explícita para $$\,\mathbf{timed}_m(z,z')\,$$ é a parte crítica desta codificação; designa-se tal construção por **discretização** da relação **** $$\,\mathsf{flow}_m$$.

Não existe uma forma universal de a realizar: de facto discretizar uma relação diferencial vai sempre depender da forma dessa relação. Em seguida analisaremos algumas formas comuns (e simples) de relações diferenciais e as respetivas discretizações.

    

Por simplicidade vamos considerar relações de fluxo em que o estado tem apenas duas componentes contínuas: o tempo $$\,t\,$$ e uma outra quantidade  $$x$$ , ambas tomam valores nos números reais. O mecanismo é facilmente generalizável para casos em que $$\,x\,$$é vetorial.

Vamos ver algumas formas particulares de relações diferenciais $$\,f(x,\dot{x})$$ , onde o tempo não aparece explicitamente. Porém na discretização $$\,\hat{f}(x,t,x',t')\;$$ é necessário referir explicitamente o tempo.  Assim, as variáveis $$\,x,x'\,$$ contêm os valores inicial e final da solução e as variáveis $$\,t,t'\,$$ contêm os valores inicial e final do intervalo da solução. 


1. $$\quad f(x,\dot{x})\,\equiv\,(\dot{x} = c)\,$$    sendo $$\,c\,$$ uma qualquer constante racional.


    Neste caso a solução $$\,y(t)\,$$  é uma função linear $$\,y(s) = x + c * (s-t)$$. Por isso a relação discretizada será

                                             $$\,\hat{f}(x,t,x',t')\;\equiv\; (x'-x) = c*(t'-t)$$

    Note-se que as variáveis $$\,x,x',t,t'\,$$ nesta relação aparecem sempre em somas e multiplicações escalares. Por isso a relação pode ser decidível.


    Esta relação não está completa porque falta impor restrições que assegurem que os traços são não-nulos: temos de assegurar que se verifica $$\,t'> t\,$$.
    Aliás, para maior segurança, pode-se fixar (como constante da codificação) um limite mínimo à duração das transições “timed”. Seja $$\,\lambda>0\,$$ tal limite; então a codificação será
    
                           $$\,\hat{f}(x,t,x',t')\;\equiv\; ((x'-x) = c*(t'-t))\land(t' - t\geq \lambda)$$
            
2. $$\quad f(x,\dot{x})\,\equiv\,(\dot{x} = c)\,\land\,(x \leq b)\,$$    sendo $$\,c,b\,$$  constantes racionais arbitrárias.


    A discretização é análoga ao caso anterior impondo uma restrição  $$\,\forall\,s\in [t,t']\,\centerdot\,y(s) \leq b\,$$. Para traduzir essa restrição basta impor $$\,(x'\leq b)$$ e $$\;(x\leq b)\;$$ .    A discretização será
    
        $$\,\hat{f}(x,t,x',t')\;\equiv\;((x'-x) = c*(t'-t))\,\land \, (x\leq b)\,\land\,(x'\leq b)\,\land \, (t' - t\geq \lambda)$$


3. $$\quad f(x,\dot{x})\,\equiv\,(\dot{x} = c)\,\land\,(a \leq x \leq b)\,$$    sendo $$\,c,b,a\,$$  constantes.


        A discretização é análoga à anterior mas introduzindo um limite inferior nos valores da solução


        $$\,\hat{f}(x,t,x',t')\;\equiv\;((x'-x) = c*(t'-t))\,\land \, (a\leq x\leq b)\,\land\,(a\leq x'\leq b))\,\land \, (t' - t\geq \lambda)$$


4. $$\quad f(x,\dot{x})\,\equiv\,(\dot{x} + x = c)\,$$    sendo $$\,c\,$$ uma qualquer constante racional.


    Esta equação diferencial não pode ser codificada da forma usada no caso anterior. Uma pseudo-solução passaria por aproximar a derivada por um quociente de diferenças

                                        $$\dot{x}\;\equiv\; \lim_{\tau\to 0}\,(x(t+\tau)-x(t))/\tau\;$$

    o que levava  à aproximação
                                          $$\dot{x}\;\simeq\; (x' - x)/(t' - t)$$ 
    Substituindo na equação diferencial obtém-se
                            $$(x' - x) + x*(t'-t) = c*(t'-t)$$
    Nesta equação ocorre um produto não-escalar $$\,x*(t'-t)\,$$ e, por isso, nos inteiros ela não vai ser decidível; nos reais  (NRA) ela é decidível mas muito complexa.
    A solução exata seria $$\;x(s) = c + (x-c)\cdot e^{-(s-t)}\,$$ é não-linear e por isso completamente fora  tanto da LRA como da NRA .


    Quase sempre esta equação diferencial não ocorre isoladamente no fluxo. Tomando como exemplo o termostato, a equação aparece acompanhada por restrições nos valores de $$\,x\,$$. São frequentes fluxos de uma das formas
        - $$f \;\equiv\,(\dot{x} + x = c)\,\land\,(x\leq b)$$
        - $$f\;\equiv\;(\dot{x} + x = c)\,\land\,(a \leq x\leq b)$$
    com $$\,a,b,c\,$$ constantes.
    
    Cada uma destas formas sugere uma forma de substituir, na equação diferencial, o valor  da variável $$\,x\,$$ por uma constante. 
    
    No primeiro caso pode-se substituir   $$f \;\equiv\,(\dot{x} + x = c)\,\land\,(x\leq b)$$   por uma relação
                                                    $$g \;\equiv\,(\dot{x} + b \geq c)\,\land\,(x\leq b)$$
    Obviamente, uma solução de $$\,f\,$$ também é uma solução de $$\,g\,$$  e, por isso,  uma eventual discretização de $$\,f\,$$ será sempre mais forte que uma discretização de $$\,g\,$$. No entanto, a primeira não é possível realizar enquanto que a segunda é. 
    
    De facto $$\,g\,$$ tem a forma similar à do exemplo 2.  com a diferença que a equação diferencial é substituída por uma relação diferencial $$\quad (\dot{x} \geq c - b)\;$$. 
    Na discretização basta substituir o 1º termo, a equação  $$\;(x' - x) = c*(t'-t)\;$$ por  $$\;(x' - x) \geq  (c-b)*(t'-t)\;$$.


    Na forma mais geral     $$f \;\equiv\,(\dot{x} + x = c)\,\land\,(a\leq x\leq b)$$   ,  pelos mesmo motivos indicados acima, começamos por substituir $$\,f\,$$ por
                          $$g(x,\dot{x})\;\equiv\; (\dot{x}+b\geq c)\land(\dot{x}+a\leq c)\land(a\leq x\leq b)$$

     A discretização desta relação será
     

        $$\,\hat{g}(x,t,x',t')\;\equiv\;\left\{\begin{array}{lr}  ((x'-x) \leq (c-a)*(t'-t)) & \land \\((x'-x) \geq (c-b)*(t'-t)) & \land \\ (a \leq x\leq b)\,\land\,(a \leq x'\leq b) & \land \\ (t' - t\geq \lambda) & \end{array}\right.$$
# Exemplo

Vamos analisar de novo os autómatos híbridos descrevendo o termostato e o contador e criar, para cada um, a sua descrição num FOTS



![](https://paper-attachments.dropbox.com/s_A16D79961A8A1FC72AC9AC9B6749FAB1A13BCEF32FBE0C651477CBE0C60D69C2_1606403346935_termostato0.png)

## Descrição FOTS do “Termostato”

**Teoria** $$\mathcal{T}$$

    Uma SMT que agrupe inteiros e  números reais.
    

**Estado:**   $$\,\mathsf{X}\,\equiv\; (\,m,t,x)\,$$

    O estado é determinado por uma variável discreta $$\,m\,$$, que regista os modos, e por variáveis reais $$\,t\,$$ e $$\,x\,$$que registam o tempo e a temperatura.
    

**Predicado**   $$\,\mathbf{init}(\mathsf{X})\,$$

    O estado inicial é formado pelo modo $$\mathsf{INIT}\,$$ e pelo fluxo associado a esse modo.
    $$\mathbf{init}(m,t,x)\;\equiv\; (m=\mathsf{INIT})\land(t=0)\land(x=20)$$

**Predicado**  $$\,\mathbf{trans}(\mathsf{X},\mathsf{X}')\,$$

    As transições  **“untimed”** estão associadas aos eventos $$\,e\in \{\mathsf{init},\mathsf{on},\mathsf{off}\}$$


    $$\mathbf{untimed}_\mathsf{init}(\mathsf{X},\mathsf{X}')\,\equiv\;(m=\mathsf{INIT})\land(m'=\mathsf{OFF})\land(t'=t)\land(x'=x)$$


    $$\mathbf{untimed}_\mathsf{on}(\mathsf{X},\mathsf{X}')\,\equiv\;(m=\mathsf{OFF})\land(m'=\mathsf{ON})\land(x<19)\land(t'=t)\land(x'=x)$$


    $$\mathbf{untimed}_\mathsf{off}(\mathsf{X},\mathsf{X}')\,\equiv\;(m=\mathsf{ON})\land(m'=\mathsf{OFF})\land(x\geq 21)\land(t'=t)\land(x'=x)$$


    As transições “timed” estão associadas aos modos  $$\;m\in\{\mathsf{OFF},\mathsf{ON}\}$$


    $$\mathbf{timed}_\mathsf{OFF}(\mathsf{X},\mathsf{X}')\;\equiv\;$$  $$\left\{ \begin{array}{lc} 5\,(x' - x) \leq - {18}\,(t'-t) & \land \\ (x'\geq  18) \land (x \geq 18) & \land \\ t' > t & \end{array}\right.$$           com   $$\quad \mathsf{X}\,\equiv\,(m,t,x)$$


    
    $$\mathbf{timed}_\mathsf{ON}(\mathsf{X},\mathsf{X}')\;\equiv\;$$  $$\left\{ \begin{array}{lc} 5\,(x' - x) \geq {3}\,(t'-t) & \land \\ (x\leq 22) \land (x'\leq 22) & \land \\ t' > t & \end{array}\right.$$                  com   $$\quad \mathsf{X}\,\equiv\,(m,t,x)$$
| No modo $$\,\mathsf{OFF}\,$$ o fluxo é $$\;(5\,\dot{x}+x= 0)\land(x\geq 18)\;$$ que força $$\,(5\,\dot{x} + 18 \leq 0)\land(x \geq 18)\;$$. Esta aproximação discretiza-se como apresentado acima. <br>No modo $$\,\mathsf{ON}\,$$ o fluxo é  $$\;(5\,\dot{x} + x = 25)\land(x\leq 22)\;$$ que força  $$\;(5\,\dot{x} + 22 \geq 25)\land(x\leq 22)\;$$. |


Para construir a relação de transição, no contexto de um só autómato  híbrido, basta fazer a disjunção de todas estas transições específicas

        $$\mathbf{trans}(\mathsf{X},\mathsf{X}')\;\equiv\;\bigvee_{e\in \{\mathsf{init},\mathsf{on},\mathsf{off}\}}\,\mathbf{untimed}_e(\mathsf{X},\mathsf{X}')\;\lor\;\bigvee_{m\in\{\mathsf{OFF},\mathsf{ON}\}}\,\mathbf{timed}_m(\mathsf{X},\mathsf{X}')$$


## Descrição FOTS do “Contador”


![](https://paper-attachments.dropbox.com/s_A16D79961A8A1FC72AC9AC9B6749FAB1A13BCEF32FBE0C651477CBE0C60D69C2_1606403412909_termostato-contador.png)


**Teoria** $$\mathcal{T}$$

    Uma SMT que agrupe inteiros e  números reais;  a mesma que no “termostato”
    

**Estado:**   $$\,\mathsf{Y}\,\equiv\; (\,n,\tau,c)\,$$

    O estado é determinado por uma variável discreta $$\,n\,$$, que regista os modos, e por variáveis reais $$\,\tau\,$$ e $$\,c\,$$   que registam o tempo e a contagem.
    

**Predicado**   $$\,\mathbf{init}(\mathsf{Y})\,$$

    O estado inicial é formado pelo modo $$\mathsf{INIT}\,$$ e pelo fluxo associado a esse modo.
        $$\mathbf{init}(\mathsf{Y})\;\equiv\; (n=\mathsf{INIT})\land(\tau=0)\land(c=0)$$                  com  $$\mathsf{Y}\,\equiv\;(n,\tau,c)$$

**Predicado**  $$\,\mathbf{trans}(\mathsf{Y},\mathsf{Y}')\,$$

    As transições  **“untimed”** estão associadas aos eventos $$\,e\in \{\mathsf{init} , \mathsf{on} , \mathsf{off}\}$$
    
    $$\mathbf{untimed}_\mathsf{init}(\mathsf{Y},\mathsf{Y}')\,\equiv\;(n=\mathsf{INIT})\land(n'=\mathsf{OFF})\land(\tau'=\tau)\land(c'=c)$$
    
    $$\mathbf{untimed}_\mathsf{on}(\mathsf{Y},\mathsf{Y}')\,\equiv\;(n=\mathsf{OFF})\land(n'=\mathsf{ON})\land(\tau'=\tau)\land(c'=c)$$
    
    $$\mathbf{untimed}_\mathsf{off}(\mathsf{Y},\mathsf{Y}')\,\equiv\;(n=\mathsf{ON})\land(n'=\mathsf{OFF})\land(\tau'=\tau)\land(c'=c)$$


    As transições **“timed”** estão associadas aos modos  $$\;n\in\{\mathsf{OFF},\mathsf{ON}\}$$
    
    $$\mathbf{timed}_\mathsf{OFF}(\mathsf{Y},\mathsf{Y}')\;\equiv\;(c'- c = 0)\land(\tau'-\tau> 0)$$
    
    $$\mathbf{timed}_\mathsf{ON}(\mathsf{Y},\mathsf{Y}')\;\equiv\;(c'- c = \tau'-\tau)\land(\tau'-\tau > 0)$$

Por si só, o contador não tem guardas: as mudanças de modo são livres e só ganham significado quando sincronizadas com o termostato.


Este autómato só desempenha o seu papel quando sincroniza com o autómato “termostato” através dos eventos comuns. Esta noção de “sincronização” é o mecanismo essencial que serve para construir sistemas híbridos a partir de autómatos híbridos; designa-se por **composição** de autómatos e vamos estudá-la em seguida.


# Trajetórias de Zenão/Zeno

O [Paradoxo de Aquiles e a Tartaruga](https://www.britannica.com/topic/Achilles-paradox) é um dos paradoxos clássicos de Zenão de Eleia, relatados por Aristóteles, fundamentais à noção de contínuo. Na análise de autómatos híbridos este paradoxo pode ser ilustrado pelos traços de um autómato que comuta entre dois estados um número infinito de vezes em um qualquer intervalo de tempo não nulo mas arbitrariamente pequeno.

Um exemplo paradigmático de um tal autómato é genericamente conhecido por **“bouncing ball”** . Para  além de um local de inicialização, o autómato tem dois locais: $$\mathsf{B}\,$$(“bouncing”) e $$\,\mathsf{F}\,$$ (“floor”)


    - No modo $$\;\mathsf{B}\;$$uma bola elástica move-se sob o efeito da gravidade sem qualquer perda de energia devido a atritos.
    - No modo $$\;\mathsf{F}\;$$a bola tem impacto com o solo; o momento inverte o sentido e a grandeza do momento reflete a perda de velocidade.


![](https://paper-attachments.dropboxusercontent.com/s_A16D79961A8A1FC72AC9AC9B6749FAB1A13BCEF32FBE0C651477CBE0C60D69C2_1670523016541_bouncing-ball.png)


Para além da variável tempo $$\,t\,$$ o sistema físico é caracterizado por outras duas grandezas contínuas: a **posição** $$\,x\,$$ e o **momento** $$\,p\,$$.
Adicionalmente a relação entre estas grandezas é controlada por duas constantes: a **massa** da bola $$\;m\;$$ , e a aceleração da gravidade $$\,g\;$$.

    - No modo $$\;\mathsf{B}\;$$ as leis do movimento são descritas por duas equações diferenciais
        - $$\;m\,\dot{x}\,=\,p\quad$$     ; *definição de momento*: a massa vezes a velocidade é o momento
        - $$\;\dot{p}\,=\,-\,m\,g\quad$$;  *lei de Newton*: a derivada do momento é igual à força  que actua na bola;  isto é, a massa vezes a aceleração da gravidade.
    - No modo $$\;\mathsf{F}\,$$dá-se o impacto da bola no solo ($$\;x=0\;$$) , o momento muda de direção e diminui de grandeza por perda de energia; a posição da bola e o tempo não mudam. 
        - $$\;p' \,=\,-a\,p$$
        A constante   $$\,a < 1\,$$é um racional  positivo que relaciona a grandeza do momento antes e depois do impacto.
    - No estado inicial assume-se que a bola está no solo $$\;(x=0)\;$$ mas tem um momento positivo $$\;p_0 > 0\;$$.

O autómato híbrido pode ser descrito no seguinte diagrama


![](https://paper-attachments.dropboxusercontent.com/s_A16D79961A8A1FC72AC9AC9B6749FAB1A13BCEF32FBE0C651477CBE0C60D69C2_1701273379834_bouncing-ball-CFA.png)


Como é usual, as variáveis  que não aparecem explicitamente nos “jumps” mantém o seu valor durante a transição de modo.

Para interpretar de forma discreta o comportamento deste autómato enumera-se os instantes de impacto numa sequência de tempos  $$$$$$\;\{t_n\}_{n\geq 0}\,$$.  Assume-se $$\,t_0=0$$.
O valor do momento no instante $$\,t_n\,$$ é representado por $$\,p_n\,$$ e a altura máxima da bola a seguir a $$t_n\,$$ é representada por $$\;x_n\;$$. A figura anterior ajuda a interpretar estas grandezas.

A integração das equações do movimento e a relação entre momentos conduz facilmente às seguintes relações

                                $$\left\{\begin{array}{rcl} p_n &=& a^n\,p_0 \\ (t_{n+1}-t_n) &=& 2 p_n/{m g} \\ x_n &=& (g/8)\,(t_{n+1}-t_n)^2\end{array}\right.$$

Como $$\,0\leq a < 1\,$$,  os momentos decrescem exponencialmente com $$\,n\,$$. Os intervalos entre dois instantes de impacto são proporcionais aos momentos e portanto também decrescem exponencialmente com $$\,n\,$$. Finalmente as alturas máximas $$\,x_n\,$$ decrescem exponencialmente com o dobro de $$\;n\;$$.

Tal como o paradoxo de Zenão , os momentos $$\,p_n\,$$, os intervalos $$(t_{n+1}-t_n)\,$$ entre instantes de impacto  e as alturas máximas $$\,x_n\,$$vão diminuindo mas nunca chegam a zero. Aparentemente Aquiles nunca alcança a tartaruga.

Note-se que existe um limite finito para a sequência de tempos $$\,t_n\,$$: assumindo  $$\,t_0 = 0\,$$, tem-se 
             $$\lim_{n\to\infty}\,t_n\;=\;\sum_{n=0}^{\infty}\,(t_{n+1}-t_n)\;=\; (2p_0/m g)\,(\sum_{n=0}^\infty\,a^n) \;=\; (2p_0/m g) \,(1-a)^{-1}\,<\,\infty$$ 
                    
Temos aqui a essência do **paradoxo de Zenão**: um sistema que, num intervalo de tempo finito, efetua um número infinito de transições de estado.

![](https://paper-attachments.dropboxusercontent.com/s_A16D79961A8A1FC72AC9AC9B6749FAB1A13BCEF32FBE0C651477CBE0C60D69C2_1732199240422_bouncing_ball.jpg)


Para corrigir este paradoxo pode-se seguir várias estratégias.  Por  exemplo pode-se impor um valor mínimo $$\,\rho\,$$  no momento $$\,p'\,$$ para que se efectue a transição  do modo $$\mathsf{F}\,\to\,\mathsf{B}\;$$. Para isso o jump deve ser modificado para algo da forma

                                 $$\mathsf{switch}_{(\mathsf{F},\mathsf{B})}\;\;\equiv\;\;(p' = - a\,p)\,\land\,(p' \geq \rho)$$

Quando o valor do momento $$\,p'\,$$ descer abaixo de $$\,\rho\,$$, então $$\,\mathsf{switch}_{(\mathsf{F},\mathsf{B})}\,$$ não é válido e o sistema fica bloqueado no estado $$\,\mathsf{F}\,$$.  Neste modelo o número  de transições de estado é sempre finito.

Em alternativa pode-se impor um tempo mínimo para efectuar a transição do modo $$\mathsf{F}\,$$ para o modo $$\,\mathsf{B}\,$$ . Para isso modifica-se o respetivo jump  para

                                 $$\mathsf{switch}_{(\mathsf{F},\mathsf{B})}\;\;\equiv\;\;(p' = - a\,p)\,\land\,(t' = t + \lambda)$$

sendo $$\,\lambda> 0\,$$ o tempo constante que demora a transição.
Neste modelo, como $$\,\lambda\,$$ é não-nulo, um número infinito de mudanças de estado requer sempre um intervalo de tempo  infinito.

Os limites definidos nestas duas alternativas não são impostos arbitrariamente mas têm um significado físico.  Nomeadamente

1. O valor mínimo do momento relaciona-se com o atrito estático: em qualquer movimento existe sempre um momento mínimo necessário para vencer o atrito associado a uma mudança na orientação.
2. O valor mínimo no tempo de transição está relacionado com os limites físicos impostos à velocidade com que a informação viaja. A ocorrência da  transição é um  *efeito*  derivado de uma *causa:*  neste caso, a mudança de estado.  Qualquer relação *causa* $$\to$$ *efeito*  implica uma comunicação de informação que, como  qualquer comunicação de informação,  nunca é instantânea:  tem *tempos de* *latência*  mínimos.  Neste exemplo  os tempos de latência estão principalmente associados à contração e à expansão elástica da bola e da superfície de contacto. Noutros exemplos outros factores são preponderantes mas a latência existe sempre e, neste curso,  é sempre representada por $$\;\lambda$$ .


# Composição de Autómatos Híbridos.

Vimos anteriormente que um sistema híbrido $$\,\mathcal{H}\;\equiv\;\{\mathcal{A}_1,\cdots,\mathcal{A}_\ell\,\}$$ é formado por autómatos híbridos que partilham o mesmo conjunto de eventos $$\,E\,$$. A **composição** de autómatos é uma forma particular de sistema híbrido formada apenas por dois autómatos.

Tem-se

                                                   $$\,\mathcal{H}\;\equiv\; \mathcal{A}_0 \,\otimes\,\mathcal{A}_1$$

em que 

                                         $$\mathcal{A}_i\;\equiv\;\langle \mathsf{X}_i\,,\,\Sigma_i\,,\,F_i\,,\,J_i\,,\,E\rangle$$          $$\quad i\in\{0,1\}$$

Portanto os dois autómatos partilham o conjunto de eventos $$E$$.

Para efeitos do eventual sincronismo entre estes dois autómatos vamos recordar alguma terminologia:

    - Vamos representar por $$\,X_i \equiv (m_i,t_i,S_i)\,$$ o estado das transições do autómato $$\,\mathcal{A}_i\,$$.
        Nesse estado $$\,X_i\,$$ incluímos explicitamente o  modo $$\,m_i\,$$ , o tempo próprio $$\,t_i\,$$ e o valor $$\,S_i\,$$  do vetor $$\,\mathsf{X}_i\,$$ excluído das componentes de modo e tempo.


    
    - Qualquer transição contínua (“timed”) no autómato  $$\,\mathcal{A}_i\,$$ é marcada
    
                                        $$X_i \;\stackrel{\tau_i}{\longrightarrow}\;X'_i$$
        identificando a duração do evento  $$\,\tau_i \equiv t'_i-t_i\,$$.  Aqui verifica-se sempre $$\,m'_i = m_i$$. 
        
    - Qualquer transição discreta (“untimed”) nesse autómato é marcada


                                        $$X_i\;\stackrel{e,\tau_i}{\longrightarrow}\;X'_i$$
        identificando não só a duração  $$\,\tau_i \equiv t'_i-t_i\,$$ como também o evento $$\,e_i\,$$ que lhe está associado.
        

As **regras de sincronismo** são


1. O estado genérico da composição $$\;\mathcal{H}\;\equiv\;\mathcal{A}_0\otimes \mathcal{A}_1\;$$ tem a forma $$\,(X_0,X_1)\;$$ em que  $$\,X_i\,$$é estado de $$\,\mathcal{A}_i\,$$.
2. Uma transição do autómato $$\,\mathcal{A}_0\,$$só sincroniza com uma transição do autómato $$\,\mathcal{A}_1\,$$quando ambas têm a mesma duração.
3. Adicionalmente, quando ambas as transições são discretas, elas só sincronizam quando estão associadas ao mesmo evento. Eventos que não sejam partilhados pelos dois autómatos bloqueiam.


Destas regras resultam as seguintes possibilidades de sincronismo cada uma das quais determina uma transição no sistema $$\,\mathcal{H}\,$$: [^2]


> Ocorre a transição $$\,(X_0,X_1) \,\to\, (X_0',X_1')\;$$ quando ocorre uma das seguintes circunstâncias
>     -  Ocorrem transições discretas
>                                       $$X_0 \,\stackrel{e_0,\tau_0}{\longrightarrow}\,X'_0\quad$$      e      $$\quad X_1 \,\stackrel{e_1,\tau_1}{\longrightarrow}\,X_1'$$
>         com $$\;e_0 = e_1\;$$e $$\;\tau_0 = \tau_1\;$$.
>   -  Ocorrem transições contínuas
>                                       $$X_0 \,\stackrel{\tau_0}{\longrightarrow}\,X'_0\quad$$      e      $$\quad X_1 \,\stackrel{\tau_1}{\longrightarrow}\,X_1'$$
>         com $$\;\tau_0 = \tau_1\;$$.
> -  Ocorre uma transição discreta e uma  transição contínua
>                                       $$X_0 \,\stackrel{-,\tau_0}{\longrightarrow}\,X'_0\quad$$      e      $$\quad X_1 \,\stackrel{\tau_1}{\longrightarrow}\,X_1'$$
>     com $$\;\tau_0 = \tau_1\;$$, ou vice-versa.


----------


## Descrição FOTS do sistema híbrido $$\,\mathcal{H}\,\equiv\,\mathcal{A}_0\otimes \mathcal{A}_1$$.

Para descrever o sistema híbrido $$\,\mathcal{H}\,$$ num FOTS  vamos considerar

**Estado**
Definido pelas variáveis $$\,\mathsf{Y}\,$$ formado pela união dos conjuntos de variáveis dos dois autómatos $$\mathcal{A}_i$$.
                                                  $$\mathsf{Y}\;\equiv\; \{m_0,t_0,\mathsf{S}_0,m_1,t_1,\mathsf{S}_1\}$$ 
                                                  
**Predicado** $$\,\mathbf{init}(\mathsf{Y})$$

        $$\mathbf{init}(\mathsf{Y})\;\equiv\;\mathbf{init}_0(m_0,t_0,\mathsf{S}_0)\,\land\,\mathbf{init}_1(m_1,t_1,\mathsf{S}_1)$$

**Predicado** $$\,\mathbf{trans}(\mathsf{Y},\mathsf{Y}')$$

As transições em $$\,\mathcal{H}\,$$ são os sincronismos entre as transições de um autómato com as transições do  outro. Temos 4 tipos de sincronismo: “untimed-untimed”, “timed-timed”, “untimed-timed” e “timed-untimed”.

Como vimos, só existe sincronismo quando as durações coincidirem. Por isso todas as transições que aparecem em $$\;\mathbf{trans}(\mathsf{Y},\mathsf{Y}')\;$$  usam  um predicado

                                $$\mathbf{eqd}(\mathsf{Y},\mathsf{Y}')\;\equiv\;(\tau_0 = \tau_1)$$         com $$\,\tau_i \equiv t'_i-t_i$$

Com tempos definidos por números reais  e em implementações numéricas a igualdade exata de tempos  é pouco realista. Por isso pode ser mais apropriado usar um predicado que substitui a igualdade por um par de relações de ordem: para um “pequeno” $$\,\varepsilon>0$$

                    $$\mathbf{eqd}(\mathsf{Y},\mathsf{Y}')\;\equiv\;-\varepsilon \leq \tau_0 - \tau_1\,\leq\,\varepsilon$$         

Este termo vai estar implícito nos vários sincronismos e só é explicitamente colocado na definição da relação de transição global  $$\;\mathbf{trans}(\mathsf{Y},\mathsf{Y}')\;$$.


    $$\mathbf{untimed}\;\equiv\;\bigvee_{e\in E}\,\mathbf{untimed}_{0,e} \,\land\,\mathbf{untimed}_{1,e}$$


    $$\mathbf{timed}\;\equiv\;\bigvee_{m\in Q_0}\,\bigvee_{n\in Q_1}\mathbf{timed}_{0,m} \,\land\,\mathbf{timed}_{1,n}$$
    

$$\mathbf{mixed}\;\equiv\;\bigvee_{e\in E}\,\bigvee_{n\in Q_1}\mathbf{untimed}_{0,e} \,\land\,\mathbf{timed}_{1,n}\;\lor\;\bigvee_{e\in E}\,\bigvee_{m\in Q_0}\mathbf{timed}_{0,m} \,\land\,\mathbf{untimed}_{1,e}$$

Finalmente a relação global é

                               $$\mathbf{trans}\;\equiv\;\mathbf{eqd}\,\land\,(\mathbf{untimed}\,\lor\,\mathbf{timed}\,\lor\,\mathbf{mixed})$$


Este conjunto de sincronismos pode ser muito grande tornando a utilização deste modelo na verificação de propriedades temporais deste tipo de sistemas, muito complexa. 

Mas é possível fazer uma simplificação se assumirmos algumas hipóteses sobre a duração das transições. Nomeadamente pode-se assumir, como primeira aproximação,  que:


        1. Todas as transições “untimed” têm duração $$0$$; todas contêm um termo $$(t'=t)$$.
        2. Todas as transições “timed” têm duração não-nula; todas contêm um termo $$(t' > t)$$

Esta aproximação ignora as latências e abre a possibilidade de ocorrerem traços não divergentes (paradoxo de Zenão). Por isso propõe-se, em alternativa, 


        1. Caso seja relevante impedir traços não divergentes (paradoxo de Zenão) todas as transições “timed” ou “untimed” têm uma latência mínima $$\,\lambda>0\,$$. Caso Zenão não seja relevante, toma-se $$\,\lambda = 0\,$$.
        2. Existe $$\;\varepsilon > \lambda\,$$ tal que todas as transições “untimed” têm duração inferior a $$\,\varepsilon\,$$; todas contêm um termo $$\;\lambda \leq t'-t < \varepsilon\;$$
        3. Todas as transições “timed” têm duração superior a $$\,2\,\varepsilon\;$$ ; todas contêm um termo $$\;t'-t > 2\,\varepsilon\,$$  .
    

Em qualquer destes casos  nenhuma transição “untimed” sincroniza com uma transição “timed”; a comparação das durações só é relevante para o sincronismo de  transições “timed”.

Com estas hipóteses tem-se

                         $$\mathbf{trans}\;\equiv\;\mathbf{untimed}\,\lor\,\mathbf{timed}$$

sendo 

                    $$\mathbf{untimed}\;\equiv\;\bigvee_{e\in E}\,\mathbf{untimed}_{0,e} \,\land\,\mathbf{untimed}_{1,e}$$
                    
                    $$\mathbf{timed}\;\equiv\;\bigvee_{m\in Q_0}\,\bigvee_{n\in Q_1}\mathbf{timed}_{0,m} \,\land\,\mathbf{timed}_{1,n}\,\land\,\mathbf{eqd}$$

        

## Exemplo

Vamos construir o FOTS para representar o sistema híbrido que resulta da composição do termostato e do contador.

**Variáveis.** 

    As variáveis do FOTS são a união dos conjuntos de variáveis dos dois autómatos híbridos.
                $$\mathsf{Y}\;\equiv\;\langle m,t,x,n,\tau,c\rangle$$
                

**Estados iniciais**

    A conjunção dos dois estados iniciais dos HA’s
                $$\mathbf{init}(\mathsf{Y})\;\equiv\; (m=\mathsf{INIT})\land(n=\mathsf{INIT})\land(t=0)\land(\tau=0)\land(x=20)\land(c=0)$$

**Relação de transição**  $$\mathbf{trans}(\mathsf{Y},\mathsf{Y}')$$

    Neste exemplo vamos usar a simplificação mais extrema em que não existe latência e todas as transições “untimed” têm duração nula.
    Como as transições “untimed” têm duração nula e as transições “timed” têm duração positiva não-nula só existem dois tipos de sincronismos: entre duas transições “untimed” e entre duas transições “timed” distintas de $$\,\mathsf{INIT}\,$$.  
    
    Vamos aqui apresentar um exemplo de cada um destes tipos; os restantes sincronismos processam-se de forma análoga a estes dois.


        $$\mathbf{untimed}_\mathsf{init}\;\equiv\;\left\{\begin{array}{l}(m=\mathsf{INIT})\land(n=\mathsf{INIT})\land(m' = \mathsf{OFF})\land(n'=\mathsf{OFF})\; \land\\ \qquad (x'=x)\land(c'=c)\land(t'=t)\land(\tau'=\tau)\end{array}\right.$$
                                             
        
        $$\mathbf{timed}_{\mathsf{ON},\mathsf{ON}}\;\equiv\;\left\{\begin{array}{l}(m=\mathsf{ON})\land(n=\mathsf{ON})\land(m'=\mathsf{ON})\land(n'=\mathsf{ON})\;\land \\ \qquad (5(x'-x)\geq 3(t'-t))\land(x\leq 22)\land(x'\leq 22) \;\land \\ \qquad\qquad(t'>t)\land(c'-c=\tau'-\tau)\land(\tau'-\tau=t'-t)\end{array}\right.$$
                

Os restantes sincronismos constroem-se da mesma forma. Nos sincronismos “untimed”, associados aos eventos$$\;\mathbf{on}$$ e $$\;\mathbf{off}$$ , as guardas vêm do termostato; o contador só acompanha a mudança de modo:


        $$\mathbf{untimed}_\mathsf{on}\equiv \;\left\{\begin{array}{l} (m=\mathsf{OFF})\land(n=\mathsf{OFF})\land(m'=\mathsf{ON})\land(n'=\mathsf{ON})\land (x<19)\;\land \\ \qquad(x'=x)\land(c'=c)\land(t'=t)\land(\tau'=\tau)\end{array}\right.$$


        $$\mathbf{untimed}_\mathsf{off}\equiv$$ $$\left\{\begin{array}{l}(m=\mathsf{ON})\land(n=\mathsf{ON})\land(m'=\mathsf{OFF})\land(n'=\mathsf{OFF}) \;\land \\ \qquad (x\geq 21)\land(x'=x)\land(c'=c)\land(t'=t)\land(\tau'=\tau)\end{array}\right.$$

  
Nos sincronismos “timed” os modos mantêm-se; o fluxo discretizado vem de cada autómato e as durações são iguais. Faltam os casos com um modo $$\,\mathsf{OFF}$$:


    $$\mathbf{timed}_{\mathsf{ON},\mathsf{OFF}}\;\equiv\;\left\{\begin{array}{l}(m=\mathsf{ON})\land(n=\mathsf{OFF})\land(m' = \mathsf{ON}) \land(n'=\mathsf{OFF})\; \land\\\qquad(5(x'-x)\geq 3(t'-t))\land(x\leq 22)\land(x'\leq 22)\;\land\\ \qquad\qquad(t'>t) \land (c'=c)\land(\tau'-\tau = t'-t)\end{array}\right.$$

    
       $$\mathbf{timed}_{\mathsf{OFF},\mathsf{OFF}}\equiv\quad\left\{\begin{array}{l}(m=\mathsf{OFF})\land(n=\mathsf{OFF})\land(m'=\mathsf{OFF})\land(n'=\mathsf{OFF})\; \land \\ \qquad(5(x'-x)\leq -18(t'-t))\land(x\geq 18)\land(x'\geq 18)\;\land \\ \qquad\qquad(t'>t)\land(c'=c)\land(\tau'-\tau=t'-t)\end{array}\right.$$ 
       
       $$\mathbf{timed}_{\mathsf{OFF},\mathsf{ON}}\;\equiv\;\left\{\begin{array}{l}(m=\mathsf{OFF})\land(n=\mathsf{ON})\land(m'=\mathsf{OFF})\land(n'=\mathsf{ON})\;\land \\ \qquad(5(x'-x)\leq -18(t'-t))\land(x\geq 18)\land(x'\geq 18)\;\land\\ \qquad\qquad (t'>t)\land(c'-c=\tau'-\tau)\land(\tau'-\tau=t'-t)\end{array}\right.$$ 
       
A relação de transição do sistema composto é a disjunção de todos estes sincronismos:
       
      $$\mathbf{trans}\equiv\quad \left\{\begin{array}{l}\mathbf{untimed}_\mathsf{init}\lor\mathbf{untimed}_\mathsf{on}\lor\mathbf{untimed}_\mathsf{off}\;\lor \\ \quad\mathbf{timed}_{\mathsf{OFF},\mathsf{OFF}}\lor\mathbf{timed}_{\mathsf{OFF},\mathsf{ON}}\lor\mathbf{timed}_{\mathsf{ON},\mathsf{OFF}}\lor\mathbf{timed}_{\mathsf{ON},\mathsf{ON}}\end{array}\right.$$  
      

Como os eventos $$\,\mathbf{init}\,$$, $$\,\mathbf{on}\;$$ e $$\,\mathbf{off}\,$$ são partilhados, os dois autómatos mudam sempre de modo em simultâneo. A partir do estado inicial só são acessíveis estados com $$\;m=n\;$$e, por isso, os sincronismos $$\;\mathbf{timed}_{\mathsf{OFF},\mathsf{ON}}\;$$ e $$\;\mathbf{timed}_{\mathsf{ON},\mathsf{OFF}}\;$$ nunca são usados: pertencem a $$\,\mathbf{trans}\,$$ mas podem ser omitidos sem alterar o comportamento acessível. Em todos os estados acessíveis verifica-se ainda $$\,\tau=t\,$$  e $$\;0\leq c\leq t\;$$ .

        
----------

## Comments
[^1]: A FSM em cada um destes autómatos tem três estados identificados do mesmo modo: **INIT** , **OFF** e **ON**. Na terminologia dos autómatos híbridos os estados da FSM designam-se por **estados de controlo** ou **modos de funcionamento** (ou, simplesmente, **modos**). Numa versão mais geral de um “Control Flow Automaton” *modos* tomam a designação de **locais**. *(Resolved 2020-11-27T10:06:23.739Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2020-11-23T12:00:26.333Z): Próxima aula: Lição 15
[^2]: Destas regras resultam as seguintes possibilidades de sincronismo cada uma das quais determina uma transição no sistema $$\,\mathcal{H}\,$$: *(Resolved 2020-12-07T10:54:18.636Z)*
    - José Manuel Valença (jmvalenca@gmail.com) (2020-12-04T10:54:51.324Z): Aula 17
