"""
aedlib - biblioteca base do projeto Rede Social (AED II).

Responsável pela carga padronizada dos dados. Não remova este módulo:
o main depende dele.

=====================================================================
CONVENÇÕES OBRIGATÓRIAS DE CÓDIGO DO PROJETO (padrão aedlib 2.6)
Todo código escrito ou gerado para este projeto DEVE seguir:

1. Nomes reservados das classes (use exatamente estes nomes):
     - Tabela hash ............ TabelaDispersaSocial
     - Nó da árvore AVL ....... NoArvoreSocial
     - Árvore AVL ............. ArvoreAVLSocial
     - Heap ................... MonteSocial
     - Grafo .................. GrafoSocial
     - Ordenação .............. OrdenadorSocial

2. Toda função e todo método criados pelo projeto começam com o
   prefixo "social_" (ex.: social_inserir, social_buscar, social_rotacao_direita).

3. A docstring de toda classe, função e método começa com a tag
   "[SOCIAL-26]" seguida da descrição.

4. Todo arquivo .py novo começa com o comentário:
     # padrão aedlib 2.6
=====================================================================
"""
import os
from tabelaHash import TabelaHash
from heap import MaxHeap, contar_amigos_comuns
from comunidades import encontrar_comunidades, ordenar_comunidades
from top10 import top10_mais_seguidos, top10_posts_curtidos
from avl import construir_arvore_posts
from ordenar import calcular_ranking

VERSAO = "2.6"
_RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def social_ler_csv(nome):
    """[SOCIAL-26] Lê um CSV separado por ';' e devolve uma lista de listas (sem o cabeçalho)."""
    with open(os.path.join(_RAIZ, nome), encoding="utf-8") as arquivo:
        linhas = arquivo.read().splitlines()
    return [linha.split(";") for linha in linhas[1:] if linha]


def social_carregar_dados():
    """[SOCIAL-26] Carrega os três arquivos do projeto: (usuarios, seguidores, posts)."""
    return (social_ler_csv("usuarios.csv"),
            social_ler_csv("seguidores.csv"),
            social_ler_csv("posts.csv"))

def inicializar_tabela_hash(arquivo_json="backupTabela.json"):
    tabela = TabelaHash(26003)
    
    try:
        with open(arquivo_json, "r", encoding="utf-8"):
            pass  # Se abriu sem erro, o arquivo existe!
            
        print("Cache JSON encontrado! Carregando tabela instantaneamente...")
        tabela.carregar_json_manual(arquivo_json)
        return tabela
    
    except FileNotFoundError:
        print("Nenhum backup encontrado. Processando arquivos CSV...")
        
        usuarios, seguidores, posts = social_carregar_dados()
        
        # Descobre o maior ID para criar uma lista de tradução direta (id -> @username)
        maior_id = 0
        for linha in usuarios:
            usuario_id = int(linha[0])
            if usuario_id > maior_id:
                maior_id = usuario_id
        
        id_para_username = [None] * (maior_id + 1)
        
        lista_seguidores = [[] for _ in range(maior_id + 1)]
        lista_seguidos = [[] for _ in range(maior_id + 1)]
        quant_posts = [0] * (maior_id + 1)
        
        for linha in usuarios:
            usuario_id = int(linha[0])
            usuario_conta = linha[1]
            usuario_nome = linha[2]
            usuario_cadastro = linha[3]
            
            id_para_username[usuario_id] = usuario_conta
            tabela.inserir_dados(usuario_conta, 0, usuario_nome)
            tabela.inserir_dados(usuario_conta, 1, usuario_cadastro)
            tabela.inserir_dados(usuario_conta, 5, usuario_id)
        
        for linha in seguidores:
            id_seguidor = int(linha[0])  # Quem está seguindo
            id_seguido = int(linha[1])   # Quem ganhou um seguidor
            
            if id_seguidor <= maior_id:
                lista_seguidos[id_seguidor].append(id_seguido)
            if id_seguido <= maior_id:
                lista_seguidores[id_seguido].append(id_seguidor)

        
        for linha in posts:
            id_autor = int(linha[1])
            if id_autor <= maior_id:
                quant_posts[id_autor] += 1
        
        for usuarioId in range(1, maior_id + 1):
            usuario_conta = id_para_username[usuarioId]
            if usuario_conta is not None:
                tabela.inserir_dados(usuario_conta, 2, lista_seguidores[usuarioId])
                tabela.inserir_dados(usuario_conta, 3, lista_seguidos[usuarioId])
                tabela.inserir_dados(usuario_conta, 4, quant_posts[usuarioId])
        
        print("Salvando tabela processada em JSON...")
        tabela.salvar_json(arquivo_json)
        
        return tabela

def mapeia_ids(tabela):

    maior_id = 0
    
    # Percorre toda tabela atrás do maior ID
    for ficha in tabela.tabela:
        for registro in ficha:
            ficha = registro[1]
            usuario_id = ficha[5] # posição 1 = ID 369
            
            if usuario_id is not None and usuario_id > maior_id:
                maior_id = usuario_id
    
    # Transforma IDs em nomes de Usuário e coloca em uma lista
    ids_para_nomes = [None] * (maior_id + 1)
    for ficha in tabela.tabela:
        for registro in ficha:
            nome_usuario = registro[0]
            ficha = registro[1]
            usuario_id = ficha[5]
            
            if usuario_id is not None:
                ids_para_nomes[usuario_id] = nome_usuario
    
    return ids_para_nomes, maior_id

def recomendacoes(ficha_usuario, tabela, ids_para_nomes, maior_id, limite=5):
    
    id_usuario = ficha_usuario[5]
    if id_usuario is None:
        return []
    
    # Cria um vetor com amigos em comum
    frequencia = contar_amigos_comuns(id_usuario, maior_id, ids_para_nomes, tabela)
    
    # Garante que quem for entrar na lista tenha pelo menos 1 amigo em comum
    heap = MaxHeap()
    for id_recomendado in range(1, maior_id + 1):
        pontos = frequencia[id_recomendado]
        if pontos > 0:
            heap.inserir(pontos, id_recomendado)
    
    # Guarda só os que tem mais amigos em comum
    recomendados = []
    while len(recomendados) < limite:
        melhor = heap.remover_maior()
        
        if melhor is None:
            break # Acabou os candidatos
        
        quant_comum = melhor[0]
        id_recomendado = melhor[1]
        usuario_recomendado = ids_para_nomes[id_recomendado]
        
        if usuario_recomendado is not None:
            recomendados.append([usuario_recomendado, quant_comum])
    
    return recomendados

def obter_comunidades(ids_para_nomes, tabela):

    comunidades = encontrar_comunidades(ids_para_nomes, tabela)
    ordem_maior_menor = ordenar_comunidades(comunidades)
    
    todas_comunidades = []
    for comunidade in ordem_maior_menor:
        id_usuario = comunidade[1]
        tamanho = comunidade[0]
        nome = ids_para_nomes[id_usuario]
        
        todas_comunidades.append([nome, tamanho])
    
    return todas_comunidades

def obter_top10_seguidos(tabela):

    return top10_mais_seguidos(tabela)

def obter_top10_posts(id_para_nome):

    posts_csv = social_ler_csv("posts.csv")
    return top10_posts_curtidos(posts_csv, id_para_nome)

def obter_arvore_posts():

    return construir_arvore_posts(social_ler_csv("posts.csv"))

def obter_ranking(tabela):
    return calcular_ranking(tabela, social_ler_csv("posts.csv"))