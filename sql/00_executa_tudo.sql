/*==============================================================*/
/* FutureFit - Executa todos os scripts na ordem correta        */
/*==============================================================*/
/* COMO USAR NO SSMS:                                           */
/*  1. Menu Query -> SQLCMD Mode (precisa ficar marcado)        */
/*  2. Ajuste o caminho abaixo para a pasta do repositorio no   */
/*     seu computador (sem barra no final)                      */
/*  3. Execute (F5)                                             */
/*                                                              */
/* O script apaga e recria o banco futurefit do zero.           */
/*==============================================================*/

:setvar caminho "C:\Projetos\Projeto-BD2---Sistema-de-Assinatura-para-Academias"
:on error exit

USE master;
GO
IF DB_ID('futurefit') IS NOT NULL
BEGIN
    ALTER DATABASE futurefit SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE futurefit;
END
GO

PRINT '1/7 - Criando banco e tabelas';
:r $(caminho)\sql\01_ddl.sql

PRINT '2/7 - Function';
:r $(caminho)\sql\02_fn_status_acesso.sql

PRINT '3/7 - Trigger';
:r $(caminho)\sql\03_tg_manutencao_atualiza_equipamento.sql

PRINT '4/7 - Stored procedures';
:r $(caminho)\sql\04_sp_gerar_mensalidades.sql
:r $(caminho)\sql\05_sp_taxa_cancelamento_plano.sql

PRINT '5/7 - Indices';
:r $(caminho)\sql\06_indices.sql

PRINT '6/7 - Carga de dados';
:r $(caminho)\sql\07_dml_carga_dados.sql

PRINT '7/7 - Conferencia: linhas por tabela';
USE futurefit;
GO
SELECT t.name AS tabela, SUM(p.rows) AS linhas
  FROM sys.tables t
 INNER JOIN sys.partitions p ON p.object_id = t.object_id AND p.index_id IN (0, 1)
 GROUP BY t.name
 ORDER BY t.name;
GO
PRINT 'Banco futurefit criado com sucesso.';
GO
