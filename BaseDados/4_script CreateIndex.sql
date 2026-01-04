USE BD_PL1_05;
GO

-- ============================================================================
-- ÍNDICES DE PERFORMANCE
-- ============================================================================

-- 1. Aceleração da Inserção/Verificação Python (Busca por Chaves Únicas)

CREATE INDEX idx_asteroide_spkid ON Asteroide(spkid);
CREATE INDEX idx_asteroide_pdes  ON Asteroide(pdes);
GO

-- 2. Ranking de Risco e Filtragem Científica
-- Otimiza a filtragem de Potentially Hazardous Asteroids (PHA).
CREATE INDEX idx_asteroide_pha_diameter 
ON Asteroide(pha, diameter DESC);
GO

-- 3. Trigger de Alerta e Proximidade (Cálculos de Impacto)
-- Melhora a velocidade do trigger 'trg_GerarAlertasAutomaticos' ao ler o MOID.
CREATE INDEX idx_orbital_moid_ld 
ON Parametro_Orbital(moid_ld);
GO

-- 4. Análise Temporal de Órbitas
-- Útil para o Python e para relatórios de passagens próximas (Periélio).
CREATE INDEX idx_orbital_tp_cal 
ON Parametro_Orbital(tp_cal);
GO

-- 5. Otimização de JOINs (Relacionamentos entre Tabelas)
-- Impede que o SQL Server faça "scans" lentos ao juntar dados de observações.
CREATE INDEX idx_observacao_id_asteroide 
ON Observacao(id_asteroide);

CREATE INDEX idx_alerta_id_asteroide 
ON Alerta(id_asteroide);
GO

-- 6. Dashboard de Monitorização (Alertas Ativos)
-- Essencial para listar rapidamente alertas de Prioridade 'Alta' que ainda estão ativos.
CREATE INDEX idx_alerta_estado_prioridade 
ON Alerta(estado_ativo, prioridade);
GO

-- 7. Incerteza Orbital (Precisão e Erro)
-- AJUSTADO: Agora aponta para Parametro_Orbital (onde estão os sigmas).
CREATE INDEX idx_orbital_sigma_ma
ON Parametro_Orbital(sigma_ma);
GO
