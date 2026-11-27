import random
from datetime import datetime, timedelta
from mongo_cursos.conexao import obter_banco



def gera_cursos():
    categorias = ["Dados", "Programação", "Design", "Marketing", "Idiomas"]
    produtos = []
    tags_possiveis = ["python", "sql", "iniciante", "avancado", "pratica", "certificado"]
    instrutores = [    {"nome": "Rui", "email": "rui@loja.com"},
                   {"nome": "Eva", "email": "eva@loja.com"},
                   {"nome": "Fernado", "email": "Fer@loja.com"},
                   {"nome": "Fabio", "email": "Fabioarrasa@ulbra.com"}]
    for i in range(1,31):
        modulos = []
        for n in range(1, random.randint(3, 6) + 1):
            modulos.append({
                    "ordem": n,
                    "titulo": f"Capítulo {n}",
                    "aulas": ["g1", "g2"],
            })
        produtos.append({
            "titulo":f"Curso{i}",
            "categoria": random.choice(categorias),
            "preco": round(random.uniform(10,200),2),
            "vagas": random.randint(10,50),
            "modulos": modulos,
            "carga_horaria": random.randint(10, 60),
            "tags":  random.sample(tags_possiveis, 2),
            "instrutor": random.choice(instrutores),
        })
    return produtos

def gera_alunos():
    nomes = ["Ana", "Andrey", "Pedroca", "Rayene", "Fernada","Joao","Elis","Luiz","Estival","Gabriel"]
    alunos = []
    for i in range(1, 11):
        alunos.append({
            "nome": nomes[i - 1],
            "email": f"cliente{i}@academia.com",
            "data_cadastro": datetime.now() - timedelta(days=random.randint(0, 365)),
        })
    return alunos

def gera_matriculas(ids_alunos, ids_cursos):
    todos_os_pares = [(a, c) for a in ids_alunos for c in ids_cursos]
    pares = random.sample(todos_os_pares, 30)
    matriculas = []
    for a, c in pares:
        progresso = random.choice([0, 25, 50, 100])
        matricula = {
            "aluno_id": a,
            "curso_id": c,
            "data_matricula": datetime.now() - timedelta(days=random.randint(0, 365)),
            "progresso": progresso,
            "concluida": progresso == 100,
        }
        if progresso == 100:
            matricula["nota"] = random.randint(1, 5)
        matriculas.append(matricula)
    return matriculas

def popular_banco():
    banco = obter_banco()
    if banco["alunos"].count_documents({}) > 0:
        print("ja ta tudo em ordem Rapa, para de tentar colocar mais coisa que voce nao sabe LOL ")
        return
    res_alunos = banco["alunos"].insert_many(gera_alunos())
    res_cursos = banco["cursos"].insert_many(gera_cursos())
    matriculas = gera_matriculas(res_alunos.inserted_ids, res_cursos.inserted_ids)
    banco["matriculas"].insert_many(matriculas)
    print("Banco populado")
