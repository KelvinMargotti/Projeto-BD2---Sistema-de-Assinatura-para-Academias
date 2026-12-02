/*==============================================================*/
/* FutureFit - Pergunta de negocio 5                            */
/* Issue #19                                                    */
/*==============================================================*/
/* PERGUNTA: Quais instrutores conseguiram a maior reducao      */
/* media de percentual de gordura nos alunos que acompanham,    */
/* entre a primeira e a ultima avaliacao fisica de cada aluno?  */
/*--------------------------------------------------------------*/
/* Estruturas: CTE + funcoes de janela FIRST_VALUE,             */
/*             ROW_NUMBER e COUNT() OVER + JOIN                 */
/* Indice:     ix_avaliacao_aluno_dt (cd_aluno, dt_avaliacao)   */
/*               -> entrega as linhas ja ordenadas para o       */
/*                  PARTITION BY / ORDER BY: o plano nao tem    */
/*                  operador Sort antes das funcoes de janela   */
/*                                                              */
/* Plano de execucao: Ctrl + M no SSMS antes de executar.       */
/*==============================================================*/
USE futurefit;
GO
SET STATISTICS IO ON;
GO

WITH evolucao AS (
    SELECT av.cd_aluno,
           av.cd_funcionario,
           av.pc_gordura AS pc_gordura_atual,
           FIRST_VALUE(av.pc_gordura) OVER (PARTITION BY av.cd_aluno ORDER BY av.dt_avaliacao
                                            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS pc_gordura_inicial,
           ROW_NUMBER() OVER (PARTITION BY av.cd_aluno ORDER BY av.dt_avaliacao)               AS nr_avaliacao,
           COUNT(*)     OVER (PARTITION BY av.cd_aluno)                                         AS qt_avaliacoes
      FROM dbo.avaliacao_fisica av
)
SELECT pe.nm_pessoa                                                             AS nm_instrutor,
       f.ds_especialidade,
       COUNT(*)                                                                 AS qt_alunos_avaliados,
       CAST(AVG(ev.pc_gordura_inicial - ev.pc_gordura_atual) AS DECIMAL(4,1))   AS pc_reducao_media,
       MAX(ev.pc_gordura_inicial - ev.pc_gordura_atual)                         AS pc_maior_reducao
  FROM evolucao ev
 INNER JOIN dbo.funcionario f ON f.cd_funcionario = ev.cd_funcionario
 INNER JOIN dbo.pessoa pe     ON pe.cd_pessoa     = f.cd_funcionario
 WHERE ev.nr_avaliacao = ev.qt_avaliacoes   -- ultima avaliacao de cada aluno (instrutor atual)
   AND ev.qt_avaliacoes >= 2                -- precisa de pelo menos 2 avaliacoes para comparar
 GROUP BY pe.nm_pessoa, f.ds_especialidade
HAVING COUNT(*) >= 2
 ORDER BY pc_reducao_media DESC;
GO
