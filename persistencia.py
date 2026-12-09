"""Histórico local e transacional das execuções."""
from contextlib import closing
import json
import sqlite3
from dados import BASE

ARQUIVO = BASE / "historico.sqlite3"


def conexao():
    db = sqlite3.connect(ARQUIVO)
    db.execute("CREATE TABLE IF NOT EXISTS execucoes (id INTEGER PRIMARY KEY, data TEXT, nome TEXT, metodo TEXT, conflitos INTEGER, penalidade INTEGER, registro TEXT)")
    return db


def salvar(registro):
    v = registro["auditoria"]
    with closing(conexao()) as db, db:
        cur = db.execute("INSERT INTO execucoes(data,nome,metodo,conflitos,penalidade,registro) VALUES(strftime('%Y-%m-%dT%H:%M:%fZ','now'),?,?,?,?,?)",
                         (registro["instancia"]["nome"], registro["metodo"], v["conflitos"], v["penalidade"],
                          json.dumps(registro, ensure_ascii=False)))
        return cur.lastrowid


def listar():
    with closing(conexao()) as db:
        db.row_factory = sqlite3.Row
        return [dict(r) for r in db.execute("SELECT id,data,nome,metodo,conflitos,penalidade FROM execucoes ORDER BY id DESC")]


def obter(chave):
    with closing(conexao()) as db:
        row = db.execute("SELECT registro FROM execucoes WHERE id=?", (chave,)).fetchone()
        if row is None:
            raise ValueError("Execução não encontrada.")
        return dict(json.loads(row[0]), id=chave)

