from mongo_cursos.conexao import obter_banco
from datetime import datetime
from pymongo.errors import DuplicateKeyError

def buscar_cursos(categoria=None, preco_max=None, tag=None):
    banco = obter_banco()
    filtro = {}
    if categoria:
        filtro["categoria"] = categoria
    if preco_max is not None:
        filtro["preco"] = {"$lte": preco_max}
    if tag:
        filtro["tags"] = tag
    return list(banco["cursos"].find(filtro, {"modulos": 0}))


def adicionar_modulo(curso_id, modulo):
    banco = obter_banco()
    resultado = banco["cursos"].update_one(
        {"_id": curso_id},
        {"$push": {"modulos": modulo}},
    )
    return resultado.matched_count == 1


def atualizar_progresso(matricula_id, progresso):
    if not 0 <= progresso <= 100:
        raise ValueError("progresso deve estar entre 0 e 100")
    banco = obter_banco()
    resultado = banco["matriculas"].update_one(
        {"_id": matricula_id},
        {"$set": {"progresso": progresso, "concluida": progresso == 100}},
    )
    return resultado.matched_count == 1


def remover_aluno(aluno_id):
    banco = obter_banco()
    apagadas = banco["matriculas"].delete_many({"aluno_id": aluno_id})
    apagado = banco["alunos"].delete_one({"_id": aluno_id})
    return apagado.deleted_count, apagadas.deleted_count

def reservar_vaga(curso_id):
    banco = obter_banco()
    resultado = banco["cursos"].update_one(
        {"_id": curso_id, "vagas": {"$gt": 0}},
        {"$inc": {"vagas": -1}},
    )
    return resultado.matched_count == 1

def matricular_aluno(aluno_id, curso_id):
    banco = obter_banco()
    if not reservar_vaga(curso_id):
        return "sem_vagas"
    try:
        banco["matriculas"].insert_one({
            "aluno_id": aluno_id,
            "curso_id": curso_id,
            "data_matricula": datetime.now(),
            "progresso": 0,
            "concluida": False,
        })
    except DuplicateKeyError:
        banco["cursos"].update_one(
            {"_id": curso_id}, {"$inc": {"vagas": 1}}
        )
        return "ja_matriculado"
    return "ok"
def avaliar_matricula(matricula_id, nota):
    if not 1 <= nota <= 5:
        raise ValueError("nota deve estar entre 1 e 5")
    banco = obter_banco()
    resultado = banco["matriculas"].update_one(
        {"_id": matricula_id, "concluida": True},
        {"$set": {"nota": nota}},
    )
    return resultado.matched_count == 1


def relatorio_cursos_mais_bem_avaliados(limite=5):
    banco = obter_banco()
    pipeline = [
        {"$match": {"nota": {"$exists": True}}},
        {"$group": {
            "_id": "$curso_id",
            "media": {"$avg": "$nota"},
            "avaliacoes": {"$sum": 1},
        }},
        {"$sort": {"media": -1, "avaliacoes": -1}},
        {"$limit": limite},
        {"$lookup": {
            "from": "cursos",
            "localField": "_id",
            "foreignField": "_id",
            "as": "curso",
        }},
        {"$unwind": "$curso"},
        {"$project": {
            "_id": 0,
            "titulo": "$curso.titulo",
            "media": {"$round": ["$media", 2]},
            "avaliacoes": 1,
        }},
    ]
    return list(banco["matriculas"].aggregate(pipeline))


def relatorio_matriculas_por_categoria():
    banco = obter_banco()
    pipeline = [
        {"$lookup": {
            "from": "cursos",
            "localField": "curso_id",
            "foreignField": "_id",
            "as": "curso",
        }},
        {"$unwind": "$curso"},
        {"$group": {"_id": "$curso.categoria", "matriculas": {"$sum": 1}}},
        {"$sort": {"matriculas": -1}},
        {"$project": {"_id": 0, "categoria": "$_id", "matriculas": 1}},
    ]
    return list(banco["matriculas"].aggregate(pipeline))


def relatorio_taxa_conclusao():
    banco = obter_banco()
    pipeline = [
        {"$group": {
            "_id": "$curso_id",
            "total": {"$sum": 1},
            "concluidas": {"$sum": {"$cond": ["$concluida", 1, 0]}},
        }},
        {"$lookup": {
            "from": "cursos",
            "localField": "_id",
            "foreignField": "_id",
            "as": "curso",
        }},
        {"$unwind": "$curso"},
        {"$project": {
            "_id": 0,
            "titulo": "$curso.titulo",
            "total": 1,
            "concluidas": 1,
            "taxa": {"$round": [
                {"$multiply": [{"$divide": ["$concluidas", "$total"]}, 100]},
                1,
            ]},
        }},
        {"$sort": {"taxa": -1, "total": -1}},
    ]
    return list(banco["matriculas"].aggregate(pipeline))