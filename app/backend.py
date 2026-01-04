from app.db.connection_Manager import ConnectionManager


# Variável global para armazenar connection_manager (opcional)
_connection_manager = None


def set_connection_manager(manager):
    """Define o connection_manager para usar conexão compartilhada"""
    global _connection_manager
    _connection_manager = manager


def _get_db_connection():
    """Obtém conexão - usa connection_manager se disponível"""
    if _connection_manager:
        if _connection_manager.is_connected:
            conn = _connection_manager.get_connection()
            if conn:
                return conn
        # Se não está conectado, não tentar conectar automaticamente
        # A conexão deve ser feita explicitamente na aba de Conexão
        raise Exception("Não há conexão ativa com a base de dados. Configure a conexão na aba 'Conexão' primeiro.")
    
    # Se não há connection_manager configurado, também não tentar conectar
    raise Exception("Gerenciador de conexão não configurado. Configure a conexão na aba 'Conexão' primeiro.")


# ==================== ASTERIODES ====================

def obter_asteroides():
    try:
        conn = _get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    Asteroide_ID, SPKID, Nome_Completo, Nome, Designacao, prefixo,
                    neo, pha, Diametro, Diametro_sigma, Albedo, Magnitude
                FROM dbo.Asteroide
                ORDER BY Nome_Completo
            """)
            
            columns = [column[0] for column in cursor.description]
            resultados = []
            for row in cursor.fetchall():
                resultados.append(dict(zip(columns, row)))
            
            return resultados
        finally:
            # Só fechar se não for do connection_manager
            if not (_connection_manager and _connection_manager.is_connected):
                cursor.close()
                conn.close()
    except Exception as e:
        print(f"Erro ao obter asteroides: {e}")
        return []


def obter_asteroide_por_id(asteroide_id):
    try:
        conn = _get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    Asteroide_ID, SPKID, Nome_Completo, Nome, Designacao, prefixo,
                    neo, pha, Diametro, Diametro_sigma, Albedo, Magnitude
                FROM dbo.Asteroide
                WHERE Asteroide_ID = ?
            """, (asteroide_id,))
            
            columns = [column[0] for column in cursor.description]
            row = cursor.fetchone()
            if row:
                return dict(zip(columns, row))
            return None
        finally:
            # Só fechar se não for do connection_manager
            if not (_connection_manager and _connection_manager.is_connected):
                if 'cursor' in locals():
                    cursor.close()
                if 'conn' in locals():
                    conn.close()
    except Exception as e:
        print(f"Erro ao obter asteroide: {e}")
        return None


