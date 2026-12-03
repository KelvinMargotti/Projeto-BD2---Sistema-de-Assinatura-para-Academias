"""Configuração da conexão com o SQL Server.

Ajuste SERVIDOR de acordo com a instalação de cada um:
  - SQL Server Express padrão: r"localhost\\SQLEXPRESS"
  - SQL Server Developer/instância padrão: "localhost"
O nome exato aparece na tela de login do SSMS (campo "Server name").
"""

SERVIDOR = r"localhost\SQLEXPRESS"
BANCO = "futurefit"

# True = autenticação do Windows (a mesma que você usa para entrar no SSMS)
# False = usuário e senha do SQL Server (preencha abaixo)
AUTENTICACAO_WINDOWS = True
USUARIO = "sa"
SENHA = ""
