USE BD_PL1_05;
GO

-- ============================================================================
-- 1. ESTATÍSTICAS GERAIS DE ALERTA 
-- ============================================================================
CREATE OR ALTER VIEW VW_Estatisticas_Alertas AS
SELECT 
    (SELECT COUNT(*) FROM Alerta A 
     JOIN Nivel_Alerta N ON A.id_nivel = N.id_nivel 
     WHERE N.nome_cor = 'Vermelho' AND A.estado_ativo = 1) AS Total_Alertas_Vermelhos,
    
    (SELECT COUNT(*) FROM Alerta A 
     JOIN Nivel_Alerta N ON A.id_nivel = N.id_nivel 
     WHERE N.nome_cor = 'Laranja' AND A.estado_ativo = 1) AS Total_Alertas_Laranja,
    
    (SELECT COUNT(*) FROM Asteroide 
     WHERE pha = 'Y' AND diameter > 0.1) AS Total_PHAs_Maiores_100m;
GO

-- ============================================================================
-- 2. PRÓXIMOS EVENTOS CRÍTICOS (Aproximações < 5 Distâncias Lunares)
-- ============================================================================
CREATE OR ALTER VIEW VW_Proximos_Eventos_Criticos AS
SELECT TOP 10
    A.full_name,
    P.moid_ld,
    P.tp_cal AS Data_Proxima_Aproximacao
FROM Parametro_Orbital P
JOIN Asteroide A ON P.id_asteroide = A.id_asteroide
WHERE P.moid_ld < 5
  
  AND P.tp_cal IS NOT NULL
ORDER BY P.moid_ld ASC;
GO

-- ============================================================================
-- 3. EVOLUÇÃO DA PRECISÃO ORBITAL (Média de Erro RMS)
-- ============================================================================
CREATE OR ALTER VIEW VW_Evolucao_Precisao AS
SELECT 
    LEFT(epoch_cal, 4) AS Ano, 
    AVG(rms) AS RMS_Medio_Mensal,
    COUNT(*) AS Numero_De_Objetos
FROM Parametro_Orbital
WHERE epoch_cal IS NOT NULL
GROUP BY LEFT(epoch_cal, 4);
GO

-- ============================================================================
-- 4. ESTATÍSTICAS DE NOVAS DESCOBERTAS (Último Mês de Dados)
-- ============================================================================
CREATE OR ALTER VIEW VW_Estatisticas_Descoberta AS
SELECT COUNT(*) AS Novos_NEOs_Registados
FROM Asteroide
WHERE neo = 'Y';
GO

-- ============================================================================
-- 5. ÚLTIMOS 5 ASTEROIDES INSERIDOS 
-- ============================================================================
CREATE OR ALTER VIEW VW_Ultimos_Detetados AS
SELECT TOP 5 id_asteroide, full_name, diameter 
FROM Asteroide 
ORDER BY id_asteroide DESC;
GO

-- ============================================================================
-- 6. RANKING DOS MAIORES PHAs (Potencialmente Perigosos)
-- ============================================================================
CREATE OR ALTER VIEW VW_Ranking_Maiores_PHA AS
SELECT TOP 100 PERCENT full_name, diameter, pha 
FROM Asteroide 
WHERE pha = 'Y' 
ORDER BY diameter DESC;
GO

-- ============================================================================
-- 7. RANKING DOS CENTROS COM MAIS OBSERVAÇÕES
-- ============================================================================
CREATE OR ALTER VIEW VW_Ranking_Centros_Observacao AS
SELECT TOP 100 PERCENT 
    C.nome, 
    COUNT(O.id_observacao) AS Total_Observacoes
FROM Centro_Observacao C
LEFT JOIN Astronomo A ON C.id_centro = A.id_centro
LEFT JOIN Observacao O ON A.id_astronomo = O.id_astronomo
GROUP BY C.nome
ORDER BY Total_Observacoes DESC;
GO