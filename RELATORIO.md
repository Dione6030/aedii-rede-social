# Relatório

**Autores:** Dione Pinheiro e Ítalo Valente

---

## Parte da busca: tabela hash

### 1. O que foi feito

Criamos uma classe que recebe um tamanho baseado na quantidade de usuários, garantindo que ele seja **pelo menos 13 vezes maior** que a quantidade original. Com isso, buscamos dar a cada usuário a sua própria linha na tabela hash (o que ainda não é totalmente garantido). Como o algoritmo usa **encadeamento separado**, dois usuários ainda podem cair na mesma linha, mas as informações de cada um ficam separadas, de modo que podem ser pesquisadas sem que uma afete a outra.

O cálculo que decide em qual linha cada usuário fica é baseado no **DJB2**, que usa deslocamento de bits para um cálculo mais rápido. No nosso código, o processo é:

1. Lê o nome de cada usuário na coluna `usuario`;
2. Separa as letras do nome;
3. Transforma cada letra em um número, multiplica por 33 e combina os resultados;
4. O valor final define a linha do usuário.

Ainda é possível haver mais de um usuário por linha, mas isso é difícil de acontecer.

Depois que a tabela é organizada, é gerado um arquivo JSON com os dados. Nas execuções seguintes, o programa carrega esse arquivo para reutilizar os dados.

### 2. Como foi feito

- **Estrutura:** as funções principais para criar a tabela hash ficam em um arquivo separado, `tabelaHash.py`, chamado pelo `aedlib` para organizar os dados. A classe é iniciada com um tamanho específico, guarda a quantidade de itens da tabela e monta o vetor de listas com as informações dos usuários.
- **Função hash (`funcao_hash`):** optamos pelo algoritmo DJB2. O cálculo começa com um valor inicial (5381) e, para cada letra do nome de usuário, multiplica o valor acumulado por 33 e soma o código da letra. Para que a multiplicação seja mais rápida, os bits são deslocados em 5 casas (o que equivale a multiplicar por 32) e o valor anterior é somado, completando o ×33. O resultado, ajustado ao tamanho da tabela (resto da divisão), é o número da linha onde as informações do usuário serão guardadas.
- **Inserção:** a função de inserir percorre cada informação espalhada pelos CSVs, relacionando-as pelos IDs que aparecem. Cada usuário é guardado como um par chave-valor: a chave é o nome de usuário e o valor é a lista com suas informações. Formato e exemplo:
  - `[@nome_de_usuario, [Nome, data_de_cadastro, seguidores, seguidos, posts, ID]]`
  - `[@pedrinho1, ["Pedrinho", "2020-10-20", 5, 10, 354, 4821]]`
- **Salvamento:** o tamanho, a quantidade de itens e a tabela (percorrida por um laço de repetição que lê cada linha) são guardados no `backupTabela.json` pela função `salvar_json`. O arquivo é criado na primeira vez em que o `main.py` é executado.
- **Reaproveitamento:** nas execuções seguintes, os dados são lidos direto do JSON, sem precisar criar a tabela hash do zero a cada consulta.
- **Busca:** a função de busca procura pelo nome de usuário e, se o "@" (arroba) for esquecido, ela o completa. Em seguida, usa o código hash para ir direto à linha do JSON onde ficam as informações do usuário. Como pode haver mais de um usuário na mesma linha, ela confere qual deles é o usuário buscado pelo nome de usuário.

### 3. Escolhas tomadas e por quê

- **Função hash DJB2 (Daniel J. Bernstein):** é uma das mais populares e simples. Basicamente multiplica o número de cada letra por 33 e combina os valores para selecionar a linha.
- **Encadeamento separado para colisões:** usuários podem ficar na mesma linha, mas ficam em listas diferentes dentro da mesma posição da tabela.
- **Tamanho 26003:** é um número primo cerca de 13 vezes o número de usuários (fator de carga de mais ou menos 0,08), o que nos dá uma folga. Números compostos costumam deixar mais linhas vazias enquanto outras ficam superlotadas, já tamanhos primos tendem a distribuir melhor os dados entre as linhas.
- **JSON:** foi escolhido para persistir a tabela já organizada e evitar reconstruí-la a partir dos CSVs em cada execução. O arquivo guarda o tamanho, a quantidade de itens e as gavetas da tabela, a fim de deixá-la organizada e funcional.

### 4. Complexidade

Considere U o número de usuários, E o número de conexões, P o número de posts, M o tamanho da tabela, L o tamanho do nome e α = U/M o fator de carga.

