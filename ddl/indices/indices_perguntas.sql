/*==============================================================*/
/* FutureFit - Sistema de Assinatura para Academias             */
/* Indices nonclustered das perguntas de negocio                */
/* Issue #16                                                    */
/*==============================================================*/
/* Os indices clustered sao as PKs criadas no script DDL.       */
/* Cada indice abaixo cobre (INCLUDE) as colunas lidas pela     */
/* consulta, evitando Key Lookup no indice clustered.           */
/*==============================================================*/

USE futurefit;
GO

/*==============================================================*/
/* Pergunta 1 - inadimplencia                                   */
/* Filtro: st_pagamento = 'P' e dt_vencimento < hoje            */
/* Igualdade na 1a chave e intervalo na 2a = Index Seek         */
/*==============================================================*/
DROP INDEX IF EXISTS ix_pagamento_st_dt_vencimento ON pagamento;
CREATE NONCLUSTERED INDEX ix_pagamento_st_dt_vencimento
    ON pagamento (st_pagamento, dt_vencimento)
    INCLUDE (cd_assinatura, vl_cobrado);
GO

/*==============================================================*/
/* Pergunta 1 (dentro de fn_status_acesso)                      */
/* Busca as assinaturas de um aluno pelo cd_aluno (FK sem       */
/* indice no DDL)                                               */
/*==============================================================*/
DROP INDEX IF EXISTS ix_assinatura_aluno_st ON assinatura;
CREATE NONCLUSTERED INDEX ix_assinatura_aluno_st
    ON assinatura (cd_aluno, st_assinatura)
    INCLUDE (cd_plano, dt_inicio, dt_fim, dt_cancelamento);
GO

/*==============================================================*/
/* Pergunta 2 (sp_taxa_cancelamento_plano) - cancelamentos      */
/* Filtro: intervalo de dt_inicio da assinatura                 */
/*==============================================================*/
DROP INDEX IF EXISTS ix_assinatura_dt_inicio ON assinatura;
CREATE NONCLUSTERED INDEX ix_assinatura_dt_inicio
    ON assinatura (dt_inicio)
    INCLUDE (cd_plano, st_assinatura, vl_mensal_contratado);
GO

/*==============================================================*/
/* Pergunta 3 - receita mensal recebida                         */
/* Filtro: st_pagamento = 'G' e intervalo de dt_pagamento       */
/* INCLUDE cobre o JOIN com forma_pagamento e o valor pago      */
/*==============================================================*/
DROP INDEX IF EXISTS ix_pagamento_st_dt_pagamento ON pagamento;
CREATE NONCLUSTERED INDEX ix_pagamento_st_dt_pagamento
    ON pagamento (st_pagamento, dt_pagamento)
    INCLUDE (cd_forma_pagamento, vl_pago);
GO

/*==============================================================*/
/* Pergunta 4 - custo de manutencao dos ultimos 12 meses        */
/* Filtro: intervalo de dt_manutencao                           */
/*==============================================================*/
DROP INDEX IF EXISTS ix_manutencao_dt ON manutencao_equipamento;
CREATE NONCLUSTERED INDEX ix_manutencao_dt
    ON manutencao_equipamento (dt_manutencao)
    INCLUDE (cd_equipamento, tp_manutencao, vl_custo);
GO

/*==============================================================*/
/* Pergunta 5 - evolucao das avaliacoes fisicas                 */
/* A chave (cd_aluno, dt_avaliacao) ja entrega as linhas na     */
/* ordem do PARTITION BY / ORDER BY das funcoes de janela,      */
/* eliminando o operador Sort do plano                          */
/*==============================================================*/
DROP INDEX IF EXISTS ix_avaliacao_aluno_dt ON avaliacao_fisica;
CREATE NONCLUSTERED INDEX ix_avaliacao_aluno_dt
    ON avaliacao_fisica (cd_aluno, dt_avaliacao)
    INCLUDE (cd_funcionario, pc_gordura);
GO

/*==============================================================*/
/* Pergunta 6 - ultimo treino de cada aluno                     */
/* Filtro: cd_aluno = (aluno da assinatura) e st_acesso = 'L';  */
/* com dt_entrada na chave, o MAX(dt_entrada) le so a ultima    */
/* linha de cada aluno no indice (Index Seek + Top)             */
/*==============================================================*/
DROP INDEX IF EXISTS ix_checkin_aluno_st_entrada ON checkin;
CREATE NONCLUSTERED INDEX ix_checkin_aluno_st_entrada
    ON checkin (cd_aluno, st_acesso, dt_entrada);
GO
