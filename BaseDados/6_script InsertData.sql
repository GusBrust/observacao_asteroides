USE BD_PL1_05;
GO

-- ============================================================================
-- 1. Centros (10)
-- ============================================================================
INSERT INTO Centro_Observacao (nome, localizacao) VALUES  
('Mauna Kea Observatory', 'Hawaii, USA'),
('Observatório Astronómico de Santana', 'Açores, Portugal'),
('European Southern Observatory (ESO)', 'Atacama, Chile'),
('Palomar Observatory', 'California, USA'),
('Observatório Real de Greenwich', 'Londres, UK'),
('Mount Wilson Observatory', 'California, USA'),
('Siding Spring Observatory', 'NSW, Austrália'),
('Observatório do Tejo', 'Lisboa, Portugal'),
('Roque de los Muchachos', 'La Palma, Espanha'),
('JPL Near-Earth Object Office', 'Pasadena, USA');

-- ============================================================================
-- 2. Astrónomos (10)
-- ============================================================================
INSERT INTO Astronomo (nome, afiliacao, id_centro) VALUES  
('Stephen Hawking', 'University of Cambridge', 5),
('Carl Sagan', 'Cornell University', 4),
('Filipe Santos', 'Universidade da Beira Interior', 2),
('Ana Pereira', 'Instituto de Astrofísica', 8),
('John Doe', 'NASA Expert', 10),
('Jane Smith', 'ESO Researcher', 3),
('Robert Evans', 'Amateur Discoverer', 7),
('Maria Garcia', 'IAC Spain', 9),
('James Bond', 'MI6 Astronomy Unit', 5),
('Isaac Newton', 'Trinity College', 5);

-- ============================================================================
-- 3. Equipamentos (10)
-- ============================================================================
INSERT INTO Equipamento (nome, tipo, id_centro) VALUES  
('Keck I', 'Telescópio Óptico', 1),
('VLT Unit 1', 'Telescópio Infravermelho', 3),
('Hale Telescope', 'Refletor', 4),
('Hubble Ground Station', 'Antena Satélite', 10),
('Azores-Scan 1', 'Radiotelescópio', 2),
('Gran Telescopio Canarias', 'Telescópio Óptico', 9),
('Anglo-Australian Telescope', 'Refletor', 7),
('Tejo-Star 500', 'Telescópio Amador', 8),
('Schmit Camera', 'Câmara de Varredura', 6),
('Deep Space Network Node', 'Recetor de Sinais', 10);

-- ============================================================================
-- 4. Software (10)
-- ============================================================================
INSERT INTO Software (nome, versao) VALUES  
('NEOWISE-Monitor', '2.4.1'), ('Orbit-Determinator', '5.0.0'),
('SkyMapper', '1.2.0'), ('Deep-Learning-NEO', 'v3-alpha'),
('MATLAB Astronomy Toolbox', '2025b'), ('Python AstroPy', '5.3.1'),
('JPL Horizons', 'Web-API'), ('StarryNight Pro', '8.0'),
('OpenSky Explorer', '1.0'), ('Collision-Risk-Analyzer', '9.4');

-- ============================================================================
-- 5. Níveis de Alerta
-- ============================================================================
INSERT INTO Nivel_Alerta (nome_cor, nivel_numero, descricao_risco) VALUES  
('Verde', 1, 'Sem risco ou risco extremamente baixo.'),
('Amarelo', 2, 'Aproximação que requer atenção dos astrónomos.'),
('Laranja', 3, 'Aproximação perigosa; impacto possível em curto prazo.'),
('Vermelho', 4, 'Impacto iminente ou colisão confirmada.');

-- ============================================================================
-- 6. Classes Orbitais
-- ============================================================================
INSERT INTO Classe_Orbital (sigla, descricao) VALUES  
('MBA', 'Main Belt Asteroid'), ('APO', 'Apollo Asteroid (NEO)'),
('AMO', 'Amor Asteroid (NEO)'), ('ATE', 'Aten Asteroid (NEO)'),
('IEO', 'Interior-Earth Object'), ('TJN', 'Trojan Asteroid'),
('CEN', 'Centaur Object'), ('AST', 'Generic Asteroid'),
('MCA', 'Mars-Crossing Asteroid'), ('OMB', 'Outer Main-belt Asteroid');
GO