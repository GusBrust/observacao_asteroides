from app.db.connection_Manager import ConnectionManager


# Variável global para armazenar connection_manager (opcional)
_connection_manager = None


def set_connection_manager(manager):
    """Define o connection_manager para usar conexão compartilhada"""
    global _connection_manager
    _connection_manager = manager


def _get_db_connection():
    """Obtém conexão - usa connection_manager se disponível"""
    if not _connection_manager:
        raise Exception("Gerenciador de conexão não configurado. Configure a conexão na aba 'Conexão' primeiro.")
    
    if not _connection_manager.is_connected:
        raise Exception("Não há conexão ativa com a base de dados. Configure a conexão na aba 'Conexão' primeiro.")
    
    conn = _connection_manager.get_connection()
    if not conn:
        # Se get_connection retornou None, a conexão foi perdida
        _connection_manager.is_connected = False
        raise Exception("Conexão com a base de dados foi perdida. Reconecte na aba 'Conexão'.")
    
    return conn


def _safe_close_cursor(cursor):
    """Fecha cursor de forma segura"""
    if cursor:
        try:
            cursor.close()
        except:
            pass


def _safe_close_connection(conn):
    """Fecha conexão de forma segura (apenas se não for do connection_manager)"""
    if conn and not (_connection_manager and _connection_manager.is_connected):
        try:
            conn.close()
        except:
            pass

# ==================== FUNÇÕES AUXILIARES DE CONVERSÃO ====================

def _char_to_int(char_value):
    """Converte CHAR 'Y'/'N' para INT 1/0"""
    if char_value is None:
        return 0
    if isinstance(char_value, str):
        return 1 if char_value.upper() == 'Y' else 0
    return int(char_value) if char_value else 0


def _int_to_char(int_value):
    """Converte INT 1/0 para CHAR 'Y'/'N'"""
    if int_value is None:
        return 'N'
    return 'Y' if int(int_value) == 1 else 'N'


def _convert_asteroide_row(row_dict):
    """Converte linha de Asteroide da BD para formato esperado pelo Python"""
    if not row_dict:
        return row_dict
    
    converted = {}
    # Mapear nomes de colunas
    converted['Asteroide_ID'] = row_dict.get('id_asteroide')
    converted['SPKID'] = row_dict.get('spkid')
    converted['Nome_Completo'] = row_dict.get('full_name')
    converted['Nome'] = row_dict.get('name')
    converted['Designacao'] = row_dict.get('pdes')
    converted['prefixo'] = row_dict.get('prefix')
    converted['neo'] = _char_to_int(row_dict.get('neo'))
    converted['pha'] = _char_to_int(row_dict.get('pha'))
    converted['Diametro'] = row_dict.get('diameter')
    converted['Diametro_sigma'] = row_dict.get('diameter_sigma')
    converted['Albedo'] = row_dict.get('albedo')
    converted['Magnitude'] = row_dict.get('h')  # h é a magnitude absoluta
    
    return converted


def _convert_asteroide_data_to_db(dados):
    """Converte dados de Asteroide do formato Python para formato da BD"""
    db_data = {}
    if 'SPKID' in dados or 'spkid' in dados:
        db_data['spkid'] = dados.get('SPKID') or dados.get('spkid')
    if 'Nome_Completo' in dados or 'full_name' in dados:
        db_data['full_name'] = dados.get('Nome_Completo') or dados.get('full_name')
    if 'Nome' in dados or 'name' in dados:
        db_data['name'] = dados.get('Nome') or dados.get('name')
    if 'Designacao' in dados or 'pdes' in dados:
        db_data['pdes'] = dados.get('Designacao') or dados.get('pdes')
    if 'prefixo' in dados or 'prefix' in dados:
        db_data['prefix'] = dados.get('prefixo') or dados.get('prefix')
    if 'neo' in dados:
        db_data['neo'] = _int_to_char(dados.get('neo'))
    if 'pha' in dados:
        db_data['pha'] = _int_to_char(dados.get('pha'))
    if 'Diametro' in dados or 'diameter' in dados:
        db_data['diameter'] = dados.get('Diametro') or dados.get('diameter')
    if 'Diametro_sigma' in dados or 'diameter_sigma' in dados:
        db_data['diameter_sigma'] = dados.get('Diametro_sigma') or dados.get('diameter_sigma')
    if 'Albedo' in dados or 'albedo' in dados:
        db_data['albedo'] = dados.get('Albedo') or dados.get('albedo')
    if 'Magnitude' in dados or 'h' in dados:
        db_data['h'] = dados.get('Magnitude') or dados.get('h')
    
    return db_data


