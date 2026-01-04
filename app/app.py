import tkinter as tk
from tkinter import ttk, messagebox
import os
import sys

# Adicionar o diretório raiz ao path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from app.tabs.conexao_tab import ConexaoTab
from app.tabs.sql_tab import SQLTab
from app.db.connection_Manager import ConnectionManager

class NEOsApp:
    """Aplicação principal de monitorização de NEOs"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Monitorização de NEOs")
        self.root.geometry("1200x700")
        self.loading = False
        
        # Gerenciador de conexão centralizado
        self.connection_manager = ConnectionManager()
        
        # Configurar backend para usar connection_manager
        import app.backend as backend_module
        backend_module.set_connection_manager(self.connection_manager)
        
        # Criar notebook (abas)
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Criar abas
        self.tabs = {}
        self._criar_abas()
    
    def _criar_abas(self):
        """Cria todas as abas da aplicação"""
        # Aba de Conexão (primeira)
        self.tabs['conexao'] = ConexaoTab(self.notebook, self)
        
        # Aba SQL
        self.tabs['sql'] = SQLTab(self.notebook, self)
        
        # Importar e criar outras abas dinamicamente
        try:
            from app.tabs.dashboard_tab import DashboardTab
            self.tabs['dashboard'] = DashboardTab(self.notebook, self)
        except ImportError:
            print("Aba Dashboard não disponível")
        
        try:
            from app.tabs.asteroides_tab import AsteroidesTab
            self.tabs['asteroides'] = AsteroidesTab(self.notebook, self)
        except ImportError:
            print("Aba Asteroides não disponível")
        
        try:
            from app.tabs.alertas_tab import AlertasTab
            self.tabs['alertas'] = AlertasTab(self.notebook, self)
        except ImportError:
            print("Aba Alertas não disponível")
        
        try:
            from app.tabs.observacoes_tab import ObservacoesTab
            self.tabs['observacoes'] = ObservacoesTab(self.notebook, self)
        except ImportError:
            print("Aba Observações não disponível")
        
        try:
            from app.tabs.estatisticas_tab import EstatisticasTab
            self.tabs['estatisticas'] = EstatisticasTab(self.notebook, self)
        except ImportError:
            print("Aba Estatísticas não disponível")
        
        try:
            from app.tabs.dicionario_tab import DicionarioTab
            self.tabs['dicionario'] = DicionarioTab(self.notebook, self)
        except ImportError:
            print("Aba Dicionário não disponível")
        
        try:
            from app.tabs.views_tab import ViewsTab
            self.tabs['views'] = ViewsTab(self.notebook, self)
        except ImportError:
            print("Aba Views não disponível")
    
    def _atualizar_dados(self):
        """Atualiza todos os dados das abas"""
        erros = []
        
        # Atualizar cada aba que tiver método de atualização
        for tab_name, tab in self.tabs.items():
            if hasattr(tab, 'atualizar'):
                try:
                    tab.atualizar()
                except Exception as e:
                    erros.append(f"{tab_name}: {str(e)}")
                    print(f"Erro ao atualizar {tab_name}: {e}")
        
        if erros:
            try:
                messagebox.showerror(
                    "Erros", f"Alguns dados não puderam ser atualizados:\n\n" + "\n".join(erros[:3]))
            except:
                pass
        else:
            try:
                messagebox.showinfo("Sucesso", "Dados atualizados com sucesso!")
            except:
                pass