| Operação | Complexidade | Justificativa |
|---|---|---|
| Busca | O(1) em média; O(U) no pior caso | A função hash acessa uma gaveta diretamente; no encadeamento, pode ser necessário percorrer os registros dessa gaveta. |
| Função hash | O(L) | Processa cada caractere do nome de usuário uma vez. |
| Criação e salvamento da tabela | O(M + U + E + P) | Processa os CSVs e percorre as M gavetas ao salvar o JSON. Essa etapa ocorre na criação inicial do cache. |

### 5. Testes

#### Teste 1 — Primeira execução (criando o JSON do zero)

**Objetivo:** verificar a criação do `backupTabela.json` na primeira vez que o `main.py` é executado.

![Teste 1 — Primeira execução](imgs/teste1.png)

*Figura 1 — Primeira execução, com a criação do JSON do zero.*

#### Teste 2 — Segunda execução (usando o JSON pronto)

**Objetivo:** verificar que, nas execuções seguintes, os dados são carregados do JSON já existente.

![Teste 2 — Segunda execução](imgs/teste2.png)

*Figura 2 — Segunda execução, utilizando o JSON pronto.*

#### Teste 3 — Busca de usuários na mesma linha do JSON

**Objetivo:** verificar que usuários que caem na mesma linha continuam sendo pesquisados de forma independente.

![Teste 3 — Busca dos usuários na mesma linha](imgs/teste3.png)

*Figura 3 — Busca dos usuários que compartilham a mesma linha.*

![Teste 4 — Mostra usuários na mesma linha pelo json](imgs/teste4.png)

*Figura 4 — Mostra os usuários que compartilha a mesma linha no json.*

## Parte da sugestão: Max-heap + grafo

### 1. O que foi feito

Criamos uma classe chamada `MaxHeap` que retorna apenas o **ID do usuário recomendado** e a **quantidade de amigos em comum**. Depois da busca por um usuário, o fluxo é:

1. Pega cada usuário seguido por ele;
2. Olha os seguidos de cada um desses seguidos (seguidos dos seguidos), pela função `recomendacoes`;
3. Conta quantas vezes cada candidato aparece entre os seguidos dos seguidos do usuário; essa frequência é sua pontuação de conexões em comum;
4. Insere os candidatos em uma **max-heap**, representada por um vetor, mantendo na raiz o candidato com mais conexões em comum;
5. Remove até cinco candidatos da raiz e os coloca no resultado. A heap reorganiza o vetor após cada remoção.
6. Quando os cálculos terminam, o `main` envia tudo junto do resto da pesquisa do usuário, com os **nomes de usuário** e a **quantidade de conexões em comum**.

### 2. Como foi feito

#### Arquivos envolvidos

| Arquivo | Papel |
|---|---|
| `heap.py` | Contém a classe responsável pelas recomendações (`MaxHeap`). |
| `aedlib` | Chama o `heap.py` e recebe os pedidos do `main`. |
| `main` | Envia o resultado das recomendações junto da pesquisa do usuário. |
| `backupTabela.json` | Usado para trocar os IDs pelos nomes de usuário. |

#### Funções, na ordem em que acontecem

1. **`contar_amigos_comuns`:** antes de os dados serem enviados para a classe, eles passam por um contador que conta quantas vezes cada usuário se repete nos seguidos dos seguidos do usuário. Isso simula uma **BFS (Busca em Largura)**: primeiro olha os seguidos do usuário e depois os seguidos de cada um deles. O próprio usuário e quem ele já segue são ignorados.
2. **`inserir`:** os candidatos são colocados na heap, cada item com o **ID do candidato** e **quantas vezes ele apareceu** nos seguidos dos seguidos.
3. **`subir`:** depois da inserção, compara o novo elemento com seus pais e o aproxima da raiz quando tem prioridade maior.
4. **`remover_maior`:** retira e retorna o candidato de maior prioridade.
5. **`descer`:** o último elemento ocupa a raiz e desce até a propriedade de max-heap ser restabelecida.

#### No `aedlib`

- **`recomendacoes`:** cria uma lista onde cada usuário é guardado em ordem, do mais recomendado para o menos recomendado.
- **Mapeamento de IDs:** até aqui os usuários recomendados eram tratados pelos IDs. Nesta etapa, os respectivos nomes de usuário são buscados no `backupTabela.json` e colocados em uma lista chamada "ids_para_nomes", para melhor identificação no terminal ou na API. Exemplo: `1154` → `@yasmin_moreira2`.

### 3. Escolhas tomadas e por quê

- **Exploração de dois níveis:** precisávamos contar quem é seguido por pessoas que o usuário já segue; não é necessário percorrer o grafo além dessa distância.
- **Max-heap:** queríamos saber quais eram os melhores candidatos, e o max-heap vai direto ao ponto: quem é mais frequente nas listas de seguidos dos seguidos fica no topo da heap, sai, e a heap é reorganizada para entregar os próximos melhores.
- **Resultado em lista:** os candidatos removidos da heap são acrescentados ao vetor de recomendados; até cinco são apresentados em ordem no menu.