# ==================== ASTERIODES ====================

def obter_asteroides():
    try:
        conn = _get_db_connection()
        cursor = None
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    id_asteroide, spkid, full_name, name, pdes, prefix,
                    neo, pha, diameter, diameter_sigma, albedo, h
                FROM dbo.Asteroide
                ORDER BY full_name
            """)
            
            columns = [column[0] for column in cursor.description]
            resultados = []
            for row in cursor.fetchall():
                row_dict = dict(zip(columns, row))
                # Converter para formato esperado pelo Python
                resultados.append(_convert_asteroide_row(row_dict))
            
            return resultados
        finally:
            _safe_close_cursor(cursor)
            _safe_close_connection(conn)
    except Exception as e:
        print(f"Erro ao obter asteroides: {e}")
        return []


def obter_asteroide_por_id(asteroide_id):
    try:
        conn = _get_db_connection()
        cursor = None
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    id_asteroide, spkid, full_name, name, pdes, prefix,
                    neo, pha, diameter, diameter_sigma, albedo, h
                FROM dbo.Asteroide
                WHERE id_asteroide = ?
            """, (asteroide_id,))
            
            columns = [column[0] for column in cursor.description]
            row = cursor.fetchone()
            if row:
                row_dict = dict(zip(columns, row))
                # Converter para formato esperado pelo Python
                return _convert_asteroide_row(row_dict)
            return None
        finally:
            _safe_close_cursor(cursor)
            _safe_close_connection(conn)
    except Exception as e:
        print(f"Erro ao obter asteroide: {e}")
        return None


