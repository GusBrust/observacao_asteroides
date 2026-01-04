import tkinter as tk
from tkinter import ttk, messagebox
import threading
from app.tabs.base_tab import BaseTab


class ViewsTab(BaseTab):
    """Aba de views da base de dados"""
    
    def __init__(self, notebook, app):
        super().__init__(notebook, app)
        self.create_frame("Views")
        self._setup_ui()
    
    def _setup_ui(self):
        """Configura a interface da aba"""
        # Frame superior com seleção de view
        top_frame = ttk.Frame(self.frame)
        top_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(top_frame, text="Views da Base de Dados",
                 font=("Arial", 14, "bold")).pack(side=tk.LEFT)
        
        # Seleção de view
        select_frame = ttk.Frame(top_frame)
        select_frame.pack(side=tk.RIGHT)
        
        tk.Label(select_frame, text="View:").pack(side=tk.LEFT, padx=5)
        self.combo_views = ttk.Combobox(select_frame,
                                        values=[
                                            "Próximos 5 Asteroides", "Alertas Ativos", "Estatísticas Recentes"],
                                        state="readonly", width=25)
        self.combo_views.set("Próximos 5 Asteroides")
        self.combo_views.pack(side=tk.LEFT, padx=5)
        self.combo_views.bind("<<ComboboxSelected>>",
                              lambda e: self.atualizar())
        
        tk.Button(select_frame, text="Atualizar", command=self.atualizar,
                  width=10).pack(side=tk.LEFT, padx=5)
        
        # Frame para conteúdo
        content_frame = tk.Frame(self.frame)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Treeview para mostrar dados
        self.tree_views = ttk.Treeview(
            content_frame, show="headings", height=25)
        
        # Scrollbars
        scrollbar_y = ttk.Scrollbar(
            content_frame, orient=tk.VERTICAL, command=self.tree_views.yview)
        scrollbar_x = ttk.Scrollbar(
            content_frame, orient=tk.HORIZONTAL, command=self.tree_views.xview)
        self.tree_views.configure(
            yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.tree_views.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
    
    def atualizar(self):
        """Carrega a view selecionada"""
        if self.loading:
            return
        
        self.loading = True
        self.show_loading(True)
        
        def load_in_thread():
            try:
                view_selecionada = self.combo_views.get()
                from app import backend
                
                dados = []
                if view_selecionada == "Próximos 5 Asteroides":
                    dados = backend.obter_proximos_asteroides()
                elif view_selecionada == "Alertas Ativos":
                    dados = backend.obter_alertas_ativos()
                elif view_selecionada == "Estatísticas Recentes":
                    dados = backend.obter_estatisticas_recentes()
                
                # Atualizar UI na thread principal
                self.app.root.after(
                    0, lambda: self._atualizar_treeview(dados))
            except Exception as e:
                import traceback
                error_msg = f"Erro ao carregar view: {str(e)}"
                print(f"Erro: {error_msg}")
                print(traceback.format_exc())
                self.app.root.after(0, lambda: self._mostrar_erro(error_msg))
        
        threading.Thread(target=load_in_thread, daemon=True).start()
    
    def _atualizar_treeview(self, dados):
        """Atualiza o treeview na thread principal"""
        try:
            # Limpar treeview
            for item in self.tree_views.get_children():
                self.tree_views.delete(item)
            
            # Limpar colunas existentes
            if self.tree_views['columns']:
                for col in self.tree_views['columns']:
                    self.tree_views.heading(col, text="")
                    self.tree_views.column(col, width=0)
            
            if dados:
                colunas = list(dados[0].keys())
                self.tree_views['columns'] = colunas
                for col in colunas:
                    self.tree_views.heading(col, text=col)
                    self.tree_views.column(col, width=150)
                
                for row in dados:
                    valores = [str(row.get(col, '')) for col in colunas]
                    self.tree_views.insert("", tk.END, values=valores)
        finally:
            self.loading = False
            self.show_loading(False)
    
    def _mostrar_erro(self, error_msg):
        """Mostra erro na thread principal"""
        try:
            messagebox.showerror(
                "Erro", f"{error_msg}\n\nVerifique a conexão com a base de dados e se as views existem.")
        except:
            pass
        finally:
            self.loading = False
            self.show_loading(False)
