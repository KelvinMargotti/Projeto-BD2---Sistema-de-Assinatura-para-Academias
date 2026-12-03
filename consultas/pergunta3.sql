/*==============================================================*/
/* FutureFit - Pergunta de negocio 3                            */
/* Issue #18                                                    */
/*==============================================================*/
/* PERGUNTA: Qual foi a receita liquida recebida mes a mes em   */
/* 2026 (ja descontadas as taxas das formas de pagamento),      */
/* quanto ja acumulou no ano e quanto variou em relacao ao mes  */
/* anterior?                                                    */
/*--------------------------------------------------------------*/
/* Estruturas: CTE + JOIN + funcoes de janela                   */
/*             SUM() OVER (acumulado) e LAG (mes anterior)      */
/* Indice:     ix_pagamento_st_dt_pagamento                     */
/*               (st_pagamento, dt_pagamento) -> Index Seek     */
/*                                                              */
/* Plano de execucao: Ctrl + M no SSMS antes de executar.       */
/*==============================================================*/
USE futurefit;
GO
SET STATISTICS IO ON;
GO

DECLARE @dt_inicio DATE = '2026-01-01',
        @dt_fim    DATE = '2027-01-01';   -- exclusivo

WITH recebido_mes AS (
    SELECT DATEFROMPARTS(YEAR(p.dt_pagamento), MONTH(p.dt_pagamento), 1) AS dt_mes,
           COUNT(*)                                AS qt_pagamentos,
           SUM(p.vl_pago)                          AS vl_bruto,
           SUM(p.vl_pago * fp.pc_taxa / 100)       AS vl_taxas
      FROM dbo.pagamento p
     INNER JOIN dbo.forma_pagamento fp ON fp.cd_forma_pagamento = p.cd_forma_pagamento
     WHERE p.st_pagamento = 'G'
       AND p.dt_pagamento >= @dt_inicio
       AND p.dt_pagamento <  @dt_fim
     GROUP BY DATEFROMPARTS(YEAR(p.dt_pagamento), MONTH(p.dt_pagamento), 1)
),
liquido_mes AS (
    SELECT dt_mes,
           qt_pagamentos,
           vl_bruto,
           CAST(vl_taxas AS DECIMAL(10,2))            AS vl_taxas,
           CAST(vl_bruto - vl_taxas AS DECIMAL(10,2)) AS vl_liquido
      FROM recebido_mes
)
SELECT FORMAT(dt_mes, 'MM/yyyy')                                     AS mes,
       qt_pagamentos,
       vl_bruto,
       vl_taxas,
       vl_liquido,
       SUM(vl_liquido) OVER (ORDER BY dt_mes ROWS UNBOUNDED PRECEDING) AS vl_acumulado_ano,
       LAG(vl_liquido) OVER (ORDER BY dt_mes)                          AS vl_mes_anterior,
       CAST(100.0 * (vl_liquido - LAG(vl_liquido) OVER (ORDER BY dt_mes))
            / NULLIF(LAG(vl_liquido) OVER (ORDER BY dt_mes), 0) AS DECIMAL(6,1)) AS pc_variacao
  FROM liquido_mes
 ORDER BY dt_mes;
GO
