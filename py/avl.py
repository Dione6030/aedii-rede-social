class NoDaArvore:
    def __init__(self, data, post):
        self.data = data
        self.posts = [post]
        self.altura = 1
        self.esq = None
        self.dir = None

class AVL:
    def __init__(self):
        self.raiz = None
        self.quantidade_posts = 0

    def altura(self, no):

        if no is not None:
            return no.altura
        else:
            return 0

    def atualizar_altura(self, no):

        altura_esq = self.altura(no.esq)
        altura_dir = self.altura(no.dir)
        no.altura = 1 + max(altura_esq, altura_dir)

    def fator_balanceamento(self, no):

        return self.altura(no.esq) - self.altura(no.dir) 

    def rotacao_direita(self, y):

        x = y.esq
        y.esq = x.dir
        x.dir = y

        # y passa a ser filho do x, logo y precisa ter a altura recalculada antes do x
        self.atualizar_altura(y)
        self.atualizar_altura(x)
        return x

    def rotacao_esquerda(self, x):

        y = x.dir
        x.dir = y.esq
        y.esq = x

        # x passa a ser filho do y, logo x precisa ter a altura recalculada antes do y
        self.atualizar_altura(x)
        self.atualizar_altura(y)
        return y

    def balanceamento(self, no):

        # atualiza a altura e faz as rotações necessárias
        self.atualizar_altura(no)
        fb = self.fator_balanceamento(no)

        if fb > 1:

            # se o galho esquerdo fica desbalanceado para a direita é feita a rotação dupla (LR)
            if self.fator_balanceamento(no.esq) < 0:      # esquerda-direita
                no.esq = self.rotacao_esquerda(no.esq)
            return self.rotacao_direita(no)               # esquerda-esquerda

        if fb < -1:
            
            # se o galho direito fica desbalanceado para a esquerda é feita a rotação dupla (RL)
            if self.fator_balanceamento(no.dir) > 0:      # direita-esquerda
                no.dir = self.rotacao_direita(no.dir)
            return self.rotacao_esquerda(no)              # direita-direita

        return no

    def inserir_no(self, no, data, post):

        if no is None:
            return NoDaArvore(data, post)
        
        if data < no.data:
            no.esq = self.inserir_no(no.esq, data, post)

        elif data > no.data:
            no.dir = self.inserir_no(no.dir, data, post)

        else:
            # feito para não criar nós duplicados com a mesma data
            no.posts.append(post)
            return no
        return self.balanceamento(no)

    def inserir(self, data, post):

        self.raiz = self.inserir_no(self.raiz, data, post)
        self.quantidade_posts += 1

    def pegar_intervalo(self, no, data_inicio, data_fim, resultado):

        if no is None:
            return
        
        # só desce p/ esquerda se ainda tiverem datas maiores ou iguais a data_inicio
        if data_inicio < no.data:
            self.pegar_intervalo(no.esq, data_inicio, data_fim, resultado)
            
        if data_inicio <= no.data <= data_fim:
            for post in no.posts:
                resultado.append(post)

        # só desce p/ direita se ainda tiverem datas menores ou iguais a data_fim
        if no.data < data_fim:
            self.pegar_intervalo(no.dir, data_inicio, data_fim, resultado)

    def posts_entre(self, data_inicio, data_fim):

        resultado = []
        self.pegar_intervalo(self.raiz, data_inicio, data_fim, resultado)
        return resultado

def construir_arvore_posts(posts_csv):

    arvore = AVL()

    for linha in posts_csv:
        arvore.inserir(linha[2], linha)  # bota o post na árvore usando a data como chave
    return arvore