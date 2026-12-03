/*==============================================================*/
/* FutureFit - Sistema de Assinatura para Academias             */
/* Pergunta de negocio 3                                        */
/* Issue #18                                                    */
/*==============================================================*/
/* PERGUNTA: Qual foi a receita recebida em cada um dos ultimos */
/* 12 meses por tipo de forma de pagamento, quanto sobrou apos  */
/* as taxas da operadora, qual a participacao de cada tipo no   */
/* mes e como a receita total variou em relacao ao mes anterior?*/
/*                                                              */
/* Uso: o financeiro decide quais formas de pagamento incentivar*/
/* (taxas menores) e acompanha a evolucao mensal do caixa.      */
/*--------------------------------------------------------------*/
/* Estruturas: CTE + JOIN + GROUP BY +                          */
/*             funcoes de janela SUM() OVER (participacao e     */
/*             total acumulado) e LAG() (variacao mensal)       */
/* Indice:     ix_pagamento_st_dt_pagamento                     */
/*               (st_pagamento, dt_pagamento)                   */
/*               INCLUDE (cd_forma_pagamento, vl_pago)          */
/*               -> igualdade em st_pagamento = 'G' e intervalo */
/*                  em dt_pagamento = Index Seek, sem Key Lookup*/
/*                                                              */
/* Plano de execucao: Ctrl + M no SSMS antes de executar.       */
/*==============================================================*/
USE futurefit;
GO
SET STATISTICS IO ON;
GO

DECLARE @dt_fim    DATE = CAST(GETDATE() AS DATE);
DECLARE @dt_inicio DATE = DATEADD(MONTH, -12, DATEFROMPARTS(YEAR(@dt_fim), MONTH(@dt_fim), 1));

-- 1) Receita recebida por mes e tipo de forma de pagamento
WITH receita_mes_tipo AS (
    SELECT DATEFROMPARTS(YEAR(p.dt_pagamento), MONTH(p.dt_pagamento), 1) AS dt_mes,
           fp.tp_forma_pagamento,
           COUNT(*)                                                      AS qt_pagamentos,
           SUM(p.vl_pago)                                                AS vl_recebido,
           SUM(p.vl_pago * (1 - fp.pc_taxa / 100.0))                     AS vl_liquido
      FROM dbo.pagamento p
     INNER JOIN dbo.forma_pagamento fp ON fp.cd_forma_pagamento = p.cd_forma_pagamento
     WHERE p.st_pagamento = 'G'
       AND p.dt_pagamento >= @dt_inicio
       AND p.dt_pagamento <  DATEFROMPARTS(YEAR(@dt_fim), MONTH(@dt_fim), 1)  -- apenas meses fechados
     GROUP BY DATEFROMPARTS(YEAR(p.dt_pagamento), MONTH(p.dt_pagamento), 1),
              fp.tp_forma_pagamento
),
-- 2) Total de cada mes (todos os tipos juntos)
receita_mes AS (
    SELECT dt_mes,
           SUM(vl_recebido) AS vl_recebido_mes
      FROM receita_mes_tipo
     GROUP BY dt_mes
),
-- 3) Variacao em relacao ao mes anterior (LAG)
variacao_mes AS (
    SELECT dt_mes,
           vl_recebido_mes,
           LAG(vl_recebido_mes) OVER (ORDER BY dt_mes) AS vl_mes_anterior
      FROM receita_mes
)
SELECT FORMAT(r.dt_mes, 'yyyy-MM')                                         AS ds_mes,
       CASE r.tp_forma_pagamento
            WHEN 'C' THEN 'Credito'
            WHEN 'D' THEN 'Debito'
            WHEN 'P' THEN 'Pix'
            WHEN 'B' THEN 'Boleto'
            WHEN 'W' THEN 'Carteira digital'
            WHEN 'A' THEN 'Debito automatico'
            WHEN 'E' THEN 'Dinheiro'
       END                                                                 AS ds_tipo_pagamento,
       r.qt_pagamentos,
       r.vl_recebido,
       CAST(r.vl_liquido AS DECIMAL(10,2))                                 AS vl_liquido,
       CAST(100.0 * r.vl_recebido
            / SUM(r.vl_recebido) OVER (PARTITION BY r.dt_mes) AS DECIMAL(5,2)) AS pc_do_mes,
       v.vl_recebido_mes,
       CAST(100.0 * (v.vl_recebido_mes - v.vl_mes_anterior)
            / NULLIF(v.vl_mes_anterior, 0) AS DECIMAL(6,2))                AS pc_variacao_mes_anterior,
       SUM(r.vl_recebido) OVER (PARTITION BY r.tp_forma_pagamento
                                ORDER BY r.dt_mes
                                ROWS UNBOUNDED PRECEDING)                  AS vl_acumulado_tipo
  FROM receita_mes_tipo r
 INNER JOIN variacao_mes v ON v.dt_mes = r.dt_mes
 ORDER BY r.dt_mes, r.vl_recebido DESC;
GO
