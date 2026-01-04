USE BD_PL1_05;
GO

-- ============================================================================
-- 1. TABELAS DE APOIO 
-- ============================================================================

CREATE TABLE Nivel_Alerta (
    id_nivel INT IDENTITY(1,1) PRIMARY KEY,
    nome_cor VARCHAR(20) NOT NULL, 
    nivel_numero INT NOT NULL CONSTRAINT CHK_Nivel_Num CHECK (nivel_numero BETWEEN 1 AND 4),     
    descricao_risco VARCHAR(255) NOT NULL
);

CREATE TABLE Classe_Orbital (
    id_classe INT IDENTITY(1,1) PRIMARY KEY,
    sigla VARCHAR(20) NOT NULL CONSTRAINT UQ_Classe_Sigla UNIQUE,
    descricao VARCHAR(500) NOT NULL
);

-- ============================================================================
-- 2. ENTIDADE PRINCIPAL: ASTEROIDE
-- ============================================================================

CREATE TABLE Asteroide (
    id_asteroide INT IDENTITY(1,1) PRIMARY KEY,
    spkid VARCHAR(50) NOT NULL CONSTRAINT UQ_Ast_SPKID UNIQUE,        
    pdes VARCHAR(100) NOT NULL CONSTRAINT UQ_Ast_PDES UNIQUE, 
    full_name VARCHAR(500) NOT NULL,
    name VARCHAR(200) NULL,
    prefix VARCHAR(20) NULL,
    neo CHAR(1) CONSTRAINT DF_Ast_NEO DEFAULT 'N' CONSTRAINT CHK_Ast_NEO CHECK (neo IN ('Y', 'N')),
    pha CHAR(1) CONSTRAINT DF_Ast_PHA DEFAULT 'N' CONSTRAINT CHK_Ast_PHA CHECK (pha IN ('Y', 'N')),
    h FLOAT NULL,                      
    diameter FLOAT NULL CONSTRAINT CHK_Ast_Diam CHECK (diameter >= 0),
    albedo FLOAT NULL CONSTRAINT CHK_Ast_Albedo CHECK (albedo BETWEEN 0 AND 1),
    diameter_sigma FLOAT NULL,
    id_classe INT NOT NULL,
    
    CONSTRAINT FK_Asteroide_Classe FOREIGN KEY (id_classe) REFERENCES Classe_Orbital(id_classe)
);

-- ============================================================================
-- 3. PARÂMETROS ORBITAIS (3NF) 
-- ============================================================================

CREATE TABLE Parametro_Orbital (
    id_orbital INT IDENTITY(1,1) PRIMARY KEY,
    id_asteroide INT NOT NULL CONSTRAINT UQ_Param_Ast UNIQUE,
    orbit_id VARCHAR(100) NULL,
    epoch FLOAT NULL,
    epoch_mjd FLOAT NULL,
    epoch_cal VARCHAR(50) NULL,
    equinox VARCHAR(20) NULL,
    e FLOAT NULL CONSTRAINT CHK_Orb_E CHECK (e >= 0), 
    a FLOAT NULL, 
    q FLOAT NULL, 
    i FLOAT NULL, 
    om FLOAT NULL, 
    w FLOAT NULL,  
    ma FLOAT NULL, 
    ad FLOAT NULL, 
    n FLOAT NULL,  
    tp FLOAT NULL, 
    tp_cal VARCHAR(50) NULL,
    per FLOAT NULL,
    per_y FLOAT NULL,
    moid FLOAT NULL,     -- Earth Minimum Orbit Intersection Distance
    moid_ld FLOAT NULL,  -- MOID in Lunar Distance
    rms FLOAT NULL,
    sigma_e FLOAT NULL, 
    sigma_a FLOAT NULL, 
    sigma_q FLOAT NULL, 
    sigma_i FLOAT NULL,
    sigma_om FLOAT NULL, 
    sigma_w FLOAT NULL, 
    sigma_ma FLOAT NULL, 
    sigma_ad FLOAT NULL,
    sigma_n FLOAT NULL, 
    sigma_tp FLOAT NULL, 
    sigma_per FLOAT NULL,
    uncertainty VARCHAR(10) NULL, -- Campo "U" do mpcorb.csv

    
    CONSTRAINT FK_Parametro_Asteroide FOREIGN KEY (id_asteroide) REFERENCES Asteroide(id_asteroide) ON DELETE CASCADE
);

