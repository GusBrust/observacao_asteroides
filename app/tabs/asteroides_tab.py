import tkinter as tk
from tkinter import ttk, messagebox
import threading
from app.tabs.base_tab import BaseTab


class AsteroidesTab(BaseTab):
    """Aba de gestão de asteroides"""
    
    def __init__(self, notebook, app):
        super().__init__(notebook, app)
        self.create_frame("Asteroides")
        self._setup_ui()
    
    def _setup_ui(self):
        """Configura a interface da aba"""
        # Frame superior com botões
        top_frame = ttk.Frame(self.frame)
        top_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(top_frame, text="Gestão de Asteroides",
                 font=("Arial", 14, "bold")).pack(side=tk.LEFT)
        
        btn_frame = ttk.Frame(top_frame)
        btn_frame.pack(side=tk.RIGHT)
        
        tk.Button(btn_frame, text="Adicionar", command=self._adicionar,
                  width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Editar", command=self._editar,
                  width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Deletar", command=self._deletar,
                  width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Atualizar", command=self.atualizar,
                  width=12).pack(side=tk.LEFT, padx=5)
        
        # Treeview para lista de asteroides
        columns = ("ID", "Nome Completo", "Nome", "SPKID",
                   "NEO", "PHA", "Diâmetro", "Magnitude")
        self.tree_asteroides = ttk.Treeview(
            self.frame, columns=columns, show="headings", height=20)
        
        # Configurar colunas
        for col in columns:
            self.tree_asteroides.heading(col, text=col)
        
        self.tree_asteroides.column("ID", width=50)
        self.tree_asteroides.column("Nome Completo", width=200)
        self.tree_asteroides.column("Nome", width=150)
        self.tree_asteroides.column("SPKID", width=100)
        self.tree_asteroides.column("NEO", width=60)
        self.tree_asteroides.column("PHA", width=60)
        self.tree_asteroides.column("Diâmetro", width=100)
        self.tree_asteroides.column("Magnitude", width=100)
        
        # Scrollbars
        scrollbar_y = ttk.Scrollbar(
            self.frame, orient=tk.VERTICAL, command=self.tree_asteroides.yview)
        scrollbar_x = ttk.Scrollbar(
            self.frame, orient=tk.HORIZONTAL, command=self.tree_asteroides.xview)
        self.tree_asteroides.configure(
            yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.tree_asteroides.pack(
            side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0), pady=10)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y, pady=10)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X, padx=10)
    
    def atualizar(self):
        """Atualiza a lista de asteroides"""
        if self.loading:
            return
        
        self.loading = True
        self.show_loading(True)
        
        def load_in_thread():
            try:
                from app.backend import obter_asteroides
                asteroides = obter_asteroides()
                self.app.root.after(
                    0, lambda: self._atualizar_treeview(asteroides))
            except Exception as e:
                import traceback
                error_msg = f"Erro ao carregar asteroides: {str(e)}"
                print(f"Erro: {error_msg}")
                print(traceback.format_exc())
                self.app.root.after(0, lambda: self._mostrar_erro(error_msg))
        
        threading.Thread(target=load_in_thread, daemon=True).start()
    
    def _atualizar_treeview(self, asteroides):
        """Atualiza o treeview na thread principal"""
        try:
            for item in self.tree_asteroides.get_children():
                self.tree_asteroides.delete(item)
            
            if asteroides:
                for ast in asteroides:
                    try:
                        # Os dados já vêm convertidos do backend
                        self.tree_asteroides.insert("", tk.END, values=(
                            ast.get('Asteroide_ID', ''),
                            ast.get('Nome_Completo', ''),
                            ast.get('Nome', ''),
                            ast.get('SPKID', ''),
                            'Sim' if ast.get('neo') == 1 else 'Não',  # neo já é INT 0/1
                            'Sim' if ast.get('pha') == 1 else 'Não',  # pha já é INT 0/1
                            ast.get('Diametro', ''),
                            ast.get('Magnitude', '')
                        ))
                    except Exception as e2:
                        print(f"Erro ao processar asteroide: {e2}")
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
    
    def _adicionar(self):
        """Abre uma janela para adicionar um novo asteroide"""
        # Criar a nova janela top-level para adicionar asteroide
        top = tk.Toplevel(self.app.root)
        top.title("Adicionar Asteroide")
        top.transient(self.app.root)
        top.grab_set()
        top.geometry("400x350")
        
        frm = ttk.Frame(top, padding=15)
        frm.pack(fill=tk.BOTH, expand=True)
        
        # Campos de entrada
        ttk.Label(frm, text="Nome Completo:").grid(row=0, column=0, sticky="e", padx=5, pady=4)
        entry_nome_completo = ttk.Entry(frm, width=30)
        entry_nome_completo.grid(row=0, column=1, pady=4)
        
        ttk.Label(frm, text="Nome:").grid(row=1, column=0, sticky="e", padx=5, pady=4)
        entry_nome = ttk.Entry(frm, width=30)
        entry_nome.grid(row=1, column=1, pady=4)
        
        ttk.Label(frm, text="SPKID:").grid(row=2, column=0, sticky="e", padx=5, pady=4)
        entry_spkid = ttk.Entry(frm, width=30)
        entry_spkid.grid(row=2, column=1, pady=4)
        
        ttk.Label(frm, text="Designação:").grid(row=3, column=0, sticky="e", padx=5, pady=4)
        entry_designacao = ttk.Entry(frm, width=30)
        entry_designacao.grid(row=3, column=1, pady=4)
        
        ttk.Label(frm, text="Prefixo:").grid(row=4, column=0, sticky="e", padx=5, pady=4)
        entry_prefixo = ttk.Entry(frm, width=30)
        entry_prefixo.grid(row=4, column=1, pady=4)
        
        ttk.Label(frm, text="NEO:").grid(row=5, column=0, sticky="e", padx=5, pady=4)
        var_neo = tk.BooleanVar()
        check_neo = ttk.Checkbutton(frm, variable=var_neo)
        check_neo.grid(row=5, column=1, sticky="w", pady=4)
        
        ttk.Label(frm, text="PHA:").grid(row=6, column=0, sticky="e", padx=5, pady=4)
        var_pha = tk.BooleanVar()
        check_pha = ttk.Checkbutton(frm, variable=var_pha)
        check_pha.grid(row=6, column=1, sticky="w", pady=4)
        
        ttk.Label(frm, text="Diâmetro (km):").grid(row=7, column=0, sticky="e", padx=5, pady=4)
        entry_diametro = ttk.Entry(frm, width=15)
        entry_diametro.grid(row=7, column=1, pady=4, sticky="w")
        
        ttk.Label(frm, text="Diâmetro Sigma (km):").grid(row=8, column=0, sticky="e", padx=5, pady=4)
        entry_diametro_sigma = ttk.Entry(frm, width=15)
        entry_diametro_sigma.grid(row=8, column=1, pady=4, sticky="w")
        
        ttk.Label(frm, text="Albedo:").grid(row=9, column=0, sticky="e", padx=5, pady=4)
        entry_albedo = ttk.Entry(frm, width=15)
        entry_albedo.grid(row=9, column=1, pady=4, sticky="w")
        
        ttk.Label(frm, text="Magnitude:").grid(row=10, column=0, sticky="e", padx=5, pady=4)
        entry_magnitude = ttk.Entry(frm, width=15)
        entry_magnitude.grid(row=10, column=1, pady=4, sticky="w")
        
        def salvar():
            """Função interna para salvar o asteroide"""
            # Coleta os dados dos campos
            valores = {
                "SPKID": entry_spkid.get().strip(),
                "Nome_Completo": entry_nome_completo.get().strip(),
                "Nome": entry_nome.get().strip() or None,
                "Designacao": entry_designacao.get().strip() or None,
                "prefixo": entry_prefixo.get().strip() or None,
                "neo": 1 if var_neo.get() else 0,
                "pha": 1 if var_pha.get() else 0,
                "Diametro": entry_diametro.get().strip() or None,
                "Diametro_sigma": entry_diametro_sigma.get().strip() or None,
                "Albedo": entry_albedo.get().strip() or None,
                "Magnitude": entry_magnitude.get().strip() or None
            }
            
            # Validações básicas
            if not valores["Nome_Completo"]:
                messagebox.showwarning("Aviso", "Preencha o Nome Completo.")
                return
            if not valores["SPKID"]:
                messagebox.showwarning("Aviso", "Preencha o SPKID.")
                return
            
            # Converter valores numéricos
            try:
                if valores["Diametro"]:
                    valores["Diametro"] = float(valores["Diametro"])
                if valores["Diametro_sigma"]:
                    valores["Diametro_sigma"] = float(valores["Diametro_sigma"])
                if valores["Albedo"]:
                    valores["Albedo"] = float(valores["Albedo"])
                if valores["Magnitude"]:
                    valores["Magnitude"] = float(valores["Magnitude"])
            except ValueError:
                messagebox.showerror("Erro", "Valores numéricos inválidos (Diâmetro, Albedo, Magnitude).")
                return
            
            # Salvar em thread separada para não travar a UI
            def salvar_thread():
                try:
                    from app.backend import inserir_asteroide
                    resultado = inserir_asteroide(valores)
                    
                    if resultado.get("success"):
                        self.app.root.after(0, lambda: messagebox.showinfo("Sucesso", resultado.get("message", "Asteroide adicionado com sucesso!")))
                        self.app.root.after(0, lambda: top.destroy())
                        self.app.root.after(0, lambda: self.atualizar())
                    else:
                        self.app.root.after(0, lambda: messagebox.showerror("Erro", resultado.get("message", "Erro ao adicionar asteroide.")))
                except Exception as e:
                    import traceback
                    print(traceback.format_exc())
                    self.app.root.after(0, lambda: messagebox.showerror("Erro", f"Erro ao adicionar asteroide:\n{e}"))
            
            threading.Thread(target=salvar_thread, daemon=True).start()
        
        # Botões
        btn_frame = ttk.Frame(frm)
        btn_frame.grid(row=11, column=0, columnspan=2, pady=15)
        
        btn_salvar = ttk.Button(btn_frame, text="Salvar", command=salvar)
        btn_salvar.pack(side=tk.LEFT, padx=5)
        
        btn_cancelar = ttk.Button(btn_frame, text="Cancelar", command=top.destroy)
        btn_cancelar.pack(side=tk.LEFT, padx=5)
        
        # Bind Enter para salvar
        top.bind("<Return>", lambda event: salvar())
        
        # Focar no primeiro campo
        entry_nome_completo.focus()
    
    def _editar(self):
        selecionado = self.tree_asteroides.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um asteroide para editar")
            return
        
        # Obter o ID do asteroide selecionado (primeira coluna)
        item = self.tree_asteroides.item(selecionado[0])
        asteroide_id = item['values'][0]  # ID está na primeira coluna
        
        if not asteroide_id:
            messagebox.showerror("Erro", "Não foi possível obter o ID do asteroide.")
            return
        
        try:
            from app.backend import editar_asteroide_ui
            resultado = editar_asteroide_ui(asteroide_id, parent=self.app.root)
            if resultado:
                self.atualizar()
        except Exception as e:
            import traceback
            print(traceback.format_exc())
            messagebox.showerror("Erro", f"Erro ao editar asteroide:\n{e}")

    def _deletar(self):
        selecionado = self.tree_asteroides.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um asteroide para deletar")
            return
        
        # Obter o ID do asteroide selecionado (primeira coluna)
        item = self.tree_asteroides.item(selecionado[0])
        asteroide_id = item['values'][0]  # ID está na primeira coluna
        
        if not asteroide_id:
            messagebox.showerror("Erro", "Não foi possível obter o ID do asteroide.")
            return
        
        if messagebox.askyesno("Confirmar", "Tem certeza que deseja deletar este asteroide?"):
            def deletar_thread():
                try:
                    from app.backend import deletar_asteroide
                    resultado = deletar_asteroide(asteroide_id)
                    
                    if resultado.get("success"):
                        self.app.root.after(0, lambda: messagebox.showinfo("Sucesso", resultado.get("message", "Asteroide deletado com sucesso!")))
                        self.app.root.after(0, lambda: self.atualizar())
                    else:
                        self.app.root.after(0, lambda: messagebox.showerror("Erro", resultado.get("message", "Erro ao deletar asteroide.")))
                except Exception as e:
                    import traceback
                    print(traceback.format_exc())
                    self.app.root.after(0, lambda: messagebox.showerror("Erro", f"Erro ao deletar asteroide:\n{e}"))
            
            threading.Thread(target=deletar_thread, daemon=True).start()
