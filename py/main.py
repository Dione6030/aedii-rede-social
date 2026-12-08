"""
Atividade Final - AED II - Rede Social
Ponto de partida em Python. Leia o README.md na raiz do repositório.

Este arquivo apenas carrega os dados. Todo o resto é com você:
crie suas próprias estruturas (hash, AVL, heap, grafo, ordenação)
em quantos arquivos quiser dentro desta pasta.
"""

from datetime import date
from aedlib import inicializar_tabela_hash, mapeia_ids, recomendacoes, obter_comunidades, obter_top10_seguidos, obter_top10_posts, obter_arvore_posts, obter_ranking  # biblioteca base do projeto (obrigatória - não remova)

def buscar_perfil(tabela_usuarios, id_para_nome, maior_id):
    entrada = input("Digite o @username para buscar: ").strip()
    if not entrada:
        return

    # Chama o método da sua classe TabelaHash para exibir os dados
    ficha = tabela_usuarios.buscar(entrada)

    if ficha is not None:
        # Garante que o @ apareça no título mesmo se você digitou sem ele
        user_exibicao = entrada if entrada.startswith("@") else f"@{entrada}"

        print("\n" + "=" * 40)
        print(f" PERFIL ENCONTRADO: {user_exibicao}")
        print("=" * 40)
        print(f" Nome Completo  : {ficha[0]}")
        print(f" Data Cadastro  : {ficha[1]}")
        print(f" Seguidores     : {len(ficha[2])}")
        print(f" Seguindo       : {len(ficha[3])}")
        print(f" Total de Posts : {ficha[4]}")

        sugestoes = recomendacoes(ficha, tabela_usuarios, id_para_nome, maior_id, limite=5)
        print("\n Sugestão de amizade:")
        if len(sugestoes) == 0:
            print("   Nenhuma sugestão disponível no momento")
        else:
            for recomendado in sugestoes:
                print(f"   - {recomendado[0]} ({recomendado[1]} amigos em comum)")
        print("=" * 40 + "\n")
    else:
        print(f"\n[!] Usuário '{entrada}' não encontrado na base.\n")


def exibir_comunidades(id_para_nome, tabela_usuarios):
    comunidades = obter_comunidades(id_para_nome, tabela_usuarios)

    print("\n" + "=" * 40)
    print(f" COMUNIDADES DA REDE")
    print("=" * 40)

    isolados = 0
    if len(comunidades) == 0:
        print(" Nenhuma comunidade encontrada.")
    else:
        for i in range(len(comunidades)):
            nome_lider = comunidades[i][0]
            tamanho = comunidades[i][1]
            if tamanho >= 2:
                print(f" {i + 1}ª Comunidade | Representante: {nome_lider} | Membros: {tamanho}")
            else:
                isolados += 1

    total_reais = len(comunidades) - isolados
    print("-" * 40)
    print(f" Total de comunidades    : {total_reais}")
    print(f" Usuários isolados       : {isolados}")
    print("=" * 40 + "\n")

def exibir_mais_seguidos(tabela_usuarios):
    ranking = obter_top10_seguidos(tabela_usuarios)

    print("\n" + "=" * 40)
    print(" TOP 10 USUÁRIOS MAIS SEGUIDOS")
    print("=" * 40)

    if len(ranking) == 0:
        print(" Nenhum usuário encontrado na base.")
    else:
        for i in range(len(ranking)):
            usuario = ranking[i][0]
            seguidores = ranking[i][1]
            print(f" {i + 1:2d}º | {usuario} ({seguidores} seguidores)")
    print("=" * 40 + "\n")

def exibir_posts_curtidos(id_para_nome):
    ranking = obter_top10_posts(id_para_nome)

    print("\n" + "=" * 50)
    print(" TOP 10 POSTS MAIS CURTIDOS")
    print("=" * 50)

    if len(ranking) == 0:
        print(" Nenhum post encontrado na base.")
    else:
        for post in ranking:
            indice = post[0]
            texto = post[1]
            curtidas = post[2]
            usuario = post[3]
            data = post[4]
            print(f" {indice:2d}º | {usuario} ({curtidas} curtidas) | {data}")
            print(f"      \"{texto}\"")
            print("-" * 50)
    print()