-- ============================================================================
-- 4. CONTEXTO OBSERVACIONAL
-- ============================================================================

CREATE TABLE Centro_Observacao (
    id_centro INT IDENTITY(1,1) PRIMARY KEY,
    nome VARCHAR(200) NOT NULL,
    localizacao VARCHAR(500) NOT NULL
);

CREATE TABLE Astronomo (
    id_astronomo INT IDENTITY(1,1) PRIMARY KEY,
    nome VARCHAR(200) NOT NULL,
    afiliacao VARCHAR(200) NOT NULL,
    id_centro INT NOT NULL,
    CONSTRAINT FK_Ast_Centro FOREIGN KEY (id_centro) REFERENCES Centro_Observacao(id_centro)
);

CREATE TABLE Software (
    id_software INT IDENTITY(1,1) PRIMARY KEY,
    nome VARCHAR(200) NOT NULL,
    versao VARCHAR(50) NOT NULL
);

CREATE TABLE Equipamento (
    id_equipamento INT IDENTITY(1,1) PRIMARY KEY,
    nome VARCHAR(200) NOT NULL,
    tipo VARCHAR(100) NOT NULL,
    id_centro INT NOT NULL,
    CONSTRAINT FK_Equip_Centro FOREIGN KEY (id_centro) REFERENCES Centro_Observacao(id_centro)
);

CREATE TABLE Observacao (
    id_observacao INT IDENTITY(1,1) PRIMARY KEY,
    id_asteroide INT NOT NULL,
    id_astronomo INT NOT NULL,
    id_equipamento INT NOT NULL,
    id_software INT NOT NULL,
    data_obs DATE NOT NULL,
    num_observations INT CONSTRAINT CHK_Obs_Count CHECK (num_observations >= 0),
    num_oppositions INT CONSTRAINT CHK_Opp_Count CHECK (num_oppositions >= 0),
    computer_calculus VARCHAR(50) NULL, 
    
    CONSTRAINT FK_Obs_Asteroide FOREIGN KEY (id_asteroide) REFERENCES Asteroide(id_asteroide),
    CONSTRAINT FK_Obs_Astronomo FOREIGN KEY (id_astronomo) REFERENCES Astronomo(id_astronomo),
    CONSTRAINT FK_Obs_Equipamento FOREIGN KEY (id_equipamento) REFERENCES Equipamento(id_equipamento),
    CONSTRAINT FK_Obs_Software FOREIGN KEY (id_software) REFERENCES Software(id_software)
);

-- ============================================================================
-- 5. MÓDULO DE ALERTAS
-- ============================================================================

CREATE TABLE Alerta (
    id_alerta INT IDENTITY(1,1) PRIMARY KEY,
    id_asteroide INT NOT NULL,
    id_nivel INT NOT NULL,
    data_geracao DATETIME CONSTRAINT DF_Alerta_Data DEFAULT GETDATE(),
    prioridade VARCHAR(20) NOT NULL CONSTRAINT CHK_Alerta_Prio CHECK (prioridade IN ('Alta', 'Média', 'Baixa')),
    descricao VARCHAR(MAX) NOT NULL,
    estado_ativo BIT CONSTRAINT DF_Alerta_Ativo DEFAULT 1,
    
    CONSTRAINT FK_Alerta_Asteroide FOREIGN KEY (id_asteroide) REFERENCES Asteroide(id_asteroide) ON DELETE CASCADE,
    CONSTRAINT FK_Alerta_Nivel FOREIGN KEY (id_nivel) REFERENCES Nivel_Alerta(id_nivel)
);
GO
