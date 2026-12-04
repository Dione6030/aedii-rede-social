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

