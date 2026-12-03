USE futurefit;
GO

DECLARE @hoje DATE = CAST(GETDATE() AS DATE),
        @dias INT  = 14;

SELECT pe.nm_pessoa,
       pe.nr_telefone,
       pl.nm_plano,
       u.dt_ultimo_treino,
       DATEDIFF(DAY, u.dt_ultimo_treino, @hoje) AS qt_dias_sem_treinar,
       a.dt_fim                                 AS dt_fim_plano,
       a.vl_mensal_contratado,
       SUM(a.vl_mensal_contratado) OVER ()      AS vl_mensal_total_em_risco
  FROM dbo.assinatura a
 INNER JOIN dbo.pessoa pe ON pe.cd_pessoa = a.cd_aluno
 INNER JOIN dbo.plano  pl ON pl.cd_plano  = a.cd_plano
 OUTER APPLY (
        SELECT MAX(c.dt_entrada) AS dt_ultimo_treino
          FROM dbo.checkin c
         WHERE c.cd_aluno  = a.cd_aluno
           AND c.st_acesso = 'L'
       ) u
 WHERE a.st_assinatura = 'A'
   AND @hoje >= a.dt_inicio AND @hoje < a.dt_fim
   AND dbo.fn_status_acesso(a.cd_aluno, @hoje, DEFAULT) = 'L'
   AND (u.dt_ultimo_treino IS NULL
        OR u.dt_ultimo_treino < DATEADD(DAY, -@dias, @hoje))
 ORDER BY u.dt_ultimo_treino;
GO