### 4. Complexidade

| Etapa | Complexidade | Justificativa |
|---|---|---|
| Busca (BFS) | O(n²) | Olha os seguidos do usuário e, depois, os seguidos de cada seguido dele, pela BFS. |
| Organização (max-heap) | O(n log n) | A árvore se organiza pela frequência de cada candidato nos seguidos dos outros e se reorganiza a cada saída. |

### 5. Testes

#### Teste 5 — Sugestões junto do usuário pesquisado

**Objetivo:** garantir que as sugestões apareçam junto do resultado da pesquisa do usuário.

![Teste 5 — Sugestões junto do usuário](imgs/teste5.png)

*Figura 5 — Resultado da pesquisa com as recomendações.*

## Parte das comunidades: BFS + Heap + Grafo

### 1. O que foi feito

Não foi necessário criar uma classe para montar as comunidades. As funções principais ficam em um arquivo chamado `comunidades.py`, e o fluxo é o seguinte:

1. Pega um usuário;
2. Verifica se ele já foi visitado. Se não, o coloca na lista de **visitados** (para não repetir a função sempre que ele aparecer entre os seguidos ou seguidores de alguém) e em uma nova lista, que será a sua **comunidade**;
3. Olha cada usuário que ele segue ou que o segue, adicionando-os aos visitados e à lista da comunidade, e repete o processo com os seguidos e seguidores deles, sem repetir ninguém;
4. A lista de cada comunidade contém o **nome do usuário com menor ID** e a **quantidade de usuários**. Exemplo: `["@lucas", 53]` é a comunidade identificada por `@lucas`, com 53 usuários (ele, seus seguidos e seguidores, e os seguidos e seguidores deles);
5. Volta para a lista de usuários para "montar" as próximas comunidades, colocando todas em uma lista;
6. Como o formato das listas das comunidades é muito parecido com o que usamos para organizar os usuários recomendados, usamos o nosso `MaxHeap` já pronto para organizar a lista de comunidades;
7. A apresentação pelo `main.py` contém o número de comunidades com dois ou mais membros, os **usuários isolados** em separado e as comunidades listadas.

### 2. Como foi feito

#### Arquivos envolvidos

| Arquivo | Papel |
|---|---|
| `comunidades.py` | Algoritmos que juntam os usuários em comunidades e as organizam. |
| `heap.py` | `MaxHeap` reaproveitado para ordenar as comunidades. |
| `aedlib` | Manda a tabela dos usuários para o `comunidades.py` e reúne todas as comunidades em uma lista. |
| `main.py` | Apresentação: calcula o total de comunidades e de usuários isolados. |

#### Funções, na ordem em que acontecem

1. **`encontrar_comunidades`:** lê o ID de um usuário, coloca em uma lista de visitados e o envia para o `explora_comunidade`.
2. **`explora_comunidade`:** coloca o usuário em uma lista e vai adicionando os seguidos e seguidores dele, repetindo o processo com os seguidos e seguidores deles sem repetir usuário. Todos ficam na mesma lista, com a chave do usuário de menor ID.
3. **`ordenar_comunidades`:** manda as comunidades para o `MaxHeap` ordenar, da comunidade com mais usuários para a com menos.

#### No `aedlib`

- **`obter_comunidades`:** manda a tabela dos usuários para as funções do `comunidades.py` e reúne o resultado em uma lista com todas as comunidades.

### 3. Escolhas tomadas e por quê

- **Conexão bidirecional (componente fracamente conexo):** só precisávamos de ligações simples que passassem de um usuário para outro, seja por quem ele segue ou por quem o segue.
- **MaxHeap:** já tínhamos um algoritmo que ordena do que tem mais usuários para o que tem menos, então apenas o reaproveitamos.
- **Cálculos na apresentação:** não vimos motivo para criar uma função própria para os cálculos simples de usuários isolados e total de comunidades, então os deixamos no `main.py`.
- **BFS:** só precisávamos colocar os seguidos e seguidores nas listas para saber quantos usuários há em cada comunidade.

### 4. Complexidade

Considere V o número de usuários, E o número de conexões e C o número de componentes encontrados.

| Etapa | Complexidade | Justificativa |
|---|---|---|
| Busca (BFS) | O(V + E) | Cada usuário é visitado uma vez e cada ligação de seguidores/seguidos é percorrida. |
| Organização (MaxHeap) | O(C log C) | Cada componente é inserido e removido do heap uma vez. |
| Apresentação e tradução de ID para nome | O(C) | Percorre a lista de componentes; o vetor `ids_para_nomes` permite traduzir cada ID em O(1). |