def inserir_asteroide(dados):
    try:
        conn = _get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO dbo.Asteroide 
                (SPKID, Nome_Completo, Nome, Designacao, prefixo, neo, pha, 
                 Diametro, Diametro_sigma, Albedo, Magnitude)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                dados.get('SPKID'),
                dados.get('Nome_Completo'),
                dados.get('Nome'),
                dados.get('Designacao'),
                dados.get('prefixo'),
                dados.get('neo', 0),
                dados.get('pha', 0),
                dados.get('Diametro'),
                dados.get('Diametro_sigma'),
                dados.get('Albedo'),
                dados.get('Magnitude')
            ))
            conn.commit()
            return {"success": True, "message": "Asteroide inserido com sucesso"}
        finally:
            # Só fechar se não for do connection_manager
            if not (_connection_manager and _connection_manager.is_connected):
                if 'cursor' in locals():
                    cursor.close()
                if 'conn' in locals():
                    conn.close()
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
        try:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE dbo.Asteroide 
                SET SPKID = ?, Nome_Completo = ?, Nome = ?, Designacao = ?, 
                    prefixo = ?, neo = ?, pha = ?, Diametro = ?, Diametro_sigma = ?, 
                    Albedo = ?, Magnitude = ?
                WHERE Asteroide_ID = ?
            """, (
                dados.get('SPKID'),
                dados.get('Nome_Completo'),
                dados.get('Nome'),
                dados.get('Designacao'),
                dados.get('prefixo'),
                dados.get('neo', 0),
                dados.get('pha', 0),
                dados.get('Diametro'),
                dados.get('Diametro_sigma'),
                dados.get('Albedo'),
                dados.get('Magnitude'),
                asteroide_id
            ))
            conn.commit()
            return {"success": True, "message": "Asteroide atualizado com sucesso"}
        finally:
            # Só fechar se não for do connection_manager
            if not (_connection_manager and _connection_manager.is_connected):
                if 'cursor' in locals():
                    cursor.close()
                if 'conn' in locals():
                    conn.close()
    except Exception as e:
        return {"success": False, "message": f"Erro ao atualizar: {str(e)}"}


def deletar_asteroide(asteroide_id):
    try:
        conn = _get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM dbo.Asteroide WHERE Asteroide_ID = ?", (asteroide_id,))
            conn.commit()
            return {"success": True, "message": "Asteroide deletado com sucesso"}
        finally:
            # Só fechar se não for do connection_manager
            if not (_connection_manager and _connection_manager.is_connected):
                if 'cursor' in locals():
                    cursor.close()
                if 'conn' in locals():
                    conn.close()
    except Exception as e:
        return {"success": False, "message": f"Erro ao deletar: {str(e)}"}


# ==================== ALERTAS ====================

def obter_alertas():
    try:
        conn = _get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    a.Nivel_Alerta_ID, a.Descricao, a.Data_Geracao, a.Estado, a.Nivel_Classificacao,
                    ast.Nome_Completo as Asteroide_Nome, ast.SPKID,
                    ta.Descricao as Tipo_Alerta_Descricao, ta.Nivel_Prioridade
                FROM dbo.Nivel_Alerta a
                INNER JOIN dbo.Asteroide ast ON a.Asteroide_ID = ast.Asteroide_ID
                INNER JOIN dbo.Tipo_Alerta ta ON a.Tipo_Alerta_ID = ta.Tipo_Alerta_ID
                ORDER BY a.Data_Geracao DESC
            """)
            
            columns = [column[0] for column in cursor.description]
            resultados = []
            for row in cursor.fetchall():
                resultados.append(dict(zip(columns, row)))
            
            return resultados
        finally:
            # Só fechar se não for do connection_manager
            if not (_connection_manager and _connection_manager.is_connected):
                if 'cursor' in locals():
                    cursor.close()
                if 'conn' in locals():
                    conn.close()
    except Exception as e:
        print(f"Erro ao obter alertas: {e}")
        return []


def obter_alertas_por_prioridade(prioridade):
    try:
        conn = _get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    a.Nivel_Alerta_ID, a.Descricao, a.Data_Geracao, a.Estado, a.Nivel_Classificacao,
                    ast.Nome_Completo as Asteroide_Nome, ast.SPKID,
                    ta.Descricao as Tipo_Alerta_Descricao, ta.Nivel_Prioridade
                FROM dbo.Nivel_Alerta a
                INNER JOIN dbo.Asteroide ast ON a.Asteroide_ID = ast.Asteroide_ID
                INNER JOIN dbo.Tipo_Alerta ta ON a.Tipo_Alerta_ID = ta.Tipo_Alerta_ID
                WHERE ta.Nivel_Prioridade = ?
                ORDER BY a.Data_Geracao DESC
            """, (prioridade,))
            
            columns = [column[0] for column in cursor.description]
            resultados = []
            for row in cursor.fetchall():
                resultados.append(dict(zip(columns, row)))
            
            return resultados
        finally:
            # Só fechar se não for do connection_manager
            if not (_connection_manager and _connection_manager.is_connected):
                if 'cursor' in locals():
                    cursor.close()
                if 'conn' in locals():
                    conn.close()
    except Exception as e:
        print(f"Erro ao obter alertas por prioridade: {e}")
        return []


# ==================== OBSERVAÇÕES ====================

def obter_observacoes():
    try:
        conn = _get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    o.Observacao_ID, o.Data_Observacao, o.Duracao, o.Modo,
                    ast.Nome_Completo as Asteroide_Nome,
                    astr.Nome as Astronomo_Nome,
                    e.Nome as Equipamento_Nome,
                    s.Nome as Software_Nome
                FROM dbo.Observacao o
                INNER JOIN dbo.Asteroide ast ON o.Asteroide_ID = ast.Asteroide_ID
                INNER JOIN dbo.Astronomo astr ON o.Astronomo_ID = astr.Astronomo_ID
                INNER JOIN dbo.Equipamento e ON o.Equipamento_ID = e.Equipamento_ID
                INNER JOIN dbo.Software s ON o.Software_ID = s.Software_ID
                ORDER BY o.Data_Observacao DESC
            """)
            
            columns = [column[0] for column in cursor.description]
            resultados = []
            for row in cursor.fetchall():
                resultados.append(dict(zip(columns, row)))
            
            return resultados
        finally:
            # Só fechar se não for do connection_manager
            if not (_connection_manager and _connection_manager.is_connected):
                if 'cursor' in locals():
                    cursor.close()
                if 'conn' in locals():
                    conn.close()
    except Exception as e:
        print(f"Erro ao obter observações: {e}")
        return []


