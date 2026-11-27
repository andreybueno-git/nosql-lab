from mongo_cursos.conexao import obter_banco
from mongo_cursos import repositorio


def achar_aluno(email):
    return obter_banco()["alunos"].find_one({"email": email})


def achar_curso(titulo):
    return obter_banco()["cursos"].find_one({"titulo": titulo})


def achar_matricula(email, titulo):
    aluno = achar_aluno(email)
    curso = achar_curso(titulo)
    if not aluno or not curso:
        return None
    return obter_banco()["matriculas"].find_one(
        {"aluno_id": aluno["_id"], "curso_id": curso["_id"]}
    )


def buscar():
    categoria = input("Categoria (Enter para qualquer): ").strip() or None
    texto = input("Preço máximo (Enter para qualquer): ").strip()
    preco_max = float(texto) if texto else None
    tag = input("Tag (Enter para qualquer): ").strip() or None
    cursos = repositorio.buscar_cursos(categoria, preco_max, tag)
    if not cursos:
        print("Nenhum curso encontrado.")
    for c in cursos:
        print(f"{c['titulo']} | {c['categoria']} | R$ {c['preco']:.2f} | vagas: {c['vagas']}")


def matricular():
    email = input("E-mail do aluno: ").strip()
    titulo = input("Título do curso: ").strip()
    aluno = achar_aluno(email)
    curso = achar_curso(titulo)
    if not aluno or not curso:
        print("Aluno ou curso não encontrado.")
        return
    resultado = repositorio.matricular_aluno(aluno["_id"], curso["_id"])
    mensagens = {
        "ok": "Matrícula feita.",
        "sem_vagas": "Curso sem vagas.",
        "ja_matriculado": "Aluno já está matriculado nesse curso.",
    }
    print(mensagens[resultado])


def atualizar_progresso():
    email = input("E-mail do aluno: ").strip()
    titulo = input("Título do curso: ").strip()
    matricula = achar_matricula(email, titulo)
    if not matricula:
        print("Matrícula não encontrada.")
        return
    try:
        progresso = int(input("Novo progresso (0 a 100): "))
        ok = repositorio.atualizar_progresso(matricula["_id"], progresso)
    except ValueError as erro:
        print("Valor inválido:", erro)
        return
    print("Progresso atualizado." if ok else "Não foi possível atualizar.")


def avaliar():
    email = input("E-mail do aluno: ").strip()
    titulo = input("Título do curso: ").strip()
    matricula = achar_matricula(email, titulo)
    if not matricula:
        print("Matrícula não encontrada.")
        return
    try:
        nota = int(input("Nota (1 a 5): "))
        ok = repositorio.avaliar_matricula(matricula["_id"], nota)
    except ValueError as erro:
        print("Valor inválido:", erro)
        return
    print("Avaliação registrada." if ok else "Só dá para avaliar curso concluído.")


def mostrar_melhores():
    linhas = repositorio.relatorio_cursos_mais_bem_avaliados()
    print("\n--- Cursos mais bem avaliados ---")
    if not linhas:
        print("Ainda não há avaliações.")
    for r in linhas:
        print(f"{r['titulo']}: média {r['media']} ({r['avaliacoes']} avaliações)")


def mostrar_por_categoria():
    print("\n--- Matrículas por categoria ---")
    for r in repositorio.relatorio_matriculas_por_categoria():
        print(f"{r['categoria']}: {r['matriculas']}")


def mostrar_conclusao():
    print("\n--- Taxa de conclusão por curso ---")
    for r in repositorio.relatorio_taxa_conclusao():
        print(f"{r['titulo']}: {r['taxa']}% ({r['concluidas']} de {r['total']})")


def mostrar_relatorios():
    mostrar_melhores()
    mostrar_por_categoria()
    mostrar_conclusao()


OPCOES = {
    "1": ("Buscar cursos", buscar),
    "2": ("Matricular aluno", matricular),
    "3": ("Atualizar progresso", atualizar_progresso),
    "4": ("Avaliar curso", avaliar),
    "5": ("Exibir os três relatórios", mostrar_relatorios),
}


def menu():
    while True:
        print("\n=== Aprenda+ ===")
        for numero, (nome, _) in OPCOES.items():
            print(f"{numero} - {nome}")
        print("0 - Sair")
        escolha = input("Escolha: ").strip()
        if escolha == "0":
            print("Até mais.")
            break
        if escolha in OPCOES:
            OPCOES[escolha][1]()
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    menu()