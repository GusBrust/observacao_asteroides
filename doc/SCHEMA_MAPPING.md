# Mapeamento do Esquema da Base de Dados

## Tabelas e Colunas (conforme Diagrama ER)

### 1. Asteroide
- **Asteroide_ID** (PK)
- **SPKID** (U - Unique)
- **Nome_Completo**
- **Nome**
- **Designacao**
- **prefixo**
- **neo** (boolean)
- **pha** (boolean)
- **Diametro**
- **Diametro_sigma**
- **Albedo**
- **Magnitude**

### 2. Orbita
- **Orbita_ID** (PK, U)
- **Asteroide_ID** (FK → Asteroide)
- **Orbit_ID** (U)
- **epoca**
- **epoca_mjd**
- **epoca_Calendario**
- **semi_eixo_maior**
- **excentricidade**
- **perihelio**
- **inclinacao**
- **nodo_ascendente**
- **argumento_perihelio**
- **anomalia_media**
- **afelio**
- **movimento_Medio**
- **tp**
- **tp_Calendario**
- **Periodo**
- **Periodo_Anos**
- **moid**
- **mold_LD** (moid em distâncias lunares)
- **rms**
- **Classe_Orbital**
- **Descricao_Classe**
- **sigma_Excentricidade**
- **sigma_semi_eixo_maior**
- **sigma_Perihelio**
- **sigma_Inclinacao**
- **sigma_Nodo**
- **sigma_Argumento**
- **sigma_Anomalia**
- **sigma_Afelio**
- **sigma_Movimento**
- **sigma_TP**
- **sigma_Periodo**
- **data_Registro**

### 3. Astronomo
- **Astronomo_ID** (PK)
- **Nome**
- **Afiliacao**
- **Email**

### 4. Software
- **Software_ID** (PK)
- **Nome**
- **Versao**
- **Fornecedor**

### 5. Centro_Observacao
- **Centro_ID** (PK)
- **Nome**
- **Localizacao**
- **Pais**

### 6. Observacao
- **Observacao_ID** (PK)
- **Asteroide_ID** (FK → Asteroide)
- **Astronomo_ID** (FK → Astronomo)
- **Equipamento_ID** (FK → Equipamento)
- **Software_ID** (FK → Software)
- **Data_Observacao**
- **Duracao**
- **Modo**

### 7. Equipamento
- **Equipamento_ID** (PK)
- **Centro_ID** (FK → Centro_Observacao)
- **Nome**
- **tipo**
- **Especificacoes**

### 8. Aproximacao
- **Aproximacao_ID** (PK)
- **Asteroide_ID** (FK → Asteroide)
- **Data_Aproximacao**
- **Distancia_LD** (distância em distâncias lunares)
- **Distancia_UA** (distância em unidades astronômicas)

### 9. Nivel_Alerta
- **Nivel_Alerta_ID** (PK)
- **Asteroide_ID** (FK → Asteroide)
- **Tipo_Alerta_ID** (FK → Tipo_Alerta)
- **Descricao**
- **Data_Geracao**
- **Estado**
- **Nivel_Classificacao**

### 10. Tipo_Alerta
- **Tipo_Alerta_ID** (PK)
- **Descricao**
- **Nivel_Prioridade**