### 5. Testes

#### Teste 6 — Todas as comunidades no terminal

**Objetivo:** garantir que as comunidades estão aparecendo e que os cálculos estão sendo feitos.

![Teste 6 — Todas as comunidades no terminal](imgs/teste6.png)

*Figura 6 — Resultado das comunidades.*

## Parte dos Top 10 Seguidos e Curtidos: Heap + Tabela Hash

### 1. O que foi feito

Para gerar os rankings da rede social sem criar uma nova estrutura de ordenação, criamos um arquivo chamado `top10.py`, que reaproveita a classe `MaxHeap` já existente. Nele, implementamos duas funções principais, que trabalham em fluxos separados.

#### Ranking 1 — Top 10 usuários mais seguidos

1. Percorre todas as gavetas e registros da tabela hash já carregada na memória;
2. Para cada usuário, verifica o tamanho da sua lista de seguidores (`ficha[2]`);
3. Insere o par `[quantidade_de_seguidores, nome_de_usuario]` diretamente no `MaxHeap`;
4. Extrai até 10 elementos do topo da heap (`remover_maior`), em ordem decrescente de seguidores, e envia a lista pronta para apresentação no `main.py`.

#### Ranking 2 — Top 10 posts mais curtidos

1. Lê diretamente os registros do arquivo `posts.csv`;
2. Para economizar memória na heap, envia apenas o par numérico `[quantidade_de_curtidas, id_do_post]`;
3. Extrai até 10 posts com mais curtidas do topo do `MaxHeap`;
4. Com os IDs vencedores em mãos, busca o texto completo do post no `posts.csv` e traduz o ID do autor para o seu respectivo `@username`, usando o mapeamento `ids_para_nomes`;
5. Monta a lista final no formato `[indice, texto_post, curtidas, nome_usuario, data_post]` e envia para exibição no terminal.

### 2. Como foi feito

#### Arquivos envolvidos

| Arquivo | Papel |
|---|---|
| `top10.py` | Contém as funções de coleta e extração dos rankings usando o `MaxHeap`. |
| `heap.py` | `MaxHeap` reaproveitado para ordenar tanto usuários quanto posts. |
| `aedlib` | Atua como ponte: recebe os pedidos do `main.py`, lê o `posts.csv` quando necessário e repassa os dados para o `top10.py`. |
| `main.py` | Exibe os dois rankings formatados no terminal, pelas opções do menu. |

#### Funções, na ordem em que acontecem

1. **`top10_mais_seguidos` (no `top10.py`):** varre a tabela hash, insere `[qtd_seguidores, username]` no `MaxHeap` e remove os 10 maiores, devolvendo uma lista ordenada.
2. **`top10_posts_curtidos` (no `top10.py`):** recebe as linhas do `posts.csv`, insere apenas `[curtidas, id_post]` no `MaxHeap`, extrai os 10 maiores e recupera o texto do post e o nome do autor para montar a lista final.
3. **`obter_top10_seguidos` e `obter_top10_posts` (no `aedlib`):** funções intermediárias que isolam o `main.py` da leitura do CSV e das chamadas diretas ao `top10.py`.
4. **`exibir_mais_seguidos` e `exibir_posts_curtidos` (no `main.py`):** recebem as listas prontas do `aedlib` e imprimem no terminal as posições, nomes de usuário, quantidades e textos.

### 3. Escolhas tomadas e por quê

- **Reaproveitamento do MaxHeap:** a prioridade é a primeira posição da sublista, como `[qtd_seguidores, "@usuario"]` ou `[curtidas, id_post]`. Na subida, o heap compara essa prioridade; na descida, compara o par completo, então o segundo valor também pode desempatar elementos com a mesma prioridade.
- **Inserção leve no heap de posts:** em vez de guardar o texto longo de todos os posts dentro da heap durante as trocas (`subir` e `descer`), enviamos apenas números inteiros (curtidas e `id_post`) e buscamos o texto e o autor somente para os vencedores, no final.
- **Uso direto da tabela hash para seguidores:** a lista de IDs dos seguidores já estava carregada na ficha de cada usuário, então bastou contar o tamanho da lista, evitando reler o arquivo `seguidores.csv`.

### 4. Complexidade

