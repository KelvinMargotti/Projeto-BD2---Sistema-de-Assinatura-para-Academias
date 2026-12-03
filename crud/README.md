# FutureFit: CRUD (Python + Tkinter)

Aplicação desktop com tela gráfica para cadastrar, consultar, alterar e excluir registros no banco `futurefit` (SQL Server).

## Requisitos

- **Python 3.10 ou superior**. O Tkinter já vem junto no instalador do Windows.
- **Driver ODBC do SQL Server**. Normalmente já vem com o SSMS. Se a aplicação avisar que não encontrou o driver, instale o *ODBC Driver 18 for SQL Server* da Microsoft.
- **Banco `futurefit` criado**, com os scripts da pasta `/scripts` já executados.

## Como executar

```bash
cd crud
pip install -r requirements.txt
python app.py
```

Antes da primeira execução, abra o `config.py` e ajuste o `SERVIDOR`. É o mesmo nome que aparece no campo *Server name* da tela de login do SSMS:
- SQL Server Express: `localhost\SQLEXPRESS`
- Instância padrão (Developer): `localhost`

## Arquivos

| Arquivo | O que faz |
|---|---|
| `app.py` | A tela: formulário, botões, grade de registros e busca |
| `db.py` | Conexão e os comandos SELECT, INSERT, UPDATE e DELETE, todos parametrizados (sem risco de SQL Injection) |
| `tabelas.py` | Define quais campos aparecem na tela, de que tipo são e quais as regras de validação |
| `config.py` | Servidor, banco e forma de autenticação |

## Funcionamento

- **Inserir:** clique em **Novo**, preencha os campos e clique em **Inserir**.
- **Atualizar:** clique numa linha da grade. O formulário é preenchido; altere os campos e clique em **Salvar alterações**.
- **Excluir:** selecione uma linha e clique em **Excluir**. A tela pede confirmação antes de apagar.
- **Buscar:** filtra a grade enquanto você digita.
- **Validação em duas camadas:**
  1. A própria tela confere campos obrigatórios, números, datas e tamanho do texto.
  2. O banco aplica as constraints (CHECK, UNIQUE, FK). Se ele recusar algo, a tela mostra uma mensagem amigável. Exemplo: tentar excluir um plano que já tem assinaturas é bloqueado pela FK `fk_assinatura_plano`, e a mensagem sugere inativar o plano.

## Roteiro para a demonstração ao professor

1. **Insert:** cadastre o plano "Black Família Anual", R$ 249,90, 12 meses.
2. **Update:** selecione o plano na grade, mude o valor para 229,90 e salve.
3. **Delete:** exclua o plano que você acabou de criar.
4. **Bônus:** tente excluir o "Mensal Basico". A FK bloqueia, porque ele tem assinaturas. Mostre também no SSMS: `SELECT * FROM plano;`.

## Trocar a tabela do CRUD

A tela é montada automaticamente a partir de `tabelas.py`:

1. Se a tabela escolhida for **equipamento**, ela já está definida. Basta trocar a última linha para `TABELA_ATIVA = EQUIPAMENTO`.
2. Para outra tabela, copie o bloco `PLANO = Tabela(...)` e troque o nome da tabela, a chave e os campos (tipos disponíveis: `texto`, `texto_longo`, `inteiro`, `decimal`, `data`, `opcoes`, `booleano`). Depois aponte o `TABELA_ATIVA` para o novo bloco.

Tabelas que gravam em duas tabelas ao mesmo tempo, como **aluno**, que também grava em **pessoa**, precisam de um pequeno ajuste no `db.py`.