def exibir_posts_entre(arvore, id_para_nome):
    data_inicio = input("Data inicial (AAAA-MM-DD): ").strip()
    data_fim = input("Data final   (AAAA-MM-DD): ").strip()
    if not valida_data(data_inicio) or not valida_data(data_fim):
        print("\n[!] Data inválida. Por favor, use uma data válida do calendário.\n")
        return
    if data_inicio > data_fim:
        data_inicio, data_fim = data_fim, data_inicio
    posts = arvore.posts_entre(data_inicio, data_fim)
    
    print("\n" + "=" * 50)
    print(f" POSTS ENTRE {data_inicio} E {data_fim}")
    print(f" Posts encontrados: {len(posts)}")
    print("=" * 50)

    if len(posts) == 0:
        print(" Nenhum post encontrado nesse intervalo.")
    else:
        for i in range(len(posts)):
            post = posts[i]
            usuario_id = int(post[1])
            autor = (
                id_para_nome[usuario_id]
                if 0 <= usuario_id < len(id_para_nome) and id_para_nome[usuario_id] is not None
                else f"@{usuario_id}"
            )
            print(f" {i + 1:2d}º | {post[2]} | {autor} ({post[3]} curtidas) | {post[4]}")
    print()

def valida_data(texto):
    if len(texto) != 10 or texto[4] != "-" or texto[7] != "-":
        return False
    for i in range(10):
        if i not in (4, 7) and texto[i] not in "0123456789":
            return False
    try:
        date(int(texto[:4]), int(texto[5:7]), int(texto[8:10]))
    except ValueError:
        return False
    return True

def exibir_ranking(tabela_usuarios):
    ranking = obter_ranking(tabela_usuarios)

    print("\n" + "=" * 50)
    print(" RANKING DE ENGAJAMENTO (TOP 20)")
    print("=" * 50)
    for i in range(min(20, len(ranking))):
        print(f" {i + 1:2d}º | {ranking[i][1]} ({ranking[i][0]} pontos)")

    while True:
        consulta = input("\nVer a posição de um usuário (Enter para sair): ").strip()
        if not consulta:
            break

        if not consulta.startswith("@"):
            consulta = "@" + consulta
        posicao = None
        for i in range(len(ranking)):
            if ranking[i][1] == consulta:
                posicao = i + 1
                break
        if posicao is None:
            print(f"\n[!] Usuário '{consulta}' não encontrado.\n")
        else:
            print(f"\n {consulta} está na posição {posicao}º ({ranking[posicao - 1][0]} pontos)\n")

def main():
    print("Iniciando sistema da Rede Social...")
    # Na 1ª execução, lê os CSVs e gera o backup_tabela.json.
    # Nas próximas, carrega instantaneamente do JSON.
    tabela_usuarios = inicializar_tabela_hash()
    id_para_nome, maior_id = mapeia_ids(tabela_usuarios)
    arvore_posts = obter_arvore_posts()
    print(f"Base carregada com sucesso! ({tabela_usuarios.quantidade_itens} usuários prontos)\n")

    while True:
        print("-" * 40)
        print(" 1 - Buscar perfil de usuário")
        print(" 2 - Listar comunidades da rede")
        print(" 3 - Listar os TOP10 mais seguidos")
        print(" 4 - Listar os TOP10 posts mais curtidos")
        print(" 5 - Listar posts entre duas datas")
        print(" 6 - Listar ranking de engajamento")
        print(" 0 - Sair")
        opcao = input("Escolha uma opção: ").strip()

        if opcao == "0":
            print("Encerrando o sistema...")
            break
        elif opcao == "1":
            buscar_perfil(tabela_usuarios, id_para_nome, maior_id)
        elif opcao == "2":
            exibir_comunidades(id_para_nome, tabela_usuarios)
        elif opcao == "3":
            exibir_mais_seguidos(tabela_usuarios)
        elif opcao == "4":
            exibir_posts_curtidos(id_para_nome)
        elif opcao == "5":
            exibir_posts_entre(arvore_posts, id_para_nome)
        elif opcao == "6":
            exibir_ranking(tabela_usuarios)
        else:
            print("\n[!] Opção inválida.\n")

if __name__ == "__main__":
    main()
