"""Acesso ao banco: conexão e as 4 operações do CRUD (SELECT, INSERT, UPDATE, DELETE).

Todos os comandos usam parâmetros (?) em vez de concatenar valores no SQL,
o que evita SQL Injection.
"""
import re

import config


class ErroBanco(Exception):
    """Erro já traduzido para uma mensagem que pode ser mostrada ao usuário."""


def conectar():
    import pyodbc

    drivers = [d for d in pyodbc.drivers() if "SQL Server" in d]
    if not drivers:
        raise ErroBanco("Nenhum driver ODBC do SQL Server foi encontrado.\n"
                        "Instale o 'ODBC Driver 18 for SQL Server' da Microsoft.")
    # prefere o driver mais novo (18 > 17 > SQL Server Native/antigo)
    driver = sorted(drivers, key=lambda d: [int(n) for n in re.findall(r"\d+", d)] or [0])[-1]

    partes = [f"DRIVER={{{driver}}}", f"SERVER={config.SERVIDOR}", f"DATABASE={config.BANCO}",
              "TrustServerCertificate=yes"]
    if config.AUTENTICACAO_WINDOWS:
        partes.append("Trusted_Connection=yes")
    else:
        partes += [f"UID={config.USUARIO}", f"PWD={config.SENHA}"]
    try:
        return pyodbc.connect(";".join(partes), autocommit=False, timeout=5), "sqlserver"
    except pyodbc.Error as e:
        raise ErroBanco(f"Não foi possível conectar em {config.SERVIDOR} / {config.BANCO}.\n"
                        f"Confira o arquivo config.py.\n\nDetalhe: {e}") from e


class Repositorio:
    def __init__(self, conexao, tabela, dialeto="sqlserver"):
        self.con = conexao
        self.t = tabela
        self.dialeto = dialeto
        self.colunas = [c.nome for c in tabela.campos]

    # ---------- READ ----------
    def listar(self):
        sql = f"SELECT {self.t.chave}, {', '.join(self.colunas)} FROM {self.t.nome}"
        if self.t.ordem:
            sql += f" ORDER BY {self.t.ordem}"
        cur = self._executar(sql)
        nomes = [self.t.chave] + self.colunas
        return [dict(zip(nomes, linha)) for linha in cur.fetchall()]

    # ---------- CREATE ----------
    def inserir(self, valores):
        cols = ", ".join(self.colunas)
        marcas = ", ".join("?" for _ in self.colunas)
        params = [valores[c] for c in self.colunas]
        if self.dialeto == "sqlserver":
            sql = (f"SET NOCOUNT ON; INSERT INTO {self.t.nome} ({cols}) VALUES ({marcas}); "
                   f"SELECT CAST(SCOPE_IDENTITY() AS INT);")
        else:
            sql = f"INSERT INTO {self.t.nome} ({cols}) VALUES ({marcas}) RETURNING {self.t.chave}"
        cur = self._executar(sql, params)
        novo_id = cur.fetchone()[0]
        self.con.commit()
        return novo_id

    # ---------- UPDATE ----------
    def atualizar(self, chave, valores):
        sets = ", ".join(f"{c} = ?" for c in self.colunas)
        params = [valores[c] for c in self.colunas] + [chave]
        cur = self._executar(f"UPDATE {self.t.nome} SET {sets} WHERE {self.t.chave} = ?", params)
        if cur.rowcount == 0:
            self.con.rollback()
            raise ErroBanco("O registro não foi encontrado. Ele pode ter sido excluído por outra pessoa.")
        self.con.commit()

    # ---------- DELETE ----------
    def excluir(self, chave):
        cur = self._executar(f"DELETE FROM {self.t.nome} WHERE {self.t.chave} = ?", [chave])
        if cur.rowcount == 0:
            self.con.rollback()
            raise ErroBanco("O registro não foi encontrado. Ele pode ter sido excluído por outra pessoa.")
        self.con.commit()

    # ---------- interno ----------
    def _executar(self, sql, params=()):
        try:
            cur = self.con.cursor()
            cur.execute(sql, params)
            return cur
        except Exception as e:
            try:
                self.con.rollback()
            except Exception:
                pass
            raise ErroBanco(self._traduzir(e)) from e

    def _traduzir(self, erro):
        msg = str(erro)
        m = re.search(r"\b((?:pk|fk|ck|uq|df)_\w+)", msg, re.IGNORECASE)
        if m:
            nome = m.group(1).lower()
            if nome in self.t.mensagens:
                return self.t.mensagens[nome]
            if nome.startswith("fk_"):
                return "Operação bloqueada: existem registros vinculados a este item em outra tabela."
            if nome.startswith("uq_"):
                return "Já existe um registro com esse valor."
            if nome.startswith("ck_"):
                return f"Valor fora das regras do banco (restrição {nome})."
        return f"Erro no banco de dados:\n{msg}"
