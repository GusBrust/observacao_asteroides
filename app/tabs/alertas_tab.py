import tkinter as tk
from tkinter import ttk, messagebox
import threading
from app.tabs.base_tab import BaseTab
from app.utils.helpers import format_date


class AlertasTab(BaseTab):
    """Aba de alertas do sistema"""
    
    def __init__(self, notebook, app):
        super().__init__(notebook, app)
        self.create_frame("Alertas")
        self._setup_ui()
    
    def _setup_ui(self):
        """Configura a interface da aba"""
        # Frame superior
        top_frame = ttk.Frame(self.frame)
        top_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(top_frame, text="Alertas do Sistema",
                 font=("Arial", 14, "bold")).pack(side=tk.LEFT)
        
        # Filtros
        filter_frame = ttk.Frame(top_frame)
        filter_frame.pack(side=tk.RIGHT)
        
        tk.Label(filter_frame, text="Prioridade:").pack(side=tk.LEFT, padx=5)
        self.filter_prioridade = ttk.Combobox(filter_frame, values=["Todos", "Alta", "Média", "Baixa"],
                                              state="readonly", width=10)
        self.filter_prioridade.set("Todos")
        self.filter_prioridade.pack(side=tk.LEFT, padx=5)
        self.filter_prioridade.bind(
            "<<ComboboxSelected>>", lambda e: self.atualizar())
        
        tk.Button(filter_frame, text="Atualizar", command=self.atualizar,
                  width=10).pack(side=tk.LEFT, padx=5)
        
        # Treeview para alertas
        columns = ("Data", "Asteroide", "Descrição",
                   "Tipo", "Prioridade", "Estado")
        self.tree_alertas = ttk.Treeview(
            self.frame, columns=columns, show="headings", height=20)
        
        for col in columns:
            self.tree_alertas.heading(col, text=col)
            self.tree_alertas.column(col, width=150)
        
        scrollbar = ttk.Scrollbar(
            self.frame, orient=tk.VERTICAL, command=self.tree_alertas.yview)
        self.tree_alertas.configure(yscrollcommand=scrollbar.set)
        
        self.tree_alertas.pack(side=tk.LEFT, fill=tk.BOTH,
                               expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=10)
    
    def atualizar(self):
        """Atualiza a lista de alertas"""
        if self.loading:
            return
        
        self.loading = True
        self.show_loading(True)
        
        def load_in_thread():
            try:
                from app import backend
                filtro = self.filter_prioridade.get() if hasattr(
                    self, 'filter_prioridade') else "Todos"
                
                if filtro == "Todos":
                    alertas = backend.obter_alertas()
                else:
                    # Passar o texto da prioridade diretamente
                    alertas = backend.obter_alertas_por_prioridade(filtro)
                
                self.app.root.after(
                    0, lambda: self._atualizar_treeview(alertas))
            except Exception as e:
                import traceback
                error_msg = f"Erro ao carregar alertas: {str(e)}"
                print(f"Erro: {error_msg}")
                print(traceback.format_exc())
                self.app.root.after(0, lambda: self._mostrar_erro(error_msg))
        
        threading.Thread(target=load_in_thread, daemon=True).start()
    
    def _atualizar_treeview(self, alertas):
        """Atualiza o treeview na thread principal"""
        try:
            for item in self.tree_alertas.get_children():
                self.tree_alertas.delete(item)
            
            if alertas:
                print(f"Carregando {len(alertas)} alertas...")  # Debug
                for alerta in alertas:
                    try:
                        data_str = format_date(alerta.get('Data_Geracao', ''))
                        
                        # Obter nome do asteroide ou SPKID como fallback
                        asteroide_nome = alerta.get('Asteroide_Nome', '') or alerta.get('SPKID', 'N/A')
                        
                        # Obter prioridade (pode ser número ou texto)
                        prioridade = alerta.get('Nivel_Prioridade', '')
                        if isinstance(prioridade, (int, float)):
                            prioridade_str = f"Nível {int(prioridade)}"
                        else:
                            prioridade_str = str(prioridade) if prioridade else 'N/A'
                        
                        self.tree_alertas.insert("", tk.END, values=(
                            data_str,
                            asteroide_nome,
                            alerta.get('Descricao', 'N/A'),
                            alerta.get('Tipo_Alerta_Descricao', 'N/A'),
                            prioridade_str,
                            alerta.get('Estado', 'N/A')
                        ))
                    except Exception as e2:
                        print(f"Erro ao processar alerta: {e2}")
                        import traceback
                        traceback.print_exc()
                        continue
            else:
                print("Nenhum alerta encontrado na base de dados")  # Debug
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
