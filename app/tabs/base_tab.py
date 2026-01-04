"""
Classe base para todas as abas da aplicação
"""
import tkinter as tk
from tkinter import ttk


class BaseTab:
    """Classe base para todas as abas"""
    
    def __init__(self, notebook, app):
        """
        Args:
            notebook: Widget ttk.Notebook
            app: Instância da aplicação principal (NEOsApp)
        """
        self.notebook = notebook
        self.app = app
        self.frame = None
        self.loading = False
    
    def create_frame(self, text):
        """Cria o frame da aba"""
        self.frame = ttk.Frame(self.notebook)
        self.notebook.add(self.frame, text=text, padding=10)
        return self.frame
    
    def show_loading(self, show=True):
        """Mostra/esconde cursor de carregamento"""
        try:
            if show:
                # Tentar usar cursor "wait", se não funcionar usar alternativas
                try:
                    self.app.root.config(cursor="wait")
                except tk.TclError:
                    # Tentar alternativas comuns
                    try:
                        self.app.root.config(cursor="watch")
                    except tk.TclError:
                        # Se nenhum funcionar, usar cursor padrão de espera
                        try:
                            self.app.root.config(cursor="clock")
                        except tk.TclError:
                            # Se nada funcionar, não alterar o cursor
                            pass
                self.loading = True
            else:
                self.app.root.config(cursor="")
                self.loading = False
        except Exception:
            # Se houver qualquer erro, apenas atualizar o estado
            self.loading = show
