/*==============================================================*/
/* FutureFit - Pergunta de negocio 4                            */
/* Issue #18                                                    */
/*==============================================================*/
/* PERGUNTA: Quais equipamentos tiveram custo de manutencao     */
/* acima da media dos equipamentos nos ultimos 12 meses, e      */
/* quanto isso representa do valor de compra? (candidatos a     */
/* substituicao)                                                */
/*--------------------------------------------------------------*/
/* Estruturas: SUBCONSULTA (no HAVING, sobre tabela derivada)   */
/*             + JOIN + agregacao                               */
/* Indice:     ix_manutencao_dt (dt_manutencao)                 */
/*               -> Index Seek no intervalo de datas            */
/*                                                              */
/* Plano de execucao: Ctrl + M no SSMS antes de executar.       */
/*==============================================================*/
USE futurefit;
GO
SET STATISTICS IO ON;
GO

DECLARE @dt_inicio DATE = DATEADD(MONTH, -12, CAST(GETDATE() AS DATE));

SELECT e.cd_patrimonio,
       e.nm_equipamento,
       COUNT(*)                                               AS qt_manutencoes,
       SUM(CASE WHEN m.tp_manutencao = 'C' THEN 1 ELSE 0 END) AS qt_corretivas,
       SUM(m.vl_custo)                                        AS vl_custo_total,
       e.vl_aquisicao,
       CAST(100.0 * SUM(m.vl_custo) / NULLIF(e.vl_aquisicao, 0) AS DECIMAL(5,1)) AS pc_do_valor_compra
  FROM dbo.manutencao_equipamento m
 INNER JOIN dbo.equipamento e ON e.cd_equipamento = m.cd_equipamento
 WHERE m.dt_manutencao >= @dt_inicio
 GROUP BY e.cd_equipamento, e.cd_patrimonio, e.nm_equipamento, e.vl_aquisicao
HAVING SUM(m.vl_custo) > (
        SELECT AVG(t.vl_total)
          FROM (SELECT SUM(m2.vl_custo) AS vl_total
                  FROM dbo.manutencao_equipamento m2
                 WHERE m2.dt_manutencao >= @dt_inicio
                 GROUP BY m2.cd_equipamento) t
       )
 ORDER BY vl_custo_total DESC;
GO
