/*==============================================================*/
/* FutureFit - Sistema de Assinatura para Academias             */
/* Pergunta de negocio 2                                        */
/* Issue #17                                                    */
/*==============================================================*/
/* Quais planos tem a maior taxa de cancelamento entre as       */
/* assinaturas iniciadas em 2025 e 2026, e quanto de receita    */
/* mensal foi perdida com esses cancelamentos?                  */
/*                                                              */
/* Uso: a gerencia decide em quais planos investir em retencao  */
/* ou revisar preco e duracao.                                  */
/*                                                              */
/* Recursos: stored procedure sp_taxa_cancelamento_plano        */
/*            (internamente: CTE, JOIN, SUM OVER, DENSE_RANK)   */
/* Indice:   ix_assinatura_dt_inicio                            */
/*            chave (dt_inicio)                                 */
/*            INCLUDE (cd_plano, st_assinatura,                 */
/*                     vl_mensal_contratado)                    */
/*==============================================================*/

USE futurefit;
GO

EXEC dbo.sp_taxa_cancelamento_plano
     @dt_inicio = '2025-01-01',
     @dt_fim    = '2026-12-31';
GO