| Etapa | Complexidade | Justificativa |
|---|---|---|
| Coleta e inserção no heap (usuários) | O(n log n) | Percorre os n usuários da tabela hash e insere cada um no `MaxHeap`, onde cada ajuste (`subir`) custa O(log n). |
| Coleta e inserção no heap (posts) | O(n log n) | Percorre os n posts do `posts.csv` e insere os pares `[curtidas, id_post]` na árvore. |
| Extração do Top 10 (usuários e posts) | O(log n) / O(log n) | Como são removidos exatamente 10 elementos do topo (10 × log n), o custo de extração é logarítmico. |
| Recuperação de texto e autor (Top 10 posts) | O(n) | Depois de tirar os 10 vencedores do heap, percorre o `posts.csv` para buscar os dados apenas desses 10 IDs (10 × n), traduzindo o autor em O(1) pelo vetor `ids_para_nomes`. |

### 5. Testes

#### Teste 7 — Listagem do Top 10 usuários mais seguidos

**Objetivo:** verificar a ordenação correta dos 10 perfis com maior número de seguidores no terminal.

![Teste 7 — Top 10 usuários mais seguidos](imgs/teste7.png)

*Figura 7 — Resultado do ranking dos 10 usuários mais seguidos.*

#### Teste 8 — Listagem do Top 10 posts mais curtidos

**Objetivo:** verificar a extração dos 10 posts mais curtidos, exibindo índice, texto do post, total de curtidas, nome do autor e data do post.

![Teste 8 — Top 10 posts mais curtidos](imgs/teste8.png)

*Figura 8 — Resultado do ranking dos 10 posts mais curtidos.*

## Parte da AVL

### 1. O que foi feito

Criamos duas classes no arquivo `avl.py`: `NoDaArvore` e `AVL`. A árvore guarda os posts indexados pela **data de publicação** (`AAAA-MM-DD`) e permite listar, em ordem cronológica, todos os posts publicados entre duas datas (inclusive), sem percorrer a árvore inteira. Cada nó guarda uma data, a lista de posts publicados nela, a sua altura e os filhos esquerdo e direito. Como vários posts saem no mesmo dia, cada data aparece **uma única vez** na árvore, e os posts do mesmo dia ficam juntos na lista do nó.

O fluxo é o seguinte:

1. Na inicialização, o `main.py` pede ao `aedlib` a árvore pronta (`obter_arvore_posts`), que lê o `posts.csv` e envia cada linha para `construir_arvore_posts`;
2. Cada post é inserido (`inserir`) usando a data como chave: datas menores vão para a esquerda, datas maiores para a direita, e datas iguais acumulam o post na lista do mesmo nó;
3. Depois de cada inserção, cada nó do caminho recalcula a sua altura e o seu **fator de balanceamento** (altura da esquerda menos altura da direita). Se o valor sair de −1, 0 ou 1, a árvore aplica uma rotação para se reequilibrar (`balanceamento`);
4. Na consulta, o `main.py` pede as duas datas, confere se o formato é `AAAA-MM-DD` e se a data existe no calendário (por exemplo, 30/02 é recusada) e, se estiverem invertidas, troca uma pela outra;
5. `posts_entre` percorre a árvore **em ordem**, descendo só pelos ramos que podem ter datas do intervalo: vai para a esquerda apenas se a data inicial for menor que a data do nó e para a direita apenas se a data do nó for menor que a data final. Como a visita é em ordem, o resultado já sai cronológico, sem precisar ordenar;
6. O `main.py` mostra cada post com data, autor (ID traduzido para `@usuario`), curtidas e texto, e no início a **quantidade de posts encontrados**.

### 2. Como foi feito

#### Arquivos envolvidos

| Arquivo | Papel |
|---|---|
| `avl.py` | Contém `NoDaArvore`, `AVL` e a função que monta a árvore a partir do `posts.csv`. |
| `aedlib` | Atua como ponte: lê o `posts.csv` e entrega a árvore pronta ao `main.py`. |
| `main.py` | Pede as datas, valida, chama a consulta e exibe os posts e o total encontrado (opção 5 do menu). |

#### Funções, na ordem em que acontecem

1. **`construir_arvore_posts` (no `avl.py`):** cria a árvore e insere cada linha do `posts.csv` usando a coluna `data` como chave.
2. **`inserir` e `inserir_no`:** a inserção é recursiva. Compara a data com a do nó atual, desce para o lado certo e, se a data já existir, apenas acrescenta o post na lista do nó. Na volta da recursão, chama `balanceamento` em cada nó do caminho.
3. **`atualizar_altura` e `fator_balanceamento`:** a altura do nó é 1 + a maior altura entre os filhos (um nó vazio tem altura 0). O fator é a diferença entre as alturas da esquerda e da direita.
4. **`balanceamento`:** decide a rotação a partir do fator do nó e do fator do filho mais pesado:
   - fator > 1 e filho esquerdo não pesado para a direita: rotação simples à direita (esquerda-esquerda);
   - fator > 1 e filho esquerdo pesado para a direita: rotação à esquerda no filho e depois à direita no nó (esquerda-direita);
   - fator < −1 e filho direito não pesado para a esquerda: rotação simples à esquerda (direita-direita);
   - fator < −1 e filho direito pesado para a esquerda: rotação à direita no filho e depois à esquerda no nó (direita-esquerda).
