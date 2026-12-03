import os
import re
import tkinter as tk
from datetime import date, datetime
from tkinter import messagebox, ttk

import pyodbc
# (instalar previamente no terminal usando python -m pip install pyodbc) 


# Conexao

SERVIDOR = os.getenv("FF_SERVIDOR", r"localhost")          # ex.: localhost\SQLEXPRESS
BANCO = os.getenv("FF_BANCO", "futurefit")
USUARIO = os.getenv("FF_USUARIO", "")                      # vazio = Autenticacao do Windows
SENHA = os.getenv("FF_SENHA", "")
DRIVER = os.getenv("FF_DRIVER", "ODBC Driver 17 for SQL Server")


def conectar():
    cs = f"DRIVER={{{DRIVER}}};SERVER={SERVIDOR};DATABASE={BANCO};TrustServerCertificate=yes;"
    cs += f"UID={USUARIO};PWD={SENHA};" if USUARIO else "Trusted_Connection=yes;"
    return pyodbc.connect(cs, autocommit=False)



# Validacao (espelha as constraints do 01_ddl.sql)

def so_digitos(s):
    return re.sub(r"\D", "", s or "")


def validar(nome, cpf, email, telefone, nascimento, matricula):
    """Retorna (dados_limpos, erros)."""
    erros = []
    nome = nome.strip()
    if not nome:
        erros.append("Nome é obrigatório.")
    elif len(nome) > 100:
        erros.append("Nome deve ter no máximo 100 caracteres.")

    cpf = so_digitos(cpf)
    if len(cpf) != 11:
        erros.append("CPF deve ter 11 dígitos.")

    email = email.strip() or None
    if email and (len(email) > 100 or not re.fullmatch(r".+@.+\..+", email)):
        erros.append("E-mail inválido.")

    tel = so_digitos(telefone) or None
    if tel and len(tel) not in (10, 11):
        erros.append("Telefone deve ter 10 ou 11 dígitos (com DDD).")

    def data(txt, rotulo, minimo=None):
        try:
            d = datetime.strptime(txt.strip(), "%d/%m/%Y").date()
        except ValueError:
            erros.append(f"{rotulo}: use o formato DD/MM/AAAA.")
            return None
        if minimo and d < minimo:
            erros.append(f"{rotulo}: data muito antiga.")
        if d > date.today():
            erros.append(f"{rotulo}: não pode ser no futuro.")
        return d

    dt_nasc = data(nascimento, "Nascimento", date(1900, 1, 1))
    dt_mat = data(matricula, "Matrícula") if matricula.strip() else date.today()

    return dict(nome=nome, cpf=cpf, email=email, tel=tel, nasc=dt_nasc, mat=dt_mat), erros


# Acesso a dados

def inserir_aluno(d):
    """Insere pessoa e aluno em uma transacao. Retorna o codigo gerado."""
    cn = conectar()
    try:
        cur = cn.cursor()
        cur.execute(
            "INSERT INTO dbo.pessoa (nm_pessoa, nr_cpf, ds_email, nr_telefone, dt_nascimento) "
            "OUTPUT INSERTED.cd_pessoa VALUES (?, ?, ?, ?, ?)",
            d["nome"], d["cpf"], d["email"], d["tel"], d["nasc"],
        )
        cd = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO dbo.aluno (cd_aluno, dt_matricula, st_aluno) VALUES (?, ?, 1)",
            cd, d["mat"],
        )
        cn.commit()
        return cd
    except Exception:
        cn.rollback()
        raise
    finally:
        cn.close()


def ultimos_alunos(qtd=15):
    cn = conectar()
    try:
        cur = cn.cursor()
        cur.execute(
            "SELECT TOP (?) a.cd_aluno, p.nm_pessoa, p.nr_cpf, p.nr_telefone, a.dt_matricula "
            "FROM dbo.aluno a INNER JOIN dbo.pessoa p ON p.cd_pessoa = a.cd_aluno "
            "ORDER BY a.cd_aluno DESC",
            qtd,
        )
        return cur.fetchall()
    finally:
        cn.close()


def mensagem_erro(e):
    txt = str(e)
    if "uq_pessoa_cpf" in txt:
        return "Já existe uma pessoa cadastrada com este CPF."
    if "ck_pessoa" in txt:
        return "Algum dado não passou nas regras do banco (CPF, e-mail, telefone ou nascimento)."
    return f"Erro ao gravar no banco:\n{txt}"


# Tela

class TelaAluno(tk.Tk):
    CAMPOS = [
        ("nome", "Nome completo *"),
        ("cpf", "CPF * (11 dígitos)"),
        ("email", "E-mail"),
        ("telefone", "Telefone (DDD + número)"),
        ("nascimento", "Nascimento * (DD/MM/AAAA)"),
        ("matricula", "Matrícula (DD/MM/AAAA, vazio = hoje)"),
    ]

    def __init__(self):
        super().__init__()
        self.title("FutureFit - Cadastro de Aluno")
        self.resizable(False, False)
        self.vars = {k: tk.StringVar() for k, _ in self.CAMPOS}

        form = ttk.LabelFrame(self, text="Novo aluno", padding=12)
        form.grid(row=0, column=0, padx=12, pady=12, sticky="ew")
        for i, (k, rotulo) in enumerate(self.CAMPOS):
            ttk.Label(form, text=rotulo).grid(row=i, column=0, sticky="w", pady=3)
            ttk.Entry(form, textvariable=self.vars[k], width=42).grid(row=i, column=1, padx=(10, 0), pady=3)

        botoes = ttk.Frame(form)
        botoes.grid(row=len(self.CAMPOS), column=0, columnspan=2, pady=(10, 0), sticky="e")
        ttk.Button(botoes, text="Limpar", command=self.limpar).pack(side="left", padx=4)
        ttk.Button(botoes, text="Salvar", command=self.salvar).pack(side="left", padx=4)

        lista = ttk.LabelFrame(self, text="Últimos alunos cadastrados", padding=8)
        lista.grid(row=1, column=0, padx=12, pady=(0, 12))
        cols = ("cd", "nome", "cpf", "tel", "mat")
        self.tree = ttk.Treeview(lista, columns=cols, show="headings", height=8)
        for c, t, w in [("cd", "Cód.", 50), ("nome", "Nome", 230), ("cpf", "CPF", 100),
                        ("tel", "Telefone", 100), ("mat", "Matrícula", 90)]:
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w, anchor="w")
        self.tree.pack()

        self.bind("<Return>", lambda _e: self.salvar())
        self.atualizar_lista()

    def limpar(self):
        for v in self.vars.values():
            v.set("")

    def atualizar_lista(self):
        self.tree.delete(*self.tree.get_children())
        try:
            for cd, nome, cpf, tel, mat in ultimos_alunos():
                self.tree.insert("", "end", values=(cd, nome, cpf, tel or "", mat.strftime("%d/%m/%Y")))
        except Exception as e:
            messagebox.showerror("Conexão", f"Não foi possível ler o banco:\n{e}")

    def salvar(self):
        v = {k: var.get() for k, var in self.vars.items()}
        dados, erros = validar(v["nome"], v["cpf"], v["email"], v["telefone"], v["nascimento"], v["matricula"])
        if erros:
            messagebox.showwarning("Verifique os dados", "\n".join(erros))
            return
        try:
            cd = inserir_aluno(dados)
        except Exception as e:
            messagebox.showerror("Erro", mensagem_erro(e))
            return
        messagebox.showinfo("Sucesso", f"Aluno cadastrado com o código {cd}.")
        self.limpar()
        self.atualizar_lista()


if __name__ == "__main__":
    TelaAluno().mainloop()