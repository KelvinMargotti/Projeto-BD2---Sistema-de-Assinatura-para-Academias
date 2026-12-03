/*==============================================================*/
/* FutureFit - Sistema de Assinatura para Academias             */
/* Pergunta de negocio 1                                        */
/* Issue #17                                                    */
/*==============================================================*/
/* Quais alunos estao com mensalidades vencidas e nao pagas,    */
/* quanto cada um deve, ha quantos dias, qual a fatia de cada   */
/* um no total em aberto, quando pagou pela ultima vez e se     */
/* ainda consegue entrar na academia?                           */
/*                                                              */
/* Uso: a recepcao liga primeiro para quem deve mais e esta     */
/* bloqueado na catraca.                                        */
/*                                                              */
/* Recursos: CTE, JOIN, subconsulta correlacionada,             */
/*            funcoes de janela (SUM OVER, RANK),               */
/*            funcao fn_status_acesso                           */
/* Indices:  ix_pagamento_st_dt_vencimento                      */
/*            chaves (st_pagamento, dt_vencimento)              */
/*            INCLUDE (cd_assinatura, vl_cobrado)               */
/*            ix_assinatura_aluno_st (dentro da funcao)         */
/*            chaves (cd_aluno, st_assinatura)                  */
/*==============================================================*/

USE futurefit;
GO

DECLARE @dt_hoje DATE = CAST(GETDATE() AS DATE);

-- 1) Parcelas pendentes ja vencidas, somadas por aluno
WITH parcelas_vencidas AS (
    SELECT a.cd_aluno,
           COUNT(*)             AS qt_parcelas_vencidas,
           SUM(p.vl_cobrado)    AS vl_em_aberto,
           MIN(p.dt_vencimento) AS dt_vencimento_mais_antigo
      FROM pagamento p
      JOIN assinatura a ON a.cd_assinatura = p.cd_assinatura
     WHERE p.st_pagamento = 'P'
       AND p.dt_vencimento < @dt_hoje
     GROUP BY a.cd_aluno
)
SELECT RANK() OVER (ORDER BY pv.vl_em_aberto DESC)                 AS nr_prioridade,
       pe.nm_pessoa                                                AS nm_aluno,
       pe.nr_telefone,
       pv.qt_parcelas_vencidas,
       pv.vl_em_aberto,
       CAST(100.0 * pv.vl_em_aberto
            / SUM(pv.vl_em_aberto) OVER () AS DECIMAL(5,2))       AS pc_do_total_em_aberto,
       pv.dt_vencimento_mais_antigo,
       DATEDIFF(DAY, pv.dt_vencimento_mais_antigo, @dt_hoje)       AS qt_dias_atraso,
       -- 2) Ultimo pagamento feito pelo aluno (subconsulta correlacionada)
       (SELECT MAX(p2.dt_pagamento)
          FROM pagamento p2
          JOIN assinatura a2 ON a2.cd_assinatura = p2.cd_assinatura
         WHERE a2.cd_aluno = pv.cd_aluno
           AND p2.st_pagamento = 'G')                              AS dt_ultimo_pagamento,
       -- 3) Situacao na catraca hoje, tolerancia de 5 dias
       CASE dbo.fn_status_acesso(pv.cd_aluno, @dt_hoje, 5)
            WHEN 'I' THEN 'Bloqueado por inadimplencia'
            WHEN 'L' THEN 'Liberado (dentro da tolerancia)'
            ELSE 'Sem plano vigente'
       END                                                         AS ds_situacao_acesso
  FROM parcelas_vencidas pv
  JOIN pessoa pe ON pe.cd_pessoa = pv.cd_aluno
 ORDER BY nr_prioridade, qt_dias_atraso DESC;
GO
