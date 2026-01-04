USE BD_PL1_05;
GO

CREATE OR ALTER PROCEDURE sp_RegistarObservacao
    @id_ast INT,
    @id_astro INT,
    @id_eq INT,
    @id_sw INT,
    @data_obs DATE,
    @n_obs INT = 1,
    @n_opp INT = 1,
    @computer VARCHAR(50) = 'Manual Entry'
AS
BEGIN
    SET NOCOUNT ON;
    
    BEGIN TRY
        -- Validação de existência do asteroide
        IF NOT EXISTS (SELECT 1 FROM Asteroide WHERE id_asteroide = @id_ast)
        BEGIN
            RAISERROR('Erro: Asteroide não encontrado.', 16, 1);
            RETURN;
        END

        INSERT INTO Observacao (
            id_asteroide, id_astronomo, id_equipamento, id_software, 
            data_obs, num_observations, num_oppositions, computer_calculus
        )
        VALUES (
            @id_ast, @id_astro, @id_eq, @id_sw, 
            @data_obs, @n_obs, @n_opp, @computer
        );
        
        PRINT 'Observação registada com sucesso.';
    END TRY
    BEGIN CATCH
        DECLARE @ErrorMessage NVARCHAR(4000) = ERROR_MESSAGE();
        PRINT 'Erro ao registar observação: ' + @ErrorMessage;
    END CATCH
END;
GO

CREATE OR ALTER FUNCTION fn_ConverterAUparaKM (@distanciaAU FLOAT)
RETURNS DECIMAL(38,2)
AS
BEGIN
    -- 1 AU ≈ 149.597.870,7 km
    -- Usamos DECIMAL(38,2) para evitar overflow em distâncias muito longas
    RETURN CAST(@distanciaAU * 149597870.7 AS DECIMAL(38,2));
END;
GO

-- 1. Procedure para Listar Alertas Ativos com Filtros
-- Esta procedure suporta a interface de utilizador
CREATE OR ALTER PROCEDURE sp_ListarAlertasAtivos
    @Prioridade VARCHAR(20) = NULL,
    @NivelNome VARCHAR(20) = NULL
AS
BEGIN
    SELECT 
        A.id_alerta,
        Ast.full_name AS Asteroide,
        A.prioridade,
        N.nome_cor AS Nivel,
        A.data_geracao,
        A.descricao
    FROM Alerta A
    JOIN Asteroide Ast ON A.id_asteroide = Ast.id_asteroide
    JOIN Nivel_Alerta N ON A.id_nivel = N.id_nivel
    WHERE A.estado_ativo = 1
      AND (@Prioridade IS NULL OR A.prioridade = @Prioridade)
      AND (@NivelNome IS NULL OR N.nome_cor = @NivelNome)
    ORDER BY A.data_geracao DESC;
END;
GO

-- 2. Mecanismo para Ativar/Desativar Notificações
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'Configuracao_Sistema')
BEGIN
    CREATE TABLE Configuracao_Sistema (
        chave VARCHAR(50) PRIMARY KEY,
        valor_booleano BIT
    );
    INSERT INTO Configuracao_Sistema (chave, valor_booleano) VALUES ('Notificar_Alta_Prioridade', 1);
END;
GO

CREATE OR ALTER PROCEDURE sp_GerirNotificacoesAlerta
    @Ativar BIT
AS
BEGIN
    UPDATE Configuracao_Sistema 
    SET valor_booleano = @Ativar 
    WHERE chave = 'Notificar_Alta_Prioridade';
    
END;
GO