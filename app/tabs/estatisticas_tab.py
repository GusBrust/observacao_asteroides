import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
from app.tabs.base_tab import BaseTab


class EstatisticasTab(BaseTab):
    """Aba de estatísticas detalhadas"""
    
    def __init__(self, notebook, app):
        super().__init__(notebook, app)
        self.create_frame("Estatísticas")
        self._setup_ui()
    
    def _setup_ui(self):
        """Configura a interface da aba"""
        tk.Label(self.frame, text="Estatísticas Detalhadas",
                 font=("Arial", 14, "bold")).pack(pady=10)
        
        # Área de texto para mostrar estatísticas
        self.text_estatisticas = scrolledtext.ScrolledText(
            self.frame, width=80, height=30, font=("Courier", 10))
        self.text_estatisticas.pack(
            fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Button(self.frame, text="Atualizar Estatísticas", 
                  command=self.atualizar, width=15).pack(pady=10)
    
    def atualizar(self):
        """Atualiza as estatísticas"""
        if self.loading:
            return
        
        self.loading = True
        self.show_loading(True)
        
        def load_in_thread():
            try:
                from app import backend
                stats = backend.obter_estatisticas()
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
            self.text_estatisticas.delete(1.0, tk.END)
            
            if stats:
                texto = "=== ESTATÍSTICAS DO SISTEMA ===\n\n"
                texto += f"Total de Asteroides: {stats.get('total_asteroides', 0)}\n"
                texto += f"NEOs: {stats.get('total_neos', 0)}\n"
                texto += f"PHAs: {stats.get('total_phas', 0)}\n"
                texto += f"Total de Alertas: {stats.get('total_alertas', 0)}\n"
                texto += f"Observações: {stats.get('total_observacoes', 0)}\n"
                texto += f"Órbitas: {stats.get('total_orbitas', 0)}\n\n"
                
                if stats.get('alertas_por_prioridade'):
                    texto += "=== ALERTAS POR PRIORIDADE ===\n"
                    try:
                        for prioridade, quantidade in stats['alertas_por_prioridade'].items():
                            texto += f"{prioridade}: {quantidade}\n"
                    except:
                        pass
            else:
                texto = "=== ESTATÍSTICAS DO SISTEMA ===\n\n"
                texto += "Não foi possível carregar as estatísticas.\n"
                texto += "Verifique a conexão com a base de dados.\n"
            
            self.text_estatisticas.insert(1.0, texto)
        finally:
            self.loading = False
            self.show_loading(False)
    
    def _mostrar_erro(self, error_msg):
        """Mostra erro na thread principal"""
        try:
            self.text_estatisticas.delete(1.0, tk.END)
            self.text_estatisticas.insert(
                1.0, f"ERRO: {error_msg}\n\nVerifique a conexão com a base de dados.")
            messagebox.showerror(
                "Erro", f"{error_msg}\n\nVerifique a conexão com a base de dados.")
        except:
            pass
        finally:
            self.loading = False
            self.show_loading(False)