5. **`rotacao_direita` e `rotacao_esquerda`:** trocam os ponteiros do nó desbalanceado com o filho que sobe e recalculam as alturas, primeiro do nó que desceu e depois do que subiu.
6. **`posts_entre` e `pegar_intervalo`:** a primeira cria a lista de resultado e a segunda faz o percurso em ordem com poda, descrito no passo 5 do fluxo acima.

#### No `aedlib`

- **`obter_arvore_posts`:** lê o `posts.csv` e devolve a árvore já montada, isolando o `main.py` da leitura do arquivo.

#### No `main.py`

- **`exibir_posts_entre`:** lê as datas, valida, troca se estiverem invertidas, chama `posts_entre` e imprime o resultado e a contagem.
- **`valida_data`:** confere o formato `AAAA-MM-DD` e se o dia existe no mês (inclusive em ano bissexto).

### 3. Escolhas tomadas e por quê

- **AVL em vez de lista ordenada:** em uma lista ordenada, inserir um post exige deslocar elementos, O(n). Na AVL a inserção é O(log n) e a consulta por intervalo desce só pelos ramos necessários.
- **AVL em vez de árvore binária simples:** uma árvore sem balanceamento pode virar uma lista encadeada se os posts forem inseridos em ordem de data, e aí a consulta voltaria a custar O(n). As rotações garantem altura logarítmica.
- **Data como chave, sem conversão:** no formato `AAAA-MM-DD`, comparar os textos já respeita a ordem cronológica, então não foi preciso transformar a data em número.
- **Um nó por data, com lista de posts:** há muito mais posts do que datas distintas. Assim a árvore fica menor e não precisamos de regra de desempate para datas iguais.
- **Poda na consulta:** só descemos para a esquerda se a data inicial for menor que a do nó e para a direita se a data final for maior. Percorrer tudo e filtrar seria O(n), e o enunciado não permite.
- **Inserção recursiva:** como a altura é O(log n), a profundidade da recursão é pequena e não há risco de estourar o limite.
- **Datas invertidas:** em vez de dar erro, trocamos as duas datas, já que a intenção do usuário é clara. Datas inexistentes (como 30/02) e fora do formato geram mensagem de erro.

### 4. Complexidade

Considere p o total de posts, d o número de datas distintas e m a quantidade de posts devolvidos na consulta.

| Operação | Complexidade | Justificativa |
|---|---|---|
| Rotação | O(1) | Troca apenas alguns ponteiros e recalcula duas alturas. |
| Inserção de um post | O(log d) | Desce por um caminho da altura da árvore, que o balanceamento mantém logarítmica, e faz no máximo duas rotações. |
| Construção da árvore | O(p log d) | Insere cada um dos p posts. |
| Consulta `POSTS_ENTRE` | O(log d + m) | Desce até as datas do intervalo pelos ramos possíveis e visita apenas os nós dentro dele, devolvendo os m posts já ordenados. |
| Validação de data | O(1) | Tamanho fixo de 10 caracteres. |

### 5. Testes

#### Teste 9 — Intervalo com posts

**Objetivo:** verificar que a consulta devolve os posts do intervalo em ordem cronológica, com as duas datas incluídas, e mostra a quantidade encontrada.

![Teste 9 — Intervalo com posts](imgs/teste9.png)

*Figura 9 — Posts entre duas datas.*

#### Teste 10 — Intervalo sem posts

**Objetivo:** verificar a mensagem exibida quando nenhuma data da árvore cai no intervalo.

![Teste 10 — Intervalo sem posts](imgs/teste10.png)

*Figura 10 — Intervalo sem nenhum post.*

#### Teste 11 — Datas invertidas

**Objetivo:** verificar que informar a data final antes da inicial produz o mesmo resultado do intervalo na ordem certa.

![Teste 11 — Datas invertidas](imgs/teste11.png)

*Figura 11 — Consulta com as datas invertidas.*

#### Teste 12 — Datas inválidas

**Objetivo:** verificar que uma data inválida como `2025-02-30` (30 de Fevereiro), será recusada com mensagem clara.

![Teste 12 — Datas inválidas](imgs/teste12.png)

*Figura 12 — Validação das datas.*

#### Teste 13 — Mesma data nas duas pontas

**Objetivo:** verificar que, com data inicial igual à final, aparecem apenas os posts daquele dia.

![Teste 13 — Mesma data](imgs/teste13.png)