# ==================== ESTATÍSTICAS ====================

def obter_estatisticas():
    try:
        stats = {}
        conn = _get_db_connection()

        try:
            cursor = conn.cursor()
            
            # Total de asteroides
            cursor.execute("SELECT COUNT(*) as total FROM dbo.Asteroide")
            stats['total_asteroides'] = cursor.fetchone()[0]
            
            # Total de NEOs
            cursor.execute("SELECT COUNT(*) as total FROM dbo.Asteroide WHERE neo = 1")
            stats['total_neos'] = cursor.fetchone()[0]
            
            # Total de PHAs (Potentially Hazardous Asteroids)
            cursor.execute("SELECT COUNT(*) as total FROM dbo.Asteroide WHERE pha = 1")
            stats['total_phas'] = cursor.fetchone()[0]
            
            # Total de alertas
            cursor.execute("SELECT COUNT(*) as total FROM dbo.Nivel_Alerta")
            stats['total_alertas'] = cursor.fetchone()[0]
            
            # Alertas por prioridade
            cursor.execute("""
                SELECT ta.Nivel_Prioridade, COUNT(*) as total
                FROM dbo.Nivel_Alerta a
                INNER JOIN dbo.Tipo_Alerta ta ON a.Tipo_Alerta_ID = ta.Tipo_Alerta_ID
                GROUP BY ta.Nivel_Prioridade
            """)
            stats['alertas_por_prioridade'] = {row[0]: row[1] for row in cursor.fetchall()}
            
            # Total de observações
            cursor.execute("SELECT COUNT(*) as total FROM dbo.Observacao")
            stats['total_observacoes'] = cursor.fetchone()[0]
            
            # Total de órbitas
            cursor.execute("SELECT COUNT(*) as total FROM dbo.Orbita")
            stats['total_orbitas'] = cursor.fetchone()[0]
            
            return stats
        finally:
            # Só fechar se não for do connection_manager
            if not (_connection_manager and _connection_manager.is_connected):
                if 'cursor' in locals():
                    cursor.close()
                if 'conn' in locals():
                    conn.close()
    except Exception as e:
        print(f"Erro ao obter estatísticas: {e}")
        return {}


# ==================== OUTRAS ENTIDADES ====================

def obter_astronomos():
    try:
        conn = _get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT Astronomo_ID, Nome, Afiliacao, Email FROM dbo.Astronomo ORDER BY Nome")
            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
        finally:
            # Só fechar se não for do connection_manager
            if not (_connection_manager and _connection_manager.is_connected):
                if 'cursor' in locals():
                    cursor.close()
                if 'conn' in locals():
                    conn.close()
    except Exception as e:
        print(f"Erro ao obter astrónomos: {e}")
        return []


