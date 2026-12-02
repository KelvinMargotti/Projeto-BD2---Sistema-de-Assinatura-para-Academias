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
| Planos de execução das perguntas de negócio | [planos_execucao/](planos_execucao/) |

## Estrutura do repositório

```
scripts/01_ddl.sql                      criação do banco e das 14 tabelas (PK, FK, CHECK, DEFAULT)
ddl/funcoes/                            fn_status_acesso
ddl/gatilhos/                           tg_manutencao_atualiza_equipamento
ddl/procedimentos-armazenados/          sp_gerar_mensalidades, sp_taxa_cancelamento_plano
ddl/indices/indices_perguntas.sql       índices nonclustered das perguntas de negócio
dml/popula_tabelas_dados_teste.sql      carga de dados de teste (20+ linhas por tabela)
dml/*.sql                               exemplos de uso da procedure e da trigger
consultas/pergunta1.sql ... 6.sql       perguntas de negócio
crud/                                   aplicação CRUD em Python (tabela plano)
docs/                                   modelo físico, dicionário de dados e justificativas
planos_execucao/                        prints dos planos de execução
```

## Como executar

No SSMS, execute nesta ordem:

1. `scripts/01_ddl.sql`
2. `ddl/funcoes/fn_status_acesso.sql`
3. `ddl/gatilhos/tg_manutencao_atualiza_equipamento.sql`
4. `ddl/procedimentos-armazenados/sp_gerar_mensalidades.sql` e `sp_taxa_cancelamento_plano.sql`
5. `ddl/indices/indices_perguntas.sql`
6. `dml/popula_tabelas_dados_teste.sql`
7. `consultas/pergunta1.sql` a `pergunta6.sql`. Ative **Include Actual Execution Plan** (Ctrl + M) para ver o plano.

Para recomeçar do zero: `USE master; DROP DATABASE futurefit;` e execute tudo novamente.

## Perguntas de negócio

| # | Pergunta | Estruturas | Índice |
|---|---|---|---|
| 1 | Quais alunos estão bloqueados por inadimplência, quanto devem e há quantos dias? | CTE, JOIN, function | `ix_pagamento_st_dt_vencimento` |
| 2 | Qual a taxa de cancelamento de cada plano e quanto de receita foi perdida? | Stored procedure | `ix_assinatura_dt_inicio` |
| 3 | Qual a receita líquida mês a mês em 2026, o acumulado no ano e a variação mensal? | CTE, JOIN, funções de janela | `ix_pagamento_st_dt_pagamento` |
| 4 | Quais equipamentos custaram mais em manutenção que a média nos últimos 12 meses? | Subconsulta, JOIN | `ix_manutencao_dt` |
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
