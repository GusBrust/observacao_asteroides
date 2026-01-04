import tkinter as tk
from tkinter import ttk, messagebox
import threading
from app.tabs.base_tab import BaseTab
from app.utils.helpers import format_date


class ObservacoesTab(BaseTab):
    """Aba de observações realizadas"""
    
    def __init__(self, notebook, app):
        super().__init__(notebook, app)
        self.create_frame("Observações")
        self._setup_ui()
    
    def _setup_ui(self):
        """Configura a interface da aba"""
        tk.Label(self.frame, text="Observações Realizadas",
                 font=("Arial", 14, "bold")).pack(pady=10)
        
        # Treeview
        columns = ("Data", "Asteroide", "Astrónomo",
                   "Equipamento", "Software", "Duração", "Modo")
        self.tree_observacoes = ttk.Treeview(
            self.frame, columns=columns, show="headings", height=20)
        
        for col in columns:
            self.tree_observacoes.heading(col, text=col)
            self.tree_observacoes.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(
            self.frame, orient=tk.VERTICAL, command=self.tree_observacoes.yview)
        self.tree_observacoes.configure(yscrollcommand=scrollbar.set)
        
        self.tree_observacoes.pack(
            side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=10)
        
        tk.Button(self.frame, text="Atualizar", command=self.atualizar,
                  width=12).pack(pady=10)
    
    def atualizar(self):
        """Atualiza a lista de observações"""
        if self.loading:
            return
        
        self.loading = True
        self.show_loading(True)
        
        def load_in_thread():
            try:
                from app.backend import obter_observacoes
                observacoes = obter_observacoes()
                self.app.root.after(
                    0, lambda: self._atualizar_treeview(observacoes))
            except Exception as e:
                import traceback
                error_msg = f"Erro ao carregar observações: {str(e)}"
                print(f"Erro: {error_msg}")
                print(traceback.format_exc())
                self.app.root.after(0, lambda: self._mostrar_erro(error_msg))
        
        threading.Thread(target=load_in_thread, daemon=True).start()
    
    def _atualizar_treeview(self, observacoes):
        """Atualiza o treeview na thread principal"""
        try:
            for item in self.tree_observacoes.get_children():
                self.tree_observacoes.delete(item)
            
            if observacoes:
                for obs in observacoes:
                    try:
                        data_str = format_date(obs.get('Data_Observacao', ''))
                        
                        self.tree_observacoes.insert("", tk.END, values=(
                            data_str,
                            obs.get('Asteroide_Nome', ''),
                            obs.get('Astronomo_Nome', ''),
                            obs.get('Equipamento_Nome', ''),
                            obs.get('Software_Nome', ''),
                            obs.get('Duracao', ''),
                            obs.get('Modo', '')
                        ))
                    except Exception as e2:
                        print(f"Erro ao processar observação: {e2}")
                        continue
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