*Figura 13 — Consulta de um único dia.*

#### Teste 14 — Intervalo que cobre todos os posts

**Objetivo:** verificar que um intervalo que abrange todas as datas devolve os 20.000 posts da base.

![Teste 14 — Todos os posts](imgs/teste14.png)

*Figura 14 — Consulta de todo o período.*

## Parte do ranking: Merge Sort

### 1. O que foi feito

Criamos o arquivo `ordenar.py`, com a classe `Ordenacao` e a função `calcular_ranking`. O ranking mostra **todos** os usuários ordenados por **engajamento**, calculado como `seguidores × 2 + soma das curtidas dos posts do usuário`. Em caso de empate, vale a ordem alfabética do `@usuario`. O fluxo é:

1. Lê o `posts.csv` e soma as curtidas de cada autor em um vetor indexado pelo **ID** do usuário (sem dicionário);
2. Percorre todas as gavetas da tabela hash e, para cada usuário, calcula o engajamento: o tamanho da lista de seguidores (`ficha[2]`) vezes 2, mais as curtidas somadas no passo anterior;
3. Guarda cada usuário em uma lista de pares `[engajamento, @usuario]`;
4. Envia a lista para o **Merge Sort** (`ordenar`), que divide a lista ao meio, ordena cada metade e junta as duas (`juntar`);
5. A comparação (`vem_antes`) coloca antes quem tem maior engajamento e, se forem iguais, quem vem primeiro em ordem alfabética;
6. O `main.py` mostra os **20 primeiros colocados** e permite informar um usuário de cada vez para ver a sua posição ou pular/sair diretamente.

### 2. Como foi feito

#### Arquivos envolvidos

| Arquivo | Papel |
|---|---|
| `ordenar.py` | Contém `Ordenacao` (Merge Sort) e `calcular_ranking`, que monta os pares e chama a ordenação. |
| `aedlib` | Atua como ponte: lê o `posts.csv` e repassa a tabela hash e os posts para o `ordenar.py`. |
| `main.py` | Exibe o top 20 e responde à consulta de posição (opção 6 do menu). |

#### Funções, na ordem em que acontecem

1. **`calcular_ranking` (no `ordenar.py`):** soma as curtidas por autor, monta a lista `[engajamento, @usuario]` percorrendo a tabela hash e devolve o resultado ordenado.
2. **`ordenar`:** Merge Sort recursivo. Se a lista tem 0 ou 1 elemento, já está ordenada. Senão, divide ao meio, ordena cada metade e junta.
3. **`juntar`:** recebe duas listas já ordenadas e vai pegando sempre o primeiro elemento que deve vir antes. O elemento da direita só passa na frente se vier **estritamente** antes, o que mantém a ordem original em comparações idênticas (ordenação estável).
4. **`vem_antes`:** critério de comparação. Maior engajamento primeiro; se empatar, o menor `@usuario` em ordem alfabética.

#### No `aedlib`

- **`obter_ranking`:** lê o `posts.csv` e chama `calcular_ranking`, isolando o `main.py` da leitura do arquivo.

#### No `main.py`

- **`exibir_ranking`:** imprime os 20 primeiros e permite consultar a posição de vários usuários em sequência. Se o `@` for esquecido, ele é completado; um usuário inexistente gera mensagem de erro. Uma linha vazia encerra as consultas.

### 3. Escolhas tomadas e por quê

- **Merge Sort:** custa O(n log n) em todos os casos, é estável e foi simples de implementar e explicar. O Quick Sort tem pior caso O(n²) dependendo do pivô. O custo do Merge Sort é a memória extra, pois cria listas novas a cada junção, o que é aceitável para 2.000 usuários.
- **Não usar o `MaxHeap` como Heap Sort:** seria possível, mas o desempate alfabético não cabe nele sem alterá-lo. Numa heap de máximo, em um empate o nome "maior" sairia primeiro, ou seja, na ordem alfabética inversa, e mexer na classe poderia quebrar as outras funcionalidades que dependem dela.
- **Critério em um único método (`vem_antes`):** a regra do engajamento e do desempate fica em um só lugar, e o algoritmo de ordenação não precisa conhecer a regra.
- **Vetor de curtidas indexado pelo ID:** o acesso por índice é O(1) e evita usar dicionário, que é proibido.
- **Seguidores pela tabela hash:** a lista de seguidores já está na ficha do usuário, então basta contar o tamanho, sem reler o `seguidores.csv`.
- **Posição por busca linear:** como a lista já está ordenada, a posição é o índice do usuário nela. Uma busca linear O(n) basta para uma consulta pontual.
- **Ordem alfabética:** compara os textos diretamente, como o Python faz (letras minúsculas, dígitos e `_` seguem a ordem dos códigos de caractere).

