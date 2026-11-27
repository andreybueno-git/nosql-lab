from mongo_cursos.conexao import obter_banco
from pymongo.errors import WriteError


validador = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["titulo","categoria","preco","vagas","modulos"],
        "properties": {
            "titulo": {"bsonType": "string"},
            "categoria": {"bsonType": "string"},
            "preco": {"bsonType": "number", "minimum": 0 },
            "vagas": {"bsonType": "number", "minimum": 0 },
            "modulos": {"bsonType": "array"},
        },
    }
}

def criar_colecao_cursos():
    banco = obter_banco()
    banco.create_collection("cursos", validator=validador)
    


def testar_preco_negativo():
    banco = obter_banco()
    try:
        banco["cursos"].insert_one({"titulo": "Curso de teste","categoria":"Dados", "preco": -5,"vagas": 10, "modulos":[] })
        print("ERRO: o banco aceitou preço negativo")
    except WriteError:
        print("Rejeitado, como esperado")
        


    
def criar_indices():
    banco = obter_banco()
    banco["alunos"].create_index("email", unique=True)
    banco["matriculas"].create_index(
        [("aluno_id", 1), ("curso_id", 1)], unique=True
    )