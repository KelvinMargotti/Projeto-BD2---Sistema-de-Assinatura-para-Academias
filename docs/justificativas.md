# FutureFit - Justificativas do projeto

Este documento justifica as decisões de modelagem e os objetos de banco do FutureFit (SQL Server). Os scripts estão na pasta `sql/`.

## 1. Normalização (3FN)

Todas as 14 tabelas estão na terceira forma normal:

- **1FN:** todas as colunas guardam valores atômicos. Telefone, e-mail e CPF ficam em colunas próprias. Não há listas dentro de uma coluna: os exercícios de uma ficha ficam em `ficha_exercicio`, uma linha por exercício.
- **2FN:** em tabelas com chave composta (`ficha_exercicio`) todo atributo depende da chave inteira. Série, repetição, carga e descanso dependem do par (ficha, exercício), e não só de um dos dois.
- **3FN:** nenhum atributo depende de outro atributo que não seja chave. Dados de pessoa ficam em `pessoa`, dados do plano em `plano`, dados da forma de pagamento em `forma_pagamento`. As demais tabelas apontam para eles por chave estrangeira.

### Desnormalizações controladas

Duas colunas repetem informação de propósito:

| Coluna | Motivo | Como é mantida |
|---|---|---|
| `assinatura.vl_mensal_contratado` | Guarda o preço do plano na data da contratação. Se o preço de `plano.vl_mensal` mudar depois, o contrato do aluno continua com o valor combinado e o histórico financeiro não muda. | Preenchida na criação da assinatura |
| `equipamento.dt_ultima_manutencao` | Evita varrer `manutencao_equipamento` toda vez que a recepção ou o técnico consulta a situação de um equipamento. | Trigger `tg_manutencao_atualiza_equipamento` |

O atraso de uma mensalidade **não** é armazenado: é calculado (pagamento pendente com vencimento passado), para nunca ficar desatualizado.

## 2. Generalização e especialização: pessoa, aluno e funcionario

Aluno e funcionário têm dados em comum (nome, CPF, e-mail, telefone, nascimento, data de cadastro) e dados próprios (matrícula do aluno; cargo, CREF e salário do funcionário). Por isso `pessoa` é a generalização e `aluno` e `funcionario` são as especializações.

- A chave primária de `aluno` e de `funcionario` é também chave estrangeira para `pessoa` (`cd_aluno` e `cd_funcionario` = `cd_pessoa`). Isso garante a relação 1 para 0..1 e impede dados de pessoa duplicados.
- O CPF fica uma única vez em `pessoa` (com `UNIQUE`), mesmo que a pessoa seja aluno e funcionário ao mesmo tempo.
- Cada especialização carrega só as colunas que fazem sentido para ela, sem colunas `NULL` de outro papel.

## 3. Relação N x N: ficha_treino e exercicio

Uma ficha de treino tem vários exercícios e um exercício aparece em várias fichas. A relação é resolvida pela tabela associativa `ficha_exercicio`:

- Chave primária composta (`cd_ficha`, `cd_exercicio`): o mesmo exercício não se repete na mesma ficha.
- Duas chaves estrangeiras, uma para cada lado.
- Atributos da própria relação: ordem, séries, repetições, carga e descanso. Eles não pertencem nem à ficha nem ao exercício, e sim ao par.

## 4. Tipos de dado

| Escolha | Onde | Justificativa |
|---|---|---|
| `TINYINT`, `SMALLINT` em chaves | `plano`, `forma_pagamento`, `equipamento`, `exercicio` | Tabelas de poucos registros: a chave menor economiza espaço também nas chaves estrangeiras e nos índices |
| `INT IDENTITY` | `pessoa`, `assinatura`, `pagamento`, `checkin` | Tabelas que crescem sem limite definido |
| `DECIMAL(p,s)` | valores em reais, percentuais, peso e carga | Exato; `FLOAT` acumula erro de arredondamento e não serve para dinheiro |
| `DATE` | nascimento, vencimento, pagamento, manutenção | Só a data importa |
| `DATETIME2(0)` | `checkin.dt_entrada` e `dt_saida` | Precisa de data e hora, sem frações de segundo |
| `CHAR(n)` | CPF (11), códigos de status (1) | Tamanho fixo |
| `VARCHAR(n)` | nomes, e-mail, descrições | Tamanho variável |
| `BIT` | situação ativo/inativo (`st_aluno`, `st_plano` etc.) | Dois estados apenas |