def inserir_asteroide(dados):
    try:
        conn = _get_db_connection()
        cursor = None
        try:
            # Converter dados para formato da BD
            db_data = _convert_asteroide_data_to_db(dados)
            
            # Obter id_classe padrão (primeira classe disponível)
            cursor = conn.cursor()
            cursor.execute("SELECT TOP 1 id_classe FROM dbo.Classe_Orbital ORDER BY id_classe")
            classe_row = cursor.fetchone()
            id_classe = classe_row[0] if classe_row else 1
            
            cursor.execute("""
                INSERT INTO dbo.Asteroide 
                (spkid, full_name, name, pdes, prefix, neo, pha, 
                 diameter, diameter_sigma, albedo, h, id_classe)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                db_data.get('spkid'),
                db_data.get('full_name'),
                db_data.get('name'),
                db_data.get('pdes'),
                db_data.get('prefix'),
                db_data.get('neo', 'N'),
                db_data.get('pha', 'N'),
                db_data.get('diameter'),
                db_data.get('diameter_sigma'),
                db_data.get('albedo'),
                db_data.get('h'),
                id_classe
            ))
            conn.commit()
            return {"success": True, "message": "Asteroide inserido com sucesso"}
        finally:
            _safe_close_cursor(cursor)
            _safe_close_connection(conn)
    except Exception as e:
        return {"success": False, "message": f"Erro ao inserir: {str(e)}"}


import tkinter as tk
from tkinter import messagebox, simpledialog

def editar_asteroide_ui(asteroide_id, parent=None):
    """
    Abre uma janela para editar os dados do asteroide e salva as alterações após confirmação.
    """
    # Obtenha os dados atuais do asteroide
    dados_originais = obter_asteroide_por_id(asteroide_id)
    if not dados_originais:
        messagebox.showerror("Erro", "Asteroide não encontrado.", parent=parent)
        return

    class EditAsteroideWindow(tk.Toplevel):
        def __init__(self, master, dados):
            super().__init__(master)
            self.title(f"Editar Asteroide {dados.get('Nome', '')}")
            self.resizable(False, False)
            self.dados_vars = {}
            self.result = None

            campos = [
                ("SPKID", "SPKID"),
                ("Nome Completo", "Nome_Completo"),
                ("Nome", "Nome"),
                ("Designação", "Designacao"),
                ("Prefixo", "prefixo"),
                ("NEO", "neo"),
                ("PHA", "pha"),
                ("Diâmetro", "Diametro"),
                ("Diâmetro Sigma", "Diametro_sigma"),
                ("Albedo", "Albedo"),
                ("Magnitude", "Magnitude")
            ]
            for i, (label_text, key) in enumerate(campos):
                tk.Label(self, text=label_text + ":").grid(row=i, column=0, sticky="e", padx=5, pady=3)
                val = dados.get(key, "")
                var = tk.StringVar(value=str(val) if val is not None else "")
                entry = tk.Entry(self, textvariable=var)
                entry.grid(row=i, column=1, padx=5, pady=3)
                self.dados_vars[key] = var

            btn_frame = tk.Frame(self)
            btn_frame.grid(row=len(campos), column=0, columnspan=2, pady=(10,5))
            tk.Button(btn_frame, text="Salvar", command=self.on_salvar).pack(side="left", padx=8)
            tk.Button(btn_frame, text="Cancelar", command=self.on_cancelar).pack(side="left")

            self.protocol("WM_DELETE_WINDOW", self.on_cancelar)

        def on_salvar(self):
            novos_dados = {
                key: self.dados_vars[key].get().strip() for key in self.dados_vars
            }
            # Conversão automática para campos numéricos
            for campo in ("neo", "pha"):
                try:
                    novos_dados[campo] = int(novos_dados[campo])
                except:
                    novos_dados[campo] = 0
            for campo in ("Diametro", "Diametro_sigma", "Albedo", "Magnitude"):
                try:
                    novos_dados[campo] = float(novos_dados[campo])
                except:
                    novos_dados[campo] = None

            if messagebox.askyesno("Confirmação", "Deseja salvar as alterações do asteroide?"):
                # atualizar_asteroide já está definido neste módulo
                resultado = atualizar_asteroide(asteroide_id, novos_dados)
                if resultado.get("success"):
                    messagebox.showinfo("Sucesso", resultado.get("message", "Asteroide atualizado com sucesso!"))
                    self.result = True
                    self.destroy()
                else:
                    messagebox.showerror("Erro", resultado.get("message", "Erro ao atualizar."))
            # senão, não faz nada

        def on_cancelar(self):
            self.result = False
            self.destroy()

    # Criar a janela de edição modal
    root = parent if parent else tk.Tk()
    if not parent:
        root.withdraw()
    win = EditAsteroideWindow(root, dados_originais)
    win.grab_set()
    root.wait_window(win)
    if not parent:
        root.destroy()
    return win.result

def atualizar_asteroide(asteroide_id, dados):
    """
    Atualiza os dados do asteroide no banco de dados.
    """
    try:
        conn = _get_db_connection()
        cursor = None
        try:
            # Converter dados para formato da BD
            db_data = _convert_asteroide_data_to_db(dados)
            
            cursor = conn.cursor()
            # Construir UPDATE dinamicamente apenas com campos fornecidos
            set_clauses = []
            values = []
            
            if 'spkid' in db_data:
                set_clauses.append("spkid = ?")
                values.append(db_data['spkid'])
            if 'full_name' in db_data:
                set_clauses.append("full_name = ?")
                values.append(db_data['full_name'])
            if 'name' in db_data:
                set_clauses.append("name = ?")
                values.append(db_data['name'])
            if 'pdes' in db_data:
                set_clauses.append("pdes = ?")
                values.append(db_data['pdes'])
            if 'prefix' in db_data:
                set_clauses.append("prefix = ?")
                values.append(db_data['prefix'])
            if 'neo' in db_data:
                set_clauses.append("neo = ?")
                values.append(db_data['neo'])
            if 'pha' in db_data:
                set_clauses.append("pha = ?")
                values.append(db_data['pha'])
            if 'diameter' in db_data:
                set_clauses.append("diameter = ?")
                values.append(db_data['diameter'])
            if 'diameter_sigma' in db_data:
                set_clauses.append("diameter_sigma = ?")
                values.append(db_data['diameter_sigma'])
            if 'albedo' in db_data:
                set_clauses.append("albedo = ?")
                values.append(db_data['albedo'])
            if 'h' in db_data:
                set_clauses.append("h = ?")
                values.append(db_data['h'])
            
            if not set_clauses:
                return {"success": False, "message": "Nenhum campo para atualizar"}
            
            values.append(asteroide_id)
            query = f"UPDATE dbo.Asteroide SET {', '.join(set_clauses)} WHERE id_asteroide = ?"
            
            cursor.execute(query, tuple(values))
            conn.commit()
            return {"success": True, "message": "Asteroide atualizado com sucesso"}
        finally:
            _safe_close_cursor(cursor)
            _safe_close_connection(conn)
    except Exception as e:
        return {"success": False, "message": f"Erro ao atualizar: {str(e)}"}


def deletar_asteroide(asteroide_id):
    try:
        conn = _get_db_connection()
        cursor = None
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM dbo.Asteroide WHERE id_asteroide = ?", (asteroide_id,))
            conn.commit()
            return {"success": True, "message": "Asteroide deletado com sucesso"}
        finally:
            _safe_close_cursor(cursor)
            _safe_close_connection(conn)
    except Exception as e:
        return {"success": False, "message": f"Erro ao deletar: {str(e)}"}


# ==================== ALERTAS ====================

def obter_alertas():
    """
    Retorna todos os alertas ativos da base de dados
    """
    try:
        conn = _get_db_connection()
        cursor = None
        try:
            cursor = conn.cursor()
            # estado_ativo é BIT (0 ou 1), converter explicitamente
            cursor.execute("""
                SELECT 
                    a.id_alerta as Nivel_Alerta_ID, 
                    a.descricao as Descricao, 
                    a.data_geracao as Data_Geracao, 
                    CASE WHEN a.estado_ativo = 1 THEN 'Ativo' ELSE 'Inativo' END as Estado,
                    n.nivel_numero as Nivel_Classificacao,
                    ast.full_name as Asteroide_Nome, 
                    ast.spkid as SPKID,
                    n.nome_cor as Tipo_Alerta_Descricao,
                    CASE 
                        WHEN a.prioridade = 'Alta' THEN 4
                        WHEN a.prioridade = 'Média' THEN 3
                        WHEN a.prioridade = 'Baixa' THEN 2
                        ELSE 1
                    END as Nivel_Prioridade
                FROM dbo.Alerta a
                INNER JOIN dbo.Asteroide ast ON a.id_asteroide = ast.id_asteroide
                INNER JOIN dbo.Nivel_Alerta n ON a.id_nivel = n.id_nivel
                WHERE a.estado_ativo = 1
                ORDER BY a.data_geracao DESC
            """)
            
            columns = [column[0] for column in cursor.description]
            
            resultados = []
            for row in cursor.fetchall():
                row_dict = dict(zip(columns, row))
                
                # Normalizar nomes das colunas (case-insensitive)
                # O SQL Server pode retornar nomes em minúsculas mesmo com aliases
                normalized_dict = {}
                for key, value in row_dict.items():
                    key_lower = key.lower()
                    # Mapear para nomes padronizados
                    if key_lower == 'nivel_alerta_id':
                        normalized_dict['Nivel_Alerta_ID'] = value
                    elif key_lower == 'descricao':
                        normalized_dict['Descricao'] = str(value) if value is not None else ''
                    elif key_lower == 'data_geracao':
                        normalized_dict['Data_Geracao'] = value
                    elif key_lower == 'estado':
                        normalized_dict['Estado'] = str(value) if value is not None else ''
                    elif key_lower == 'nivel_classificacao':
                        normalized_dict['Nivel_Classificacao'] = value
                    elif key_lower == 'asteroide_nome':
                        normalized_dict['Asteroide_Nome'] = str(value) if value is not None else ''
                    elif key_lower == 'spkid':
                        normalized_dict['SPKID'] = str(value) if value is not None else ''
                    elif key_lower == 'tipo_alerta_descricao':
                        normalized_dict['Tipo_Alerta_Descricao'] = str(value) if value is not None else ''
                    elif key_lower == 'nivel_prioridade':
                        normalized_dict['Nivel_Prioridade'] = value
                    else:
                        # Manter outros campos como estão
                        normalized_dict[key] = value
                
                # Garantir que valores None sejam tratados
                for key, value in normalized_dict.items():
                    if value is None:
                        normalized_dict[key] = ''
                
                resultados.append(normalized_dict)
            
            return resultados
        finally:
            _safe_close_cursor(cursor)
            _safe_close_connection(conn)
    except Exception as e:
        print(f"Erro ao obter alertas: {e}")
        import traceback
        traceback.print_exc()
        return []


def obter_alertas_por_prioridade(prioridade):
    """
    Retorna alertas filtrados por prioridade
    Aceita: 'Alta', 'Média', 'Baixa' ou números (4=Alta, 3=Média, 2=Baixa)
    """
    try:
        conn = _get_db_connection()
        cursor = None
        try:
            cursor = conn.cursor()
            # Aceitar tanto texto quanto número
            if isinstance(prioridade, (int, float)):
                prioridade_texto = 'Alta' if prioridade >= 4 else ('Média' if prioridade >= 3 else 'Baixa')
            else:
                # Já é texto
                prioridade_texto = prioridade
            
            cursor.execute("""
                SELECT 
                    a.id_alerta as Nivel_Alerta_ID, 
                    a.descricao as Descricao, 
                    a.data_geracao as Data_Geracao, 
                    CASE WHEN a.estado_ativo = 1 THEN 'Ativo' ELSE 'Inativo' END as Estado,
                    n.nivel_numero as Nivel_Classificacao,
                    ast.full_name as Asteroide_Nome, 
                    ast.spkid as SPKID,
                    n.nome_cor as Tipo_Alerta_Descricao,
                    CASE 
                        WHEN a.prioridade = 'Alta' THEN 4
                        WHEN a.prioridade = 'Média' THEN 3
                        WHEN a.prioridade = 'Baixa' THEN 2
                        ELSE 1
                    END as Nivel_Prioridade
                FROM dbo.Alerta a
                INNER JOIN dbo.Asteroide ast ON a.id_asteroide = ast.id_asteroide
                INNER JOIN dbo.Nivel_Alerta n ON a.id_nivel = n.id_nivel
                WHERE a.prioridade = ? AND a.estado_ativo = 1
                ORDER BY a.data_geracao DESC
            """, (prioridade_texto,))
            
            columns = [column[0] for column in cursor.description]
            
            resultados = []
            for row in cursor.fetchall():
                row_dict = dict(zip(columns, row))
                
                # Normalizar nomes das colunas (case-insensitive)
                # O SQL Server pode retornar nomes em minúsculas mesmo com aliases
                normalized_dict = {}
                for key, value in row_dict.items():
                    key_lower = key.lower()
                    # Mapear para nomes padronizados
                    if key_lower == 'nivel_alerta_id':
                        normalized_dict['Nivel_Alerta_ID'] = value
                    elif key_lower == 'descricao':
                        normalized_dict['Descricao'] = str(value) if value is not None else ''
                    elif key_lower == 'data_geracao':
                        normalized_dict['Data_Geracao'] = value
                    elif key_lower == 'estado':
                        normalized_dict['Estado'] = str(value) if value is not None else ''
                    elif key_lower == 'nivel_classificacao':
                        normalized_dict['Nivel_Classificacao'] = value
                    elif key_lower == 'asteroide_nome':
                        normalized_dict['Asteroide_Nome'] = str(value) if value is not None else ''
                    elif key_lower == 'spkid':
                        normalized_dict['SPKID'] = str(value) if value is not None else ''
                    elif key_lower == 'tipo_alerta_descricao':
                        normalized_dict['Tipo_Alerta_Descricao'] = str(value) if value is not None else ''
                    elif key_lower == 'nivel_prioridade':
                        normalized_dict['Nivel_Prioridade'] = value
                    else:
                        # Manter outros campos como estão
                        normalized_dict[key] = value
                
                # Garantir que valores None sejam tratados
                for key, value in normalized_dict.items():
                    if value is None:
                        normalized_dict[key] = ''
                
                resultados.append(normalized_dict)
            
            return resultados
        finally:
            _safe_close_cursor(cursor)
            _safe_close_connection(conn)
    except Exception as e:
        print(f"Erro ao obter alertas por prioridade: {e}")
        import traceback
        traceback.print_exc()
        return []


# ==================== OBSERVAÇÕES ====================

def obter_observacoes():
    """
    Retorna todas as observações da base de dados
    """
    try:
        conn = _get_db_connection()
        cursor = None
        try:
            cursor = conn.cursor()
            # Query sem ISNULL - vamos tratar NULL no Python
            cursor.execute("""
                SELECT 
                    o.id_observacao as Observacao_ID,
                    o.data_obs as Data_Observacao,
                    o.num_observations as Duracao, 
                    o.computer_calculus as Modo,
                    ast.full_name as Asteroide_Nome,
                    astr.nome as Astronomo_Nome,
                    e.nome as Equipamento_Nome,
                    s.nome as Software_Nome
                FROM dbo.Observacao o
                INNER JOIN dbo.Asteroide ast ON o.id_asteroide = ast.id_asteroide
                INNER JOIN dbo.Astronomo astr ON o.id_astronomo = astr.id_astronomo
                INNER JOIN dbo.Equipamento e ON o.id_equipamento = e.id_equipamento
                INNER JOIN dbo.Software s ON o.id_software = s.id_software
                ORDER BY o.data_obs DESC
            """)
            
            # Obter nomes das colunas como retornados pelo SQL Server
            columns = [column[0] for column in cursor.description]
            
            resultados = []
            row_count = 0
            for row in cursor.fetchall():
                # Criar dicionário com os nomes das colunas como vêm do SQL
                row_dict = dict(zip(columns, row))
                
                # Normalizar nomes das colunas (case-insensitive)
                # O SQL Server pode retornar nomes em minúsculas mesmo com aliases
                normalized_dict = {}
                
                for key, value in row_dict.items():
                    key_lower = key.lower()
                    # Mapear para nomes padronizados
                    if key_lower == 'observacao_id':
                        normalized_dict['Observacao_ID'] = value
                    elif key_lower == 'data_observacao':
                        normalized_dict['Data_Observacao'] = value
                    elif key_lower == 'duracao':
                        normalized_dict['Duracao'] = int(value) if value is not None else 0
                    elif key_lower == 'modo':
                        normalized_dict['Modo'] = str(value) if value is not None else ''
                    elif key_lower == 'asteroide_nome':
                        normalized_dict['Asteroide_Nome'] = str(value) if value is not None else ''
                    elif key_lower == 'astronomo_nome':
                        normalized_dict['Astronomo_Nome'] = str(value) if value is not None else ''
                    elif key_lower == 'equipamento_nome':
                        normalized_dict['Equipamento_Nome'] = str(value) if value is not None else ''
                    elif key_lower == 'software_nome':
                        normalized_dict['Software_Nome'] = str(value) if value is not None else ''
                    else:
                        # Manter outros campos como estão
                        normalized_dict[key] = value
                
                resultados.append(normalized_dict)
                row_count += 1
            
            print(f"✓ obter_observacoes: {row_count} observações encontradas")
            return resultados
        finally:
            _safe_close_cursor(cursor)
            _safe_close_connection(conn)
    except Exception as e:
        print(f"Erro ao obter observações: {e}")
        import traceback
        traceback.print_exc()
        return []


# ==================== ESTATÍSTICAS ====================

def obter_estatisticas():
    try:
        stats = {}
        conn = _get_db_connection()
        cursor = None
        try:
            cursor = conn.cursor()
            
            # Total de asteroides
            cursor.execute("SELECT COUNT(*) as total FROM dbo.Asteroide")
            stats['total_asteroides'] = cursor.fetchone()[0]
            
            # Total de NEOs (neo é CHAR 'Y'/'N' na BD)
            cursor.execute("SELECT COUNT(*) as total FROM dbo.Asteroide WHERE neo = 'Y'")
            stats['total_neos'] = cursor.fetchone()[0]
            
            # Total de PHAs (pha é CHAR 'Y'/'N' na BD)
            cursor.execute("SELECT COUNT(*) as total FROM dbo.Asteroide WHERE pha = 'Y'")
            stats['total_phas'] = cursor.fetchone()[0]
            
            # Total de alertas (tabela Alerta, não Nivel_Alerta)
            cursor.execute("SELECT COUNT(*) as total FROM dbo.Alerta WHERE estado_ativo = 1")
            stats['total_alertas'] = cursor.fetchone()[0]
            
            # Alertas por prioridade
            cursor.execute("""
                SELECT a.prioridade, COUNT(*) as total
                FROM dbo.Alerta a
                WHERE a.estado_ativo = 1
                GROUP BY a.prioridade
            """)
            # Converter prioridade texto para número
            alertas_por_prioridade = {}
            for row in cursor.fetchall():
                prioridade_texto = row[0]
                prioridade_num = 4 if prioridade_texto == 'Alta' else (3 if prioridade_texto == 'Média' else 2)
                alertas_por_prioridade[prioridade_num] = row[1]
            stats['alertas_por_prioridade'] = alertas_por_prioridade
            
            # Total de observações
            cursor.execute("SELECT COUNT(*) as total FROM dbo.Observacao")
            stats['total_observacoes'] = cursor.fetchone()[0]
            
            # Total de órbitas (tabela Parametro_Orbital, não Orbita)
            cursor.execute("SELECT COUNT(*) as total FROM dbo.Parametro_Orbital")
            stats['total_orbitas'] = cursor.fetchone()[0]
            
            return stats
        finally:
            _safe_close_cursor(cursor)
            _safe_close_connection(conn)
    except Exception as e:
        print(f"Erro ao obter estatísticas: {e}")
        import traceback
        traceback.print_exc()
        return {}


# ==================== OUTRAS ENTIDADES ====================

def obter_astronomos():
    try:
        conn = _get_db_connection()
        cursor = None
        try:
            cursor = conn.cursor()
            # A BD não tem coluna Email, usar NULL
            cursor.execute("""
                SELECT 
                    id_astronomo as Astronomo_ID, 
                    nome as Nome, 
                    afiliacao as Afiliacao, 
                    NULL as Email 
                FROM dbo.Astronomo 
                ORDER BY nome
            """)
            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
        finally:
            _safe_close_cursor(cursor)
            _safe_close_connection(conn)
    except Exception as e:
        print(f"Erro ao obter astrónomos: {e}")
        return []


def obter_centros_observacao():
    try:
        conn = _get_db_connection()
        cursor = None
        try:
            cursor = conn.cursor()
            # A BD não tem coluna Pais, usar NULL
            cursor.execute("""
                SELECT 
                    id_centro as Centro_ID, 
                    nome as Nome, 
                    localizacao as Localizacao, 
                    NULL as Pais 
                FROM dbo.Centro_Observacao 
                ORDER BY nome
            """)
            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
        finally:
            _safe_close_cursor(cursor)
            _safe_close_connection(conn)
    except Exception as e:
        print(f"Erro ao obter centros: {e}")
        return []


def obter_equipamentos():
    try:
        conn = _get_db_connection()
        cursor = None
        try:
            cursor = conn.cursor()
            # A BD não tem coluna Especificacoes, usar NULL
            cursor.execute("""
                SELECT 
                    id_equipamento as Equipamento_ID, 
                    nome as Nome, 
                    tipo, 
                    NULL as Especificacoes 
                FROM dbo.Equipamento 
                ORDER BY nome
            """)
            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
        finally:
            _safe_close_cursor(cursor)
            _safe_close_connection(conn)
    except Exception as e:
        print(f"Erro ao obter equipamentos: {e}")
        return []


def obter_softwares():
    try:
        conn = _get_db_connection()
        cursor = None
        try:
            cursor = conn.cursor()
            # A BD não tem coluna Fornecedor, usar NULL
            cursor.execute("""
                SELECT 
                    id_software as Software_ID, 
                    nome as Nome, 
                    versao as Versao, 
                    NULL as Fornecedor 
                FROM dbo.Software 
                ORDER BY nome
            """)
            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
        finally:
            _safe_close_cursor(cursor)
            _safe_close_connection(conn)
    except Exception as e:
        print(f"Erro ao obter softwares: {e}")
        return []


# ==================== VIEWS ====================

def obter_proximos_asteroides():
    """
    Retorna os próximos 5 asteroides que vão passar perto da Terra
    """
    from app.utils.helpers import format_date
    try:
        conn = _get_db_connection()
        cursor = None
        try:
            cursor = conn.cursor()
            # Usar query direta já que a view pode não existir ou ter estrutura diferente
            cursor.execute("""
                SELECT TOP 5
                    a.id_asteroide as Asteroide_ID,
                    a.full_name as Nome_Completo,
                    a.name as Nome,
                    a.spkid as SPKID,
                    a.diameter as Diametro,
                    po.moid_ld,
                    po.tp_cal as Data_Proxima_Abordagem,
                    po.tp as tp_juliano
                FROM dbo.Asteroide a
                INNER JOIN dbo.Parametro_Orbital po ON a.id_asteroide = po.id_asteroide
                WHERE po.moid_ld IS NOT NULL AND po.moid_ld < 10
                ORDER BY po.moid_ld ASC
            """)
            
            columns = [column[0] for column in cursor.description]
            resultados = []
            for row in cursor.fetchall():
                row_dict = dict(zip(columns, row))
                
                # Formatar Data_Proxima_Abordagem
                data_key = 'Data_Proxima_Abordagem'
                data_value = row_dict.get(data_key)
                tp_juliano = row_dict.get('tp_juliano')
                
                # Verificar se tp_cal é válido
                # Se tp_cal é NULL, vazio, ou um número muito grande (notação científica inválida), usar tp_juliano
                usar_juliano = False
                if not data_value:
                    usar_juliano = True
                elif isinstance(data_value, (int, float)):
                    # Se é um número muito grande (ex: 2.01707e+007 = 20170700), não é uma data válida
                    # Datas julianas são tipicamente entre 2400000 e 2500000
                    # Timestamps Unix são tipicamente > 1000000000 mas < 9999999999
                    # Se o número é > 10000000 mas não é juliano nem timestamp, provavelmente é inválido
                    if data_value > 10000000 and data_value < 2400000:
                        usar_juliano = True
                    # Se é notação científica muito grande (ex: 2.01707e+007)
                    elif data_value > 1e7:
                        usar_juliano = True
                
                # Se tp_cal não é válido, usar tp_juliano
                if usar_juliano and tp_juliano:
                    data_value = tp_juliano
                
                # Formatar a data
                if data_value:
                    try:
                        # Usar format_date que já lida com juliano, string, etc
                        row_dict[data_key] = format_date(data_value, format_str='%d/%m/%Y %H:%M:%S')
                    except Exception as e:
                        # Se falhar completamente, mostrar valor original ou N/A
                        row_dict[data_key] = 'N/A'
                else:
                    row_dict[data_key] = 'N/A'
                
                # Remover tp_juliano do resultado (campo auxiliar)
                if 'tp_juliano' in row_dict:
                    del row_dict['tp_juliano']
                
                resultados.append(row_dict)
            
            return resultados
        finally:
            _safe_close_cursor(cursor)
            _safe_close_connection(conn)
    except Exception as e:
        print(f"Erro ao obter próximos asteroides: {e}")
        return []


def obter_alertas_ativos():
    """
    Retorna todos os alertas ativos
    """
    try:
        conn = _get_db_connection()
        cursor = None
        try:
            cursor = conn.cursor()
            # Usar query direta compatível com estrutura da BD
            cursor.execute("""
                SELECT 
                    a.id_alerta as Alerta_ID,
                    a.data_geracao as Data_Geracao,
                    ast.full_name as Asteroide_Nome,
                    ast.spkid as SPKID,
                    a.descricao as Descricao,
                    n.nome_cor as Tipo_Alerta_Descricao,
                    CASE 
                        WHEN a.prioridade = 'Alta' THEN 4
                        WHEN a.prioridade = 'Média' THEN 3
                        WHEN a.prioridade = 'Baixa' THEN 2
                        ELSE 1
                    END as Nivel_Prioridade,
                    CASE WHEN a.estado_ativo = 1 THEN 'Ativo' ELSE 'Inativo' END as Estado
                FROM dbo.Alerta a
                INNER JOIN dbo.Asteroide ast ON a.id_asteroide = ast.id_asteroide
                INNER JOIN dbo.Nivel_Alerta n ON a.id_nivel = n.id_nivel
                WHERE a.estado_ativo = 1
                ORDER BY a.data_geracao DESC
            """)
            
            columns = [column[0] for column in cursor.description]
            
            resultados = []
            for row in cursor.fetchall():
                row_dict = dict(zip(columns, row))
                
                # Normalizar nomes das colunas (case-insensitive)
                normalized_dict = {}
                for key, value in row_dict.items():
                    key_lower = key.lower()
                    # Mapear para nomes padronizados
                    if key_lower == 'alerta_id':
                        normalized_dict['Alerta_ID'] = value
                    elif key_lower == 'data_geracao':
                        normalized_dict['Data_Geracao'] = value
                    elif key_lower == 'asteroide_nome':
                        normalized_dict['Asteroide_Nome'] = str(value) if value is not None else ''
                    elif key_lower == 'spkid':
                        normalized_dict['SPKID'] = str(value) if value is not None else ''
                    elif key_lower == 'descricao':
                        normalized_dict['Descricao'] = str(value) if value is not None else ''
                    elif key_lower == 'tipo_alerta_descricao':
                        normalized_dict['Tipo_Alerta_Descricao'] = str(value) if value is not None else ''
                    elif key_lower == 'nivel_prioridade':
                        normalized_dict['Nivel_Prioridade'] = value
                    elif key_lower == 'estado':
                        normalized_dict['Estado'] = str(value) if value is not None else ''
                    else:
                        normalized_dict[key] = value
                
                # Garantir que valores None sejam tratados
                for key, value in normalized_dict.items():
                    if value is None:
                        normalized_dict[key] = ''
                
                resultados.append(normalized_dict)
            
            return resultados
        finally:
            _safe_close_cursor(cursor)
            _safe_close_connection(conn)
    except Exception as e:
        print(f"Erro ao obter alertas ativos: {e}")
        return []


def obter_estatisticas_recentes():
    """
    Retorna estatísticas recentes do sistema
    """
    try:
        conn = _get_db_connection()
        cursor = None
        try:
            cursor = conn.cursor()
            # Usar query direta já que a view pode não existir
            # Retornar estatísticas básicas
            stats = []
            
            cursor.execute("SELECT COUNT(*) FROM dbo.Asteroide")
            stats.append({
                'Metrica': 'Total_Asteroides',
                'Valor': cursor.fetchone()[0],
                'Data_Atualizacao': None,
                'Descricao': 'Total de asteroides na base de dados'
            })
            
            cursor.execute("SELECT COUNT(*) FROM dbo.Asteroide WHERE neo = 'Y'")
            stats.append({
                'Metrica': 'Total_NEOs',
                'Valor': cursor.fetchone()[0],
                'Data_Atualizacao': None,
                'Descricao': 'Total de Near-Earth Objects'
            })
            
            cursor.execute("SELECT COUNT(*) FROM dbo.Alerta WHERE estado_ativo = 1")
            stats.append({
                'Metrica': 'Alertas_Ativos',
                'Valor': cursor.fetchone()[0],
                'Data_Atualizacao': None,
                'Descricao': 'Total de alertas ativos'
            })
            
            return stats
        finally:
            _safe_close_cursor(cursor)
            _safe_close_connection(conn)
    except Exception as e:
        print(f"Erro ao obter estatísticas recentes: {e}")
        return []
