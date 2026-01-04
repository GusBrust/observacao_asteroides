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
        
        # Treeview - colunas conforme dados retornados pela base de dados
        columns = ("Data", "Asteroide", "Astrónomo",
                   "Equipamento", "Software", "Nº Observações", "Modo")
        self.tree_observacoes = ttk.Treeview(
            self.frame, columns=columns, show="headings", height=20)
        
        # Configurar larguras apropriadas para cada coluna
        col_widths = {
            "Data": 120,
            "Asteroide": 200,
            "Astrónomo": 150,
            "Equipamento": 150,
            "Software": 150,
            "Nº Observações": 120,
            "Modo": 100
        }
        
        for col in columns:
            self.tree_observacoes.heading(col, text=col)
            self.tree_observacoes.column(col, width=col_widths.get(col, 120))
        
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
                if observacoes:
                    print(f"Primeira observação: {observacoes[0]}")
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
                print(f"Processando {len(observacoes)} observações para exibição")
                for idx, obs in enumerate(observacoes):
                    try:
                        # Debug: mostrar primeira observação completa
                        if idx == 0:
                            print(f"DEBUG - Primeira observação completa: {obs}")
                        
                        # Formatar data
                        data_value = obs.get('Data_Observacao')
                        if data_value:
                            try:
                                data_str = format_date(data_value)
                            except Exception as e:
                                print(f"Erro ao formatar data: {e}, valor: {data_value}")
                                data_str = str(data_value) if data_value else ''
                        else:
                            data_str = ''
                        
                        # Obter valores diretamente do dicionário
                        asteroide = obs.get('Asteroide_Nome', '')
                        astronomo = obs.get('Astronomo_Nome', '')
                        equipamento = obs.get('Equipamento_Nome', '')
                        software = obs.get('Software_Nome', '')
                        duracao = obs.get('Duracao', 0)
                        modo = obs.get('Modo', '')
                        
                        # Converter tudo para string, tratando None
                        asteroide = str(asteroide) if asteroide is not None else ''
                        astronomo = str(astronomo) if astronomo is not None else ''
                        equipamento = str(equipamento) if equipamento is not None else ''
                        software = str(software) if software is not None else ''
                        duracao = str(duracao) if duracao is not None else '0'
                        modo = str(modo) if modo is not None else ''
                        
                        # Debug: mostrar valores antes de inserir
                        if idx == 0:
                            print(f"DEBUG - Valores a inserir: data={data_str}, asteroide={asteroide}, astronomo={astronomo}")
                        
                        self.tree_observacoes.insert("", tk.END, values=(
                            data_str,
                            asteroide,
                            astronomo,
                            equipamento,
                            software,
                            duracao,
                            modo
                        ))
                    except Exception as e2:
                        print(f"Erro ao processar observação {idx}: {e2}")
                        import traceback
                        traceback.print_exc()
                        print(f"Dados da observação: {obs}")
                        continue
                print(f"✓ {len(observacoes)} observações exibidas na tabela")
            else:
                print("Nenhuma observação encontrada na base de dados")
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
