"""FutureFit - CRUD com interface gráfica (Tkinter).

Execute com:  python app.py
A tabela manipulada é definida em tabelas.py (TABELA_ATIVA).
"""
import datetime as dt
import tkinter as tk
from decimal import Decimal, InvalidOperation
from tkinter import messagebox, ttk

import db
from tabelas import TABELA_ATIVA

COR_FUNDO = "#F4F6F8"
COR_PRIMARIA = "#2F7D5B"
COR_TEXTO = "#1F2933"


class ErroValidacao(Exception):
    pass


class AppCrud(tk.Tk):
    def __init__(self, repositorio):
        super().__init__()
        self.repo = repositorio
        self.t = repositorio.t
        self.registros = []
        self.chave_selecionada = None
        self.widgets = {}
        self.vars = {}

        self.title(f"FutureFit - {self.t.titulo}")
        self.geometry("1000x680")
        self.minsize(860, 560)
        self.configure(bg=COR_FUNDO)
        self._estilos()
        self._montar_tela()
        self.carregar()
        self.limpar()

    # ------------------------------------------------------------ layout
    def _estilos(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(".", font=("Segoe UI", 10), background=COR_FUNDO, foreground=COR_TEXTO)
        s.configure("TLabelframe", background=COR_FUNDO)
        s.configure("TLabelframe.Label", font=("Segoe UI", 10, "bold"), foreground=COR_PRIMARIA, background=COR_FUNDO)
        s.configure("Titulo.TLabel", font=("Segoe UI", 16, "bold"), foreground=COR_PRIMARIA)
        s.configure("Sub.TLabel", foreground="#52606D")
        s.configure("Treeview", rowheight=26, font=("Segoe UI", 10))
        s.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#DDE3E8")
        s.map("Treeview", background=[("selected", COR_PRIMARIA)], foreground=[("selected", "white")])
        s.configure("Acao.TButton", padding=(14, 6))
        s.configure("Primario.TButton", padding=(14, 6), foreground="white", background=COR_PRIMARIA)
        s.map("Primario.TButton", background=[("active", "#256649"), ("disabled", "#9DBFAE")])
        s.configure("Perigo.TButton", padding=(14, 6), foreground="white", background="#B83232")
        s.map("Perigo.TButton", background=[("active", "#962828"), ("disabled", "#D9A3A3")])

    def _montar_tela(self):
        topo = ttk.Frame(self, padding=(16, 12, 16, 4))
        topo.pack(fill="x")
        ttk.Label(topo, text=f"FutureFit  ·  {self.t.titulo}", style="Titulo.TLabel").pack(side="left")
        ttk.Label(topo, text=f"tabela: {self.t.nome}", style="Sub.TLabel").pack(side="right")

        # ---------- formulário ----------
        form = ttk.LabelFrame(self, text="Dados do registro", padding=12)
        form.pack(fill="x", padx=16, pady=8)
        self.lbl_modo = ttk.Label(form, text="", style="Sub.TLabel")
        self.lbl_modo.grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 6))

        linha, coluna = 1, 0
        for c in self.t.campos:
            rot = c.rotulo + (" *" if c.obrigatorio and c.tipo != "booleano" else "")
            if c.tipo == "texto_longo":
                if coluna:
                    linha, coluna = linha + 1, 0
                ttk.Label(form, text=rot).grid(row=linha, column=0, sticky="nw", padx=(0, 8), pady=4)
                w = tk.Text(form, height=3, width=60, font=("Segoe UI", 10), relief="solid", bd=1, wrap="word")
                w.grid(row=linha, column=1, columnspan=3, sticky="we", pady=4)
                linha += 1
            else:
                ttk.Label(form, text=rot).grid(row=linha, column=coluna, sticky="w", padx=(0 if coluna == 0 else 24, 8), pady=4)
                w = self._criar_widget(form, c)
                w.grid(row=linha, column=coluna + 1, sticky="we", pady=4)
                coluna += 2
                if coluna >= 4:
                    linha, coluna = linha + 1, 0
            self.widgets[c.nome] = w
        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)
        ttk.Label(form, text="* campos obrigatórios", style="Sub.TLabel").grid(row=linha + 1, column=0, columnspan=4, sticky="w", pady=(6, 0))

        # ---------- botões ----------
        barra = ttk.Frame(self, padding=(16, 0))
        barra.pack(fill="x")
        self.btn_novo = ttk.Button(barra, text="Novo", style="Acao.TButton", command=self.limpar)
        self.btn_inserir = ttk.Button(barra, text="Inserir", style="Primario.TButton", command=self.inserir)
        self.btn_atualizar = ttk.Button(barra, text="Salvar alterações", style="Primario.TButton", command=self.atualizar)
        self.btn_excluir = ttk.Button(barra, text="Excluir", style="Perigo.TButton", command=self.excluir)
        for b in (self.btn_novo, self.btn_inserir, self.btn_atualizar, self.btn_excluir):
            b.pack(side="left", padx=(0, 8))

        self.var_busca = tk.StringVar()
        self.var_busca.trace_add("write", lambda *_: self._preencher_grade())
        ttk.Entry(barra, textvariable=self.var_busca, width=22).pack(side="right")
        ttk.Label(barra, text="Buscar:").pack(side="right", padx=(16, 6))
        ttk.Button(barra, text="Recarregar", style="Acao.TButton", command=self.carregar).pack(side="right")

        # ---------- grade ----------
        quadro = ttk.LabelFrame(self, text="Registros cadastrados", padding=8)
        quadro.pack(fill="both", expand=True, padx=16, pady=(10, 4))
        self.cols_grade = [c for c in self.t.campos if c.na_grade]
        ids = ["__chave"] + [c.nome for c in self.cols_grade]
        self.grade = ttk.Treeview(quadro, columns=ids, show="headings", selectmode="browse")
        self.grade.heading("__chave", text="Código")
        self.grade.column("__chave", width=70, anchor="center", stretch=False)
        for c in self.cols_grade:
            self.grade.heading(c.nome, text=c.rotulo)
            ancora = "e" if c.tipo in ("decimal", "inteiro") else "center" if c.tipo in ("booleano", "data") else "w"
            self.grade.column(c.nome, width=c.largura_grade, anchor=ancora)
        rolagem = ttk.Scrollbar(quadro, orient="vertical", command=self.grade.yview)
        self.grade.configure(yscrollcommand=rolagem.set)
        self.grade.pack(side="left", fill="both", expand=True)
        rolagem.pack(side="right", fill="y")
        self.grade.tag_configure("par", background="#FFFFFF")
        self.grade.tag_configure("impar", background="#EEF2F5")
        self.grade.bind("<<TreeviewSelect>>", self._ao_selecionar)

        self.status = ttk.Label(self, text="", style="Sub.TLabel", padding=(16, 2, 16, 8))
        self.status.pack(fill="x")

    def _criar_widget(self, pai, c):
        if c.tipo == "opcoes":
            w = ttk.Combobox(pai, state="readonly", values=list(c.opcoes.values()), width=28)
        elif c.tipo == "booleano":
            var = tk.BooleanVar()
            self.vars[c.nome] = var
            w = ttk.Checkbutton(pai, variable=var, text="Sim")
        else:
            w = ttk.Entry(pai, width=30)
            if c.tipo == "data":
                w.insert(0, "")
        return w

    # ------------------------------------------------------------ leitura/escrita do formulário
    def _get_texto(self, c):
        w = self.widgets[c.nome]
        if c.tipo == "texto_longo":
            return w.get("1.0", "end").strip()
        return w.get().strip()

    def _set_valor(self, c, valor):
        w = self.widgets[c.nome]
        if c.tipo == "booleano":
            self.vars[c.nome].set(bool(valor))
        elif c.tipo == "opcoes":
            w.set(c.opcoes.get(valor, "") if valor is not None else "")
        elif c.tipo == "texto_longo":
            w.delete("1.0", "end")
            w.insert("1.0", "" if valor is None else str(valor))
        else:
            w.delete(0, "end")
            w.insert(0, self._formatar(c, valor, para_edicao=True))

    def _ler_formulario(self):
        valores = {}
        for c in self.t.campos:
            if c.tipo == "booleano":
                valores[c.nome] = self.vars[c.nome].get()
                continue
            txt = self._get_texto(c)
            if txt == "":
                if c.obrigatorio:
                    raise ErroValidacao(f'O campo "{c.rotulo}" é obrigatório.')
                valores[c.nome] = None
                continue
            if c.tipo == "opcoes":
                valores[c.nome] = next(k for k, v in c.opcoes.items() if v == txt)
            elif c.tipo in ("inteiro", "decimal"):
                try:
                    num = Decimal(txt.replace(".", "").replace(",", ".")) if "," in txt else Decimal(txt)
                except InvalidOperation:
                    raise ErroValidacao(f'O campo "{c.rotulo}" precisa ser um número.')
                if c.tipo == "inteiro" and num != int(num):
                    raise ErroValidacao(f'O campo "{c.rotulo}" precisa ser um número inteiro.')
                if c.minimo is not None and num < Decimal(str(c.minimo)):
                    raise ErroValidacao(f'O campo "{c.rotulo}" deve ser no mínimo {self._numero_br(c.minimo)}.')
                if c.maximo is not None and num > Decimal(str(c.maximo)):
                    raise ErroValidacao(f'O campo "{c.rotulo}" deve ser no máximo {self._numero_br(c.maximo)}.')
                valores[c.nome] = int(num) if c.tipo == "inteiro" else num.quantize(Decimal("0.01"))
            elif c.tipo == "data":
                try:
                    valores[c.nome] = dt.datetime.strptime(txt, "%d/%m/%Y").date()
                except ValueError:
                    raise ErroValidacao(f'O campo "{c.rotulo}" precisa estar no formato dd/mm/aaaa.')
            else:
                if c.tamanho and len(txt) > c.tamanho:
                    raise ErroValidacao(f'O campo "{c.rotulo}" aceita no máximo {c.tamanho} caracteres '
                                        f'(digitados: {len(txt)}).')
                valores[c.nome] = txt
        return valores

    # ------------------------------------------------------------ formatação
    @staticmethod
    def _numero_br(v):
        return f"{Decimal(str(v)):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    def _formatar(self, c, v, para_edicao=False):
        if v is None:
            return ""
        if c.tipo == "decimal":
            s = self._numero_br(v)
            return s.replace(".", "") if para_edicao else f"R$ {s}" if "R$" in c.rotulo else s
        if c.tipo == "data":
            if isinstance(v, str):
                v = dt.date.fromisoformat(v[:10])
            return v.strftime("%d/%m/%Y")
        if c.tipo == "booleano":
            return "Sim" if v else "Não"
        if c.tipo == "opcoes":
            return c.opcoes.get(v, str(v))
        return str(v)

    # ------------------------------------------------------------ grade
    def carregar(self):
        try:
            self.registros = self.repo.listar()
        except db.ErroBanco as e:
            messagebox.showerror("Erro ao carregar", str(e), parent=self)
            self.registros = []
        self._preencher_grade()

    def _preencher_grade(self, selecionar=None):
        self.grade.delete(*self.grade.get_children())
        termo = self.var_busca.get().strip().lower() if hasattr(self, "var_busca") else ""
        visiveis = 0
        for r in self.registros:
            textos = [self._formatar(c, r[c.nome]) for c in self.cols_grade]
            if termo and termo not in " ".join(textos).lower() and termo != str(r[self.t.chave]):
                continue
            iid = str(r[self.t.chave])
            self.grade.insert("", "end", iid=iid, values=[r[self.t.chave]] + textos,
                              tags=("par" if visiveis % 2 == 0 else "impar",))
            visiveis += 1
        self.status.config(text=f"{visiveis} de {len(self.registros)} registro(s) exibido(s)")
        if selecionar is not None and self.grade.exists(str(selecionar)):
            self.grade.selection_set(str(selecionar))
            self.grade.see(str(selecionar))

    def _ao_selecionar(self, _evento=None):
        sel = self.grade.selection()
        if not sel:
            return
        chave = int(sel[0])
        reg = next((r for r in self.registros if r[self.t.chave] == chave), None)
        if reg is None:
            return
        self.chave_selecionada = chave
        for c in self.t.campos:
            self._set_valor(c, reg[c.nome])
        self._atualizar_modo()

    # ------------------------------------------------------------ ações
    def limpar(self):
        self.chave_selecionada = None
        if self.grade.selection():
            self.grade.selection_remove(self.grade.selection())
        for c in self.t.campos:
            self._set_valor(c, c.padrao if not isinstance(c.padrao, str) or c.tipo != "decimal" else Decimal(c.padrao.replace(",", ".")))
        self._atualizar_modo()
        primeiro = next((c for c in self.t.campos if c.tipo in ("texto", "inteiro", "decimal", "data")), None)
        if primeiro:
            self.widgets[primeiro.nome].focus_set()

    def _atualizar_modo(self):
        editando = self.chave_selecionada is not None
        self.btn_inserir.state(["disabled"] if editando else ["!disabled"])
        self.btn_atualizar.state(["!disabled"] if editando else ["disabled"])
        self.btn_excluir.state(["!disabled"] if editando else ["disabled"])
        self.lbl_modo.config(text=(f"Editando o registro código {self.chave_selecionada}. "
                                   "Altere os campos e clique em \"Salvar alterações\", ou em \"Novo\" para cadastrar outro.")
                             if editando else "Novo registro: preencha os campos e clique em \"Inserir\".")

    def inserir(self):
        try:
            valores = self._ler_formulario()
            novo = self.repo.inserir(valores)
        except (ErroValidacao, db.ErroBanco) as e:
            messagebox.showwarning("Não foi possível inserir", str(e), parent=self)
            return
        self.carregar()
        self.var_busca.set("")
        self._preencher_grade(selecionar=novo)
        self._ao_selecionar()
        messagebox.showinfo("Inserido", f"Registro inserido com sucesso (código {novo}).", parent=self)

    def atualizar(self):
        if self.chave_selecionada is None:
            return
        chave = self.chave_selecionada
        try:
            valores = self._ler_formulario()
            self.repo.atualizar(chave, valores)
        except (ErroValidacao, db.ErroBanco) as e:
            messagebox.showwarning("Não foi possível salvar", str(e), parent=self)
            return
        self.carregar()
        self._preencher_grade(selecionar=chave)
        messagebox.showinfo("Atualizado", f"Registro código {chave} atualizado com sucesso.", parent=self)

    def excluir(self):
        if self.chave_selecionada is None:
            return
        chave = self.chave_selecionada
        descricao = self._get_texto(self.t.campos[0]) if self.t.campos[0].tipo != "booleano" else ""
        if not messagebox.askyesno("Confirmar exclusão",
                                   f"Excluir o registro código {chave}?\n{descricao}\n\nEsta ação não pode ser desfeita.",
                                   icon="warning", parent=self):
            return
        try:
            self.repo.excluir(chave)
        except db.ErroBanco as e:
            messagebox.showwarning("Não foi possível excluir", str(e), parent=self)
            return
        self.carregar()
        self.limpar()
        messagebox.showinfo("Excluído", f"Registro código {chave} excluído.", parent=self)


def main():
    try:
        conexao, dialeto = db.conectar()
    except db.ErroBanco as e:
        raiz = tk.Tk()
        raiz.withdraw()
        messagebox.showerror("FutureFit - erro de conexão", str(e))
        return
    app = AppCrud(db.Repositorio(conexao, TABELA_ATIVA, dialeto))
    app.mainloop()
    conexao.close()


if __name__ == "__main__":
    main()
