from heap import MaxHeap

def social_top10_mais_seguidos(tabela):
    # [SOCIAL-26] Varre a tabela hash, usa MaxHeap para encontrar os 10 usuários com mais seguidores e cria uma lista a partir do resultado
    heap = MaxHeap()

    # Percorre todas as gavetas da Tabela Hash
    for gaveta in tabela.tabela:
        for registro in gaveta:
            username = registro[0]
            ficha = registro[1]
            
            lista_seguidores = ficha[2]
            qtd_seguidores = len(lista_seguidores) if lista_seguidores is not None else 0

            heap.social_inserir(qtd_seguidores, username)

    # Extrai os 10 primeiros do topo do Heap
    top10 = []
    while len(top10) < 10:
        melhor = heap.social_remover_maior()
        if melhor is None:
            break  # Caso a rede tenha menos de 10 usuários

        qtd_seguidores = melhor[0]
        username = melhor[1]
        top10.append([username, qtd_seguidores])

    return top10

def social_top10_posts_curtidos(posts_csv, id_para_nome):
    # [SOCIAL-26] Encontra os 10 posts mais curtidos usando MaxHeap
    heap = MaxHeap()

    # Manda apenas [curtidas, id_post] para o Heap
    for linha in posts_csv:
        id_post = int(linha[0])
        curtidas = int(linha[3])
        heap.social_inserir(curtidas, id_post)

    # Extrai os 10 melhores e busca texto + nome do usuário
    top10_posts = []
    posicao = 1

    while len(top10_posts) < 10:
        melhor = heap.social_remover_maior()
        if melhor is None:
            break

        curtidas = melhor[0]
        id_post_vencedor = melhor[1]

        texto_post = ""
        nome_usuario = "Desconhecido"

        for linha in posts_csv:
            if int(linha[0]) == id_post_vencedor:
                id_autor = int(linha[1])
                texto_post = linha[4]
                if id_autor < len(id_para_nome) and id_para_nome[id_autor] is not None:
                    nome_usuario = id_para_nome[id_autor]
                break

        top10_posts.append([posicao, texto_post, curtidas, nome_usuario])
        posicao += 1

    return top10_posts
