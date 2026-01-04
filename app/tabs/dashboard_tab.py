import tkinter as tk
from tkinter import ttk, messagebox
import threading
from app.tabs.base_tab import BaseTab


class DashboardTab(BaseTab):
    """Aba Dashboard com estatísticas gerais"""
    
    def __init__(self, notebook, app):
        super().__init__(notebook, app)
        self.create_frame("Dashboard")
        self.stats_labels = {}
        self._setup_ui()
    
    def _setup_ui(self):
        """Configura a interface da aba"""
        # Título
        titulo = tk.Label(self.frame, text="Dashboard - Sistema de Monitorização de NEOs",
                          font=("Arial", 16, "bold"))
        titulo.pack(pady=10)
        
        # Frame para estatísticas
        stats_frame = ttk.LabelFrame(
            self.frame, text="Estatísticas Gerais", padding=10)
        stats_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        stats_info = [
            ("Total de Asteroides", "total_asteroides"),
            ("NEOs", "total_neos"),
            ("PHAs", "total_phas"),
            ("Total de Alertas", "total_alertas"),
            ("Observações", "total_observacoes"),
            ("Órbitas", "total_orbitas")
        ]
        
        stats_grid = ttk.Frame(stats_frame)
        stats_grid.pack(fill=tk.BOTH, expand=True)
        
        for i, (label_text, key) in enumerate(stats_info):
            row = i // 3
            col = i % 3
            
            frame_stat = ttk.Frame(stats_grid)
            frame_stat.grid(row=row, column=col, padx=10, pady=10, sticky="ew")
            
            label = tk.Label(frame_stat, text=label_text, font=("Arial", 10))
            label.pack()
            
            value_label = tk.Label(frame_stat, text="0", font=("Arial", 16, "bold"),
                                   foreground="blue")
            value_label.pack()
            
            self.stats_labels[key] = value_label
        
        # Botão para atualizar
        btn_atualizar = tk.Button(self.frame, text="Atualizar Estatísticas",
                                  command=self.atualizar)
        btn_atualizar.pack(pady=10)
    
    def atualizar(self):
        """Atualiza as estatísticas do dashboard"""
        if self.loading:
            return
        
        self.loading = True
        self.show_loading(True)
        
        def load_in_thread():
            try:
                from app.backend import obter_estatisticas
                stats = obter_estatisticas()
                
                self.app.root.after(0, lambda: self._atualizar_ui(stats))
            except Exception as e:
                import traceback
                error_msg = f"Erro ao carregar estatísticas: {str(e)}"
                print(f"Erro: {error_msg}")
                print(traceback.format_exc())
                self.app.root.after(0, lambda: self._mostrar_erro(error_msg))
        
        threading.Thread(target=load_in_thread, daemon=True).start()
    
    def _atualizar_ui(self, stats):
        """Atualiza a UI na thread principal"""
        try:
            if stats:
                for key, label in self.stats_labels.items():
                    value = stats.get(key, 0)
                    label.config(text=str(value))
            else:
                for key, label in self.stats_labels.items():
                    label.config(text="0")
        finally:
            self.loading = False
            self.show_loading(False)
    
    def _mostrar_erro(self, error_msg):
        """Mostra erro na thread principal"""
        try:
            messagebox.showerror(
                "Erro", f"{error_msg}\n\nVerifique a conexão com a base de dados.")
        except:
            pass
        finally:
            self.loading = False
            self.show_loading(False)
