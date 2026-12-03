# FutureFit - Sistema de Assinatura para Academias

Trabalho Final da disciplina de **Banco de Dados II**.

O **FutureFit** é o banco de dados de um sistema de assinatura para uma rede de academias. Ele controla alunos, funcionários, planos, assinaturas, mensalidades, check-ins na catraca, avaliações físicas, fichas de treino e o patrimônio de equipamentos, com suas manutenções. O projeto inclui uma aplicação CRUD com interface gráfica em **Python**, conectada ao banco.

## Integrantes

| Nome | GitHub |
|------|--------|
| Arthur Casagrande Fernandes | [@Tutuzaoinfo](https://github.com/Tutuzaoinfo) |
| Kelvin Madeira Margotti | [@KelvinMargotti](https://github.com/KelvinMargotti) |
| Breno Alexandre | [@1rBreno](https://github.com/1rBreno) |
| Jean Charles Custódio Avelino | [@JeanAvelino](https://github.com/JeanAvelino) |

## Tecnologias

- **SGBD:** Microsoft SQL Server (scripts executados no SSMS)
- **CRUD:** Python 3.10+ com Tkinter (interface gráfica) e pyodbc (conexão)

## Modelo Físico

O banco tem **14 tabelas**, normalizadas até a 3FN, com generalização/especialização (`pessoa` → `aluno` / `funcionario`) e relação N × N resolvida por tabela associativa (`ficha_exercicio`).

![Modelo físico](docs/modelo_fisico.png)

Versão em PDF (vetorial): [docs/modelo_fisico.pdf](docs/modelo_fisico.pdf)

## Documentação

| Documento | Arquivo |
|---|---|
| Dicionário de dados (tabelas, colunas, tipos, constraints e índices) | [docs/dicionario_de_dados.xlsx](docs/dicionario_de_dados.xlsx) |
| Justificativas: normalização, desnormalização, generalização, N × N, tipos de dado, objetos e índices | [docs/justificativas.md](docs/justificativas.md) |
| Planos de execução das perguntas de negócio (`.txt` e `.sqlplan`) | [sql/consultas/planos/](sql/consultas/planos/) |

## Estrutura do repositório

```
sql/                        scripts do banco, numerados na ordem de execução
  00_executa_tudo.sql         recria o banco e roda do 01 ao 07 de uma vez (SQLCMD Mode)
  01_ddl.sql                  criação do banco e das 14 tabelas (PK, FK, CHECK, DEFAULT)
  02_fn_status_acesso.sql     function
  03_tg_manutencao_...sql     trigger
  04_sp_gerar_mensalidades.sql      stored procedure
  05_sp_taxa_cancelamento_plano.sql stored procedure
  06_indices.sql              índices nonclustered das perguntas de negócio
  07_dml_carga_dados.sql      carga de dados de teste (20+ linhas por tabela)
  08_exemplo_sp_...sql        exemplo de uso da procedure (com ROLLBACK)
  09_exemplo_trigger_...sql   exemplo de uso da trigger (com ROLLBACK)
  consultas/                perguntas de negócio (pergunta1.sql a pergunta6.sql)
    planos/                   planos de execução das perguntas (.txt e .sqlplan)
crud/                       aplicação CRUD em Python (tabela plano)
docs/                       modelo físico, dicionário de dados, justificativas e tela do CRUD
```

## Como executar

**Opção 1: um arquivo por vez (para a apresentação).** No SSMS, abra a pasta `sql/` e execute os arquivos **na ordem dos números, de 01 a 07**. Depois rode as consultas da pasta `sql/consultas/`, com **Include Actual Execution Plan** (Ctrl + M) ativado para ver o plano.

**Opção 2: tudo de uma vez.** Abra `sql/00_executa_tudo.sql`, ative **Query → SQLCMD Mode**, ajuste o caminho da pasta na linha `:setvar` e execute. O script apaga e recria o banco e roda do 01 ao 07.

Para recomeçar do zero manualmente: `USE master; DROP DATABASE futurefit;` e execute de novo a partir do 01.

## Perguntas de negócio

| # | Pergunta | Estruturas | Índice |
|---|---|---|---|
| 1 | Quais alunos estão com mensalidades vencidas, quanto devem, há quantos dias e se ainda passam na catraca? | CTE, JOIN, subconsulta, funções de janela, function | `ix_pagamento_st_dt_vencimento` |
| 2 | Qual a taxa de cancelamento de cada plano e quanto de receita foi perdida? | Stored procedure | `ix_assinatura_dt_inicio` |
| 3 | Qual a receita por mês e tipo de forma de pagamento nos últimos 12 meses, o valor líquido após taxas e a variação mensal? | CTE, JOIN, funções de janela (`SUM OVER`, `LAG`) | `ix_pagamento_st_dt_pagamento` |
| 4 | Quais equipamentos concentram o custo de manutenção dos últimos 12 meses e quanto é corretivo? | CTE, JOIN, funções de janela (curva ABC) | `ix_manutencao_dt` |
| 5 | Quais instrutores conseguiram a maior redução média de gordura dos alunos? | CTE, funções de janela, JOIN | `ix_avaliacao_aluno_dt` |
| 6 | Quais alunos ativos estão há mais de 14 dias sem treinar e quanto de receita está em risco? | Subconsulta (OUTER APPLY), JOIN, function, função de janela | `ix_checkin_aluno_st_entrada` |

## CRUD (tabela `plano`)

Aplicação desktop para inserir, consultar, alterar e excluir planos, com validação na tela e mensagens amigáveis para as constraints do banco.

![Tela do CRUD](docs/crud_tela.png)

```bash
cd crud
pip install -r requirements.txt
python app.py
```

Antes de executar, ajuste o servidor em `crud/config.py`. Mais detalhes em [crud/README.md](crud/README.md).

## Referências

- [Projeto modelo BD2 SATC](https://github.com/jlsilva01/projeto-bd2-satc)
- [Documentação do Microsoft SQL Server (Transact-SQL)](https://learn.microsoft.com/pt-br/sql/t-sql/language-reference)
- [Índices clusterizados e não clusterizados](https://learn.microsoft.com/pt-br/sql/relational-databases/indexes/clustered-and-nonclustered-indexes-described)
- [Plano de execução no SQL Server](https://learn.microsoft.com/pt-br/sql/relational-databases/performance/display-an-actual-execution-plan)
- [Documentação do pyodbc](https://github.com/mkleehammer/pyodbc/wiki)
- [Documentação do Tkinter](https://docs.python.org/3/library/tkinter.html)
