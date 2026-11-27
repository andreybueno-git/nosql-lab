import os
from pymongo import MongoClient


def obter_banco():
    uri = os.environ["MONGO_URI"]
    nome = os.environ["MONGO_DB"]
    cliente = MongoClient(uri)
    return cliente[nome]

