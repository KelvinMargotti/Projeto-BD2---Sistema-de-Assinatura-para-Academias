/*==============================================================*/
/* FutureFit - Pergunta de negocio 6                            */
/* Issue #20                                                    */
/*==============================================================*/
/* PERGUNTA: Quais alunos com plano ativo e acesso liberado     */
/* estao ha mais de 14 dias sem treinar, e quanto de receita    */
/* mensal esta em risco de cancelamento?                        */
/* (lista para a equipe entrar em contato e evitar a evasao)    */
/*--------------------------------------------------------------*/
/* Estruturas: JOIN + SUBCONSULTA correlacionada (OUTER APPLY)  */
/*             + FUNCTION fn_status_acesso + funcao de janela   */
/*             SUM() OVER ()                                    */
/* Indice:     ix_checkin_aluno_st_entrada                      */
/*               (cd_aluno, st_acesso, dt_entrada) -> Index Seek*/
/*               que devolve o ultimo treino de cada aluno      */
/*                                                              */
/* Plano de execucao: Ctrl + M no SSMS antes de executar.       */
/*==============================================================*/
use futurefit;
go
set statistics io on;
go

declare @hoje date = cast(getdate() as date),
		@dias int = 14;

select pe.nm_pessoa,
	   pe.nr_telefone,
	   pl.nm_plano,
	   u.dt_ultimo_treino,
	   datediff(day, u.dt_ultimo_treino, @hoje) as qt_dias_sem_treinar,
	   a.dt_fim as dt_fim_plano,
	   a.vl_mensal_contratado,
	   sum(a.vl_mensal_contratado) over () as vl_mensal_total_em_risco
 from dbo.assinatura a
inner join dbo.pessoa pe on pe.cd_pessoa = a.cd_aluno
inner join dbo.plano pl on pl.cd_plano = a.cd_plano
outer apply (
		select max (c.dt_entrada) as dt_ultimo_treino
			from dbo.checkin c
		 where c.cd_aluno = a.cd_aluno
			and c.st_acesso = 'L'
) u

where a.st_assinatura = 'A'
	and @hoje between a.dt_inicio and a.dt_fim
	and dbo.fn_status_acesso(a.cd_aluno, @hoje, default) = 'L'   -- default = tolerancia de 5 dias
	and (u.dt_ultimo_treino is null
		or u.dt_ultimo_treino < dateadd(day, -@dias, @hoje))
 order by u.dt_ultimo_treino;
go
