/*==============================================================*/
/* FutureFit - Sistema de Assinatura para Academias             */
/* Pergunta de negocio 4                                        */
/* Issue #18                                                    */
/*==============================================================*/
/* PERGUNTA: Quais equipamentos concentraram o custo de         */
/* manutencao nos ultimos 12 meses, quanto desse custo foi      */
/* corretivo (quebras) e quanto o custo representa do valor     */
/* pago na aquisicao do equipamento?                            */
/*                                                              */
/* Uso: a gerencia decide quais equipamentos substituir (custo  */
/* de manutencao alto frente ao valor de compra) e onde investir*/
/* em manutencao preventiva. Curva ABC: os equipamentos que     */
/* somam os primeiros 80% do custo sao os criticos.             */
/*--------------------------------------------------------------*/
/* Estruturas: CTE + JOIN + GROUP BY + agregacao condicional    */
/*             (CASE) + funcoes de janela RANK(), SUM() OVER    */
/*             (participacao e percentual acumulado)            */
/* Indice:     ix_manutencao_dt (dt_manutencao)                 */
/*               INCLUDE (cd_equipamento, tp_manutencao,        */
/*                        vl_custo)                             */
/*               -> intervalo em dt_manutencao = Index Seek que */
/*                  ja traz todas as colunas lidas da tabela    */
/*                                                              */
/* Plano de execucao: Ctrl + M no SSMS antes de executar.       */
/*==============================================================*/
USE futurefit;
GO
SET STATISTICS IO ON;
GO

DECLARE @dt_fim    DATE = CAST(GETDATE() AS DATE);
DECLARE @dt_inicio DATE = DATEADD(MONTH, -12, @dt_fim);

-- 1) Custo de manutencao de cada equipamento no periodo
WITH custo_equipamento AS (
    SELECT m.cd_equipamento,
           COUNT(*)                                                       AS qt_manutencoes,
           SUM(CASE WHEN m.tp_manutencao = 'C' THEN 1 ELSE 0 END)         AS qt_corretivas,
           SUM(m.vl_custo)                                                AS vl_custo_total,
           SUM(CASE WHEN m.tp_manutencao = 'C' THEN m.vl_custo ELSE 0 END) AS vl_custo_corretivo
      FROM dbo.manutencao_equipamento m
     WHERE m.dt_manutencao >= @dt_inicio
       AND m.dt_manutencao <= @dt_fim
     GROUP BY m.cd_equipamento
)
SELECT RANK() OVER (ORDER BY ce.vl_custo_total DESC)                      AS nr_ranking,
       e.nm_equipamento,
       e.cd_patrimonio,
       ce.qt_manutencoes,
       ce.qt_corretivas,
       ce.vl_custo_total,
       CAST(100.0 * ce.vl_custo_corretivo
            / NULLIF(ce.vl_custo_total, 0) AS DECIMAL(5,2))               AS pc_custo_corretivo,
       CAST(100.0 * ce.vl_custo_total
            / SUM(ce.vl_custo_total) OVER () AS DECIMAL(5,2))             AS pc_do_custo_total,
       CAST(100.0 * SUM(ce.vl_custo_total) OVER (ORDER BY ce.vl_custo_total DESC, ce.cd_equipamento
                                                 ROWS UNBOUNDED PRECEDING)
            / SUM(ce.vl_custo_total) OVER () AS DECIMAL(5,2))             AS pc_acumulado,
       e.vl_aquisicao,
       CAST(100.0 * ce.vl_custo_total
            / NULLIF(e.vl_aquisicao, 0) AS DECIMAL(6,2))                  AS pc_custo_sobre_aquisicao
  FROM custo_equipamento ce
 INNER JOIN dbo.equipamento e ON e.cd_equipamento = ce.cd_equipamento
 ORDER BY nr_ranking, e.nm_equipamento;
GO