## 5. As quatro constraints

O DDL define **14 PRIMARY KEY**, **16 FOREIGN KEY**, **40 CHECK** e **25 DEFAULT**, além de constraints `UNIQUE` para chaves alternativas.

- **PRIMARY KEY:** identifica cada linha. Cria o índice clustered de cada tabela.
- **FOREIGN KEY:** garante a integridade referencial (não existe pagamento sem assinatura, nem assinatura sem aluno e plano).
- **CHECK:** regras de negócio no próprio banco, valendo para qualquer aplicação. Exemplos: `ck_plano_duracao` (duração de 1, 3, 6 ou 12 meses), `ck_assinatura_periodo` (fim depois do início), `ck_assinatura_cancelamento` (assinatura cancelada exige data de cancelamento), `ck_pagamento_quitado` (pagamento quitado exige data, valor e forma de pagamento), `ck_funcionario_cref` (instrutor precisa de CREF), `ck_pessoa_cpf` (CPF só com dígitos).
- **DEFAULT:** valores padrão coerentes: data atual no cadastro, matrícula e check-in, situação inicial (`'A'` para assinatura, `'P'` para pagamento, `'D'` para equipamento), dia de vencimento 10, três séries de 12 repetições na ficha.

## 6. Function: fn_status_acesso (`sql/02_fn_status_acesso.sql`)

Recebe aluno, data de referência e dias de tolerância e devolve `L` (liberado), `I` (bloqueado por inadimplência) ou `V` (sem plano vigente). São os mesmos códigos de `checkin.st_acesso`.

**Por que função:** a regra de liberação é usada em vários lugares (catraca, recepção, perguntas 1 e 6). Uma função escalar deixa a regra em um único ponto e pode ser chamada dentro de `SELECT` e `WHERE`. Ela só lê dados e devolve um valor, que é exatamente o papel de uma função.

## 7. Trigger: tg_manutencao_atualiza_equipamento (`sql/03_tg_manutencao_atualiza_equipamento.sql`)

Dispara `AFTER INSERT, UPDATE, DELETE` em `manutencao_equipamento`. Recalcula `equipamento.dt_ultima_manutencao` como a data da última manutenção concluída. Também muda `st_equipamento` para `M` enquanto houver manutenção em andamento e volta para `D` quando não houver mais. Equipamento desativado (`X`) não é alterado.

**Por que trigger:** `dt_ultima_manutencao` é uma desnormalização controlada e precisa estar sempre correta, não importa se a alteração veio do sistema, de um script ou do SSMS. A trigger faz isso sem depender de a aplicação lembrar de atualizar.

## 8. Stored procedures

### sp_gerar_mensalidades (`sql/04_sp_gerar_mensalidades.sql`)

Gera as parcelas (`pagamento` com status `P`) de uma assinatura, ou de todas quando `@cd_assinatura` é NULL. A parcela 1 vence em `dt_inicio` e as demais no `nr_dia_vencimento` dos meses seguintes. A taxa de matrícula entra só na primeira assinatura do aluno. Parcelas que já existem são puladas, então pode ser executada de novo sem duplicar. Devolve a quantidade de parcelas geradas.

**Por que procedure:** é uma rotina de escrita com vários passos e validações, executada em transação. Função não pode fazer `INSERT`; a procedure pode, e mantém o plano de execução em cache.

### sp_taxa_cancelamento_plano (`sql/05_sp_taxa_cancelamento_plano.sql`)

Recebe um período de início das assinaturas e devolve, por plano: total de assinaturas, canceladas, finalizadas e vigentes, taxa de cancelamento, participação no total de cancelamentos, receita mensal perdida e ranking. Usa CTE, JOIN, `SUM() OVER ()` e `DENSE_RANK()`.

**Por que procedure:** é um relatório gerencial parametrizado por período, executado com frequência. A procedure valida os parâmetros e mantém a regra de cálculo em um só lugar. É a base da pergunta 2.

## 9. Índices (`sql/06_indices.sql`)

