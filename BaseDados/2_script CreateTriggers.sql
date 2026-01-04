USE BD_PL1_05;
GO

CREATE OR ALTER TRIGGER trg_GerarAlertasAutomaticos
ON Parametro_Orbital
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    -- 1. Nível 4 (Vermelho): Risco Crítico
    -- Diâmetro > 30m (0.03 km) e moid_ld < 1
    INSERT INTO Alerta (id_asteroide, id_nivel, data_geracao, prioridade, descricao, estado_ativo)
    SELECT i.id_asteroide, 4, GETDATE(), 'Alta', 
           'NÍVEL 4: Risco Crítico! Objeto com diâmetro > 30m e proximidade lunar < 1 LD.', 1
    FROM inserted i 
    INNER JOIN Asteroide a ON i.id_asteroide = a.id_asteroide
    WHERE a.diameter > 0.03 
      AND i.moid_ld < 1
      AND i.moid_ld IS NOT NULL
      -- Evita duplicar o mesmo nível de alerta ativo para o mesmo objeto
      AND NOT EXISTS (SELECT 1 FROM Alerta AL WHERE AL.id_asteroide = i.id_asteroide AND AL.id_nivel = 4 AND AL.estado_ativo = 1);

    -- 2. Nível 3 (Laranja): Perigo Potencial
    -- Diâmetro > 50m (0.05 km), moid_ld < 5 e rms < 0.3
    INSERT INTO Alerta (id_asteroide, id_nivel, data_geracao, prioridade, descricao, estado_ativo)
    SELECT i.id_asteroide, 3, GETDATE(), 'Alta', 
           'NÍVEL 3: Perigo Potencial! Diâmetro > 50m, proximidade < 5 LD e órbita estável (RMS < 0.3).', 1
    FROM inserted i 
    INNER JOIN Asteroide a ON i.id_asteroide = a.id_asteroide
    WHERE a.diameter > 0.05 
      AND i.moid_ld < 5 
      AND i.rms < 0.3
      AND NOT EXISTS (SELECT 1 FROM Alerta AL WHERE AL.id_asteroide = i.id_asteroide AND AL.id_nivel = 3 AND AL.estado_ativo = 1);

    -- 3. Nível 2 (Amarelo): Trajetória Incerta / PHA
    -- PHAs com diâmetro > 100m (0.1 km), rms > 0.8 e moid_ld < 20
    INSERT INTO Alerta (id_asteroide, id_nivel, data_geracao, prioridade, descricao, estado_ativo)
    SELECT i.id_asteroide, 2, GETDATE(), 'Alta', 
           'TRAJETÓRIA INCERTA: PHA > 100m com erro orbital elevado (RMS > 0.8). Requer acompanhamento.', 1
    FROM inserted i 
    INNER JOIN Asteroide a ON i.id_asteroide = a.id_asteroide
    WHERE a.pha = 'Y' 
      AND a.diameter > 0.1 
      AND i.rms > 0.8 
      AND i.moid_ld < 20
      AND NOT EXISTS (SELECT 1 FROM Alerta AL WHERE AL.id_asteroide = i.id_asteroide AND AL.id_nivel = 2 AND AL.estado_ativo = 1);
END;
GO