### 4. Complexidade

Considere `n` o número de usuários, `p` o número de posts, `M` o tamanho da tabela hash e `I` o maior ID de autor encontrado nos posts.

| Etapa | Complexidade | Justificativa |
|---|---|---|
| Soma das curtidas por autor | O(p + I) | Percorre os posts e inicializa um vetor indexado até o maior ID de autor encontrado. |
| Montagem da lista de pares | O(M + n) | Percorre todas as gavetas da tabela, mesmo as vazias, e calcula o engajamento de cada usuário em O(1). |
| Ordenação (Merge Sort) | O(n log n) | A lista é dividida em log n níveis e cada nível junta n elementos. |
| Consulta de posição | O(n) | Percorre a lista ordenada até achar o usuário. |
| Comando `RANKING` completo | O(M + p + I + n log n) | Soma das etapas acima; a ordenação domina quando n cresce. |

### 5. Testes

#### Teste 15 — Top 20 do ranking

**Objetivo:** verificar que os 20 primeiros aparecem em ordem decrescente de engajamento.

![Teste 15 — Top 20 do ranking](imgs/teste15.png)

*Figura 15 — Ranking de engajamento.*

#### Teste 16 — Posição de um usuário

**Objetivo:** verificar que a posição e a pontuação informadas para um usuário conferem com a lista completa.

![Teste 16 — Posição de um usuário](imgs/teste16.png)

*Figura 16 — Consulta da posição de um usuário.*

#### Teste 17 — Usuário inexistente

**Objetivo:** verificar a mensagem de erro quando o usuário informado não existe.

![Teste 17 — Usuário inexistente](imgs/teste17.png)

*Figura 17 — Consulta de um usuário que não existe.*

#### Teste 18 — Desempate alfabético

**Objetivo:** verificar que dois usuários com o mesmo engajamento aparecem em ordem alfabética do `@usuario`.

![Teste 18 — Desempate alfabético](imgs/teste18.png)

*Figura 18 — Usuários empatados direto do ranking.*

#### Teste 19 — Usuários sem posts

**Objetivo:** verificar que os usuários sem posts têm engajamento 0, aparecem nas últimas posições do ranking e ficam em ordem alfabética entre si.

![Teste 19 — Usuários sem posts](imgs/teste19.png)

*Figura 19 — Usuários com engajamento 0 no fim do ranking e por ordem alfabética (`@aline_gomes2` e `@beatriz_dias`).*

### Verificações complementares

Além dos testes registrados nas figuras, foram executados estes casos:

| Funcionalidade | Entrada | Resultado observado |
|---|---|---|
| Busca | Opção `1`; usuário `usuario_que_nao_existe` | O programa informa que o usuário não foi encontrado e retorna ao menu. |
| Consulta de posts | Opção `5`; `1900-01-01` a `1900-01-02` | Mostra `0` posts e a mensagem de que não há posts no intervalo. |
| Validação de data | Opção `5`; `2025-02-30` e `2025-03-01` | Recusa a data inexistente e mostra uma mensagem de erro. |
| Sugestões — fixture reduzida | Usuário 0 segue 1; usuário 1 segue 0 e 2; IDs 2 e 3 não seguem ninguém | Frequências `[0, 0, 1, 0]`: o próprio usuário e quem já é seguido não são recomendados; o candidato 2 recebe um ponto. |
| Comunidades — fixture reduzida | Mesma rede de quatro usuários acima | Encontra um componente de 3 usuários e um usuário isolado; a ordenação coloca primeiro o componente maior. |
| Top 10 — fixture reduzida | Quatro usuários e dois posts | As funções retornam os quatro usuários e os dois posts disponíveis, sem exigir que existam dez resultados. Os posts saem em ordem decrescente de curtidas. |

As fixtures reduzidas foram usadas diretamente nas funções, sem alterar os arquivos CSV do projeto. Nos testes do menu, a entrada corresponde à opção indicada e aos valores apresentados na tabela; as figuras anteriores registram outros resultados observados no terminal.

## Escopo da entrega e conclusão

As funcionalidades principais de busca, sugestões, comunidades, consulta de posts por intervalo, Top 10 e ranking estão disponíveis no menu interativo. O bônus de API (item 3.7 do README) **não foi implementado**; portanto, os comandos e resultados incluídos no relatório são todos da execução do arquivo `main.py`.

O projeto reúne as estruturas estudadas (tabela hash, max-heap, grafo, AVL e Merge Sort) e documenta suas escolhas, custos e testes. Os casos com usuário inexistente, intervalo vazio, data inválida, usuário isolado e menos de dez resultados complementam os testes apresentados nas figuras.