Os índices clustered são as chaves primárias. Os índices abaixo são nonclustered e de cobertura: as colunas lidas pela consulta estão no `INCLUDE`, então o plano não precisa de Key Lookup. Em todos os planos (pasta `sql/consultas/planos/`) o operador é Index Seek.

| Índice | Tabela | Chaves | INCLUDE | Justificativa |
|---|---|---|---|---|
| `ix_pagamento_st_dt_vencimento` | pagamento | st_pagamento, dt_vencimento | cd_assinatura, vl_cobrado | Pergunta 1: igualdade em `st_pagamento = 'P'` e intervalo em `dt_vencimento` |
| `ix_assinatura_aluno_st` | assinatura | cd_aluno, st_assinatura | cd_plano, dt_inicio, dt_fim, dt_cancelamento | `fn_status_acesso` (perguntas 1 e 6): a FK `cd_aluno` não tem índice no DDL |
| `ix_assinatura_dt_inicio` | assinatura | dt_inicio | cd_plano, st_assinatura, vl_mensal_contratado | Pergunta 2: filtro por intervalo de `dt_inicio` |
| `ix_pagamento_st_dt_pagamento` | pagamento | st_pagamento, dt_pagamento | cd_forma_pagamento, vl_pago | Pergunta 3: `st_pagamento = 'G'` e intervalo de `dt_pagamento` |
| `ix_manutencao_dt` | manutencao_equipamento | dt_manutencao | cd_equipamento, tp_manutencao, vl_custo | Pergunta 4: intervalo de `dt_manutencao` nos últimos 12 meses |
| `ix_avaliacao_aluno_dt` | avaliacao_fisica | cd_aluno, dt_avaliacao | cd_funcionario, pc_gordura | Pergunta 5: entrega as linhas já ordenadas para as funções de janela, sem operador Sort |
| `ix_checkin_aluno_st_entrada` | checkin | cd_aluno, st_acesso, dt_entrada | | Pergunta 6: o `MAX(dt_entrada)` por aluno lê só a última linha do índice |

Regra usada para a ordem das chaves: colunas com filtro de igualdade primeiro, coluna com intervalo ou ordenação depois.

## 10. Perguntas de negócio (`sql/consultas/`)

| # | Pergunta | Estruturas | Índice |
|---|---|---|---|
| 1 | Quais alunos estão com mensalidades vencidas, quanto devem, há quantos dias, qual a fatia de cada um no total em aberto e se ainda passam na catraca? | CTE, JOIN, subconsulta correlacionada, `RANK`, `SUM OVER`, function | `ix_pagamento_st_dt_vencimento`, `ix_assinatura_aluno_st` |
| 2 | Quais planos têm a maior taxa de cancelamento e quanto de receita mensal foi perdida? | Stored procedure (CTE, `SUM OVER`, `DENSE_RANK`) | `ix_assinatura_dt_inicio` |
| 3 | Qual a receita recebida por mês e tipo de forma de pagamento nos últimos 12 meses, quanto sobra após as taxas e como o total varia em relação ao mês anterior? | CTE, JOIN, `SUM OVER`, `LAG` | `ix_pagamento_st_dt_pagamento` |
| 4 | Quais equipamentos concentram o custo de manutenção dos últimos 12 meses, quanto é corretivo e quanto representa do valor de aquisição? | CTE, JOIN, `CASE`, `RANK`, `SUM OVER` (curva ABC) | `ix_manutencao_dt` |
| 5 | Quais instrutores conseguiram a maior redução média de gordura dos alunos? | CTE, `FIRST_VALUE`, `ROW_NUMBER`, JOIN | `ix_avaliacao_aluno_dt` |
| 6 | Quais alunos ativos estão há mais de 14 dias sem treinar e quanto de receita mensal está em risco? | `OUTER APPLY`, JOIN, function, `SUM OVER` | `ix_checkin_aluno_st_entrada` |

Os planos de execução das perguntas 1 a 4 estão em `sql/consultas/planos/` (`.txt` com a árvore de operadores e `.sqlplan` que abre no SSMS).

## 11. Carga de dados (`sql/07_dml_carga_dados.sql`)

Dados de teste fictícios, com pelo menos 20 linhas por tabela, para que as consultas e os planos tenham volume. Os scripts `08` e `09` demonstram a procedure e a trigger e terminam em `ROLLBACK`, então não alteram os dados.
