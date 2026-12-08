class Ordenacao:
    def vem_antes(self, a, b): # ordena por pontuação decrescente (a[0]), em caso de empate ele desempata pelo username em ordem alfabética (a[1])

        if a[0] != b[0]:
            return a[0] > b[0]
        return a[1] < b[1]

    def juntar(self, esq, dir):

        resultado = []
        i = 0
        j = 0

        while i < len(esq) and j < len(dir):

            # só pega da direita se ela vier antes para manter estabilidade
            if self.vem_antes(dir[j], esq[i]):
                resultado.append(dir[j])
                j += 1
            else:
                resultado.append(esq[i])
                i += 1

        while i < len(esq):
            resultado.append(esq[i])
            i += 1
            
        while j < len(dir):
            resultado.append(dir[j])
            j += 1
        return resultado

    def ordenar(self, lista):

        if len(lista) <= 1:
            return lista
        
        meio = len(lista) // 2
        esq = self.ordenar(lista[:meio])
        dir = self.ordenar(lista[meio:])
        return self.juntar(esq, dir)

def calcular_ranking(tabela, posts_csv):

    # soma as curtidas por autor, indexada pelo ID.
    maior_id = 0
    for linha in posts_csv:

        if int(linha[1]) > maior_id:
            maior_id = int(linha[1])
    curtidas_por_autor = [0] * (maior_id + 1)

    for linha in posts_csv:
        curtidas_por_autor[int(linha[1])] += int(linha[3])

    itens = []

    for gaveta in tabela.tabela:

        for registro in gaveta:
            username = registro[0]
            ficha = registro[1]
            seguidores = len(ficha[2]) if ficha[2] is not None else 0
            id_usuario = ficha[5]
            curtidas = 0

            # usuários sem posts podem ter ID maior que o maior_id do CSV, checando isso ajuda evitar um "IndexError"
            if id_usuario is not None and id_usuario <= maior_id:
                curtidas = curtidas_por_autor[id_usuario]
            itens.append([seguidores * 2 + curtidas, username])

    return Ordenacao().ordenar(itens)