def obter_centros_observacao():
    try:
        conn = _get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT Centro_ID, Nome, Localizacao, Pais FROM dbo.Centro_Observacao ORDER BY Nome")
            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
        finally:
            # Só fechar se não for do connection_manager
            if not (_connection_manager and _connection_manager.is_connected):
                if 'cursor' in locals():
                    cursor.close()
                if 'conn' in locals():
                    conn.close()
    except Exception as e:
        print(f"Erro ao obter centros: {e}")
        return []


def obter_equipamentos():
    try:
        conn = _get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT Equipamento_ID, Nome, tipo, Especificacoes FROM dbo.Equipamento ORDER BY Nome")
            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
        finally:
            # Só fechar se não for do connection_manager
            if not (_connection_manager and _connection_manager.is_connected):
                if 'cursor' in locals():
                    cursor.close()
                if 'conn' in locals():
                    conn.close()
    except Exception as e:
        print(f"Erro ao obter equipamentos: {e}")
        return []


def obter_softwares():
    try:
        conn = _get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT Software_ID, Nome, Versao, Fornecedor FROM dbo.Software ORDER BY Nome")
            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
        finally:
            # Só fechar se não for do connection_manager
            if not (_connection_manager and _connection_manager.is_connected):
                if 'cursor' in locals():
                    cursor.close()
                if 'conn' in locals():
                    conn.close()
    except Exception as e:
        print(f"Erro ao obter softwares: {e}")
        return []


# ==================== VIEWS ====================

def obter_proximos_asteroides():
    """
    Retorna os próximos 5 asteroides que vão passar perto da Terra
    Esta função deve usar uma view da base de dados
    """
    try:
        conn = _get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT TOP 5
                    Asteroide_ID, Nome_Completo, Nome, SPKID,
                    Diametro, moid_ld, Data_Proxima_Abordagem
                FROM dbo.VW_Proximos_Asteroides
                ORDER BY Data_Proxima_Abordagem ASC
            """)
            
            columns = [column[0] for column in cursor.description]
            resultados = []
            for row in cursor.fetchall():
                resultados.append(dict(zip(columns, row)))
            
            return resultados
        finally:
            # Só fechar se não for do connection_manager
            if not (_connection_manager and _connection_manager.is_connected):
                if 'cursor' in locals():
                    cursor.close()
                if 'conn' in locals():
                    conn.close()
    except Exception as e:
        print(f"Erro ao obter próximos asteroides: {e}")
        return []


def obter_alertas_ativos():
    """
    Retorna todos os alertas ativos
    Esta função deve usar uma view da base de dados
    """
    try:
        conn = _get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    Alerta_ID, Data_Geracao, Asteroide_Nome, SPKID,
                    Descricao, Tipo_Alerta_Descricao, Nivel_Prioridade, Estado
                FROM dbo.VW_Alertas_Ativos
                ORDER BY Data_Geracao DESC
            """)
            
            columns = [column[0] for column in cursor.description]
            resultados = []
            for row in cursor.fetchall():
                resultados.append(dict(zip(columns, row)))
            
            return resultados
        finally:
            # Só fechar se não for do connection_manager
            if not (_connection_manager and _connection_manager.is_connected):
                if 'cursor' in locals():
                    cursor.close()
                if 'conn' in locals():
                    conn.close()
    except Exception as e:
        print(f"Erro ao obter alertas ativos: {e}")
        return []


def obter_estatisticas_recentes():
    """
    Retorna estatísticas recentes do sistema
    Esta função deve usar uma view da base de dados
    """
    try:
        conn = _get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    Metrica, Valor, Data_Atualizacao, Descricao
                FROM dbo.VW_Estatisticas_Recentes
                ORDER BY Data_Atualizacao DESC
            """)
            
            columns = [column[0] for column in cursor.description]
            resultados = []
            for row in cursor.fetchall():
                resultados.append(dict(zip(columns, row)))
            
            return resultados
        finally:
            # Só fechar se não for do connection_manager
            if not (_connection_manager and _connection_manager.is_connected):
                if 'cursor' in locals():
                    cursor.close()
                if 'conn' in locals():
                    conn.close()
    except Exception as e:
        print(f"Erro ao obter estatísticas recentes: {e}")
        return []
