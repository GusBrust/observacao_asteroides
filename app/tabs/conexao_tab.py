
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import json
import threading
from app.tabs.base_tab import BaseTab
from app.utils.helpers import get_env_config


class ConexaoTab(BaseTab):
    """Aba para configuração de conexão com a base de dados"""
    
    def __init__(self, notebook, app):
        super().__init__(notebook, app)
        self.create_frame("Conexão")
        self._setup_ui()
        self._load_from_env()
    
    def _setup_ui(self):
        """Configura a interface da aba"""
        # Título
        titulo = tk.Label(self.frame, text="Configuração de Conexão com a Base de Dados",
                          font=("Arial", 16, "bold"))
        titulo.pack(pady=10)
        
        # Frame principal com scroll
        canvas = tk.Canvas(self.frame)
        scrollbar = ttk.Scrollbar(self.frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Frame para campos de configuração
        config_frame = ttk.LabelFrame(
            scrollable_frame, text="Parâmetros de Conexão", padding=15)
        config_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Variáveis para os campos
        config = get_env_config()
        self.conn_servidor = tk.StringVar(value=config['servidor'])
        self.conn_porta = tk.StringVar(value=config['porta'])
        self.conn_utilizador = tk.StringVar(value=config['utilizador'])
        self.conn_password = tk.StringVar(value=config['password'])
        self.conn_base_dados = tk.StringVar(value=config['base_dados'])
        
        # Campos de entrada
        campos = [
            ("Servidor:", self.conn_servidor, "IP/Nome do servidor"),
            ("Porta (opcional):", self.conn_porta, "padrão: 1433"),
            ("Utilizador:", self.conn_utilizador, "Nome de utilizador"),
            ("Password:", self.conn_password, "Password do utilizador"),
            ("Base de Dados:", self.conn_base_dados, "Nome da base de dados"),
        ]
        
        self.conn_entries = {}
        for i, campo_info in enumerate(campos):
            label_text, var, hint = campo_info
            entry = tk.Entry(config_frame, textvariable=var, width=50)
            
            label = tk.Label(config_frame, text=label_text, width=20, anchor='w')
            label.grid(row=i, column=0, padx=5, pady=5, sticky='w')
            entry.grid(row=i, column=1, padx=5, pady=5, sticky='ew')
            
            hint_label = tk.Label(config_frame, text=hint, font=("Arial", 8),
                                  foreground="gray", anchor='w')
            hint_label.grid(row=i, column=2, padx=5, pady=5, sticky='w')
            
            self.conn_entries[label_text] = entry
        
        config_frame.columnconfigure(1, weight=1)
        
        # Frame para botões
        botoes_frame = ttk.Frame(scrollable_frame)
        botoes_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Botões
        btn_testar = tk.Button(botoes_frame, text="🔍 Conectar",
                               command=self._testar_conexao, bg="#4CAF50", fg="white",
                               font=("Arial", 10, "bold"), padx=10, pady=5)
        btn_testar.pack(side=tk.LEFT, padx=5)
        
        btn_salvar = tk.Button(botoes_frame, text="Salvar Configuração",
                               command=self._salvar_configuracao, bg="#2196F3", fg="white",
                               font=("Arial", 10, "bold"), padx=10, pady=5)
        btn_salvar.pack(side=tk.LEFT, padx=5)
        
        btn_carregar = tk.Button(botoes_frame, text="Carregar Configuração",
                                 command=self._carregar_configuracao, bg="#FF9800", fg="white",
                                 font=("Arial", 10, "bold"), padx=10, pady=5)
        btn_carregar.pack(side=tk.LEFT, padx=5)
        
        btn_aplicar = tk.Button(botoes_frame, text="✅ Aplicar ao .env",
                                command=self._aplicar_ao_env, bg="#9C27B0", fg="white",
                                font=("Arial", 10, "bold"), padx=10, pady=5)
        btn_aplicar.pack(side=tk.LEFT, padx=5)
        
        # Status da conexão
        self.conn_status_label = tk.Label(scrollable_frame, text="Status: Não conectado",
                                          font=("Arial", 10), fg="gray")
        self.conn_status_label.pack(pady=10)
        
        # Pack canvas e scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def _testar_conexao(self):
        """Testa e estabelece a conexão com os parâmetros fornecidos"""
        servidor = self.conn_servidor.get()
        porta_str = self.conn_porta.get()
        utilizador = self.conn_utilizador.get()
        password = self.conn_password.get()
        base_dados = self.conn_base_dados.get()
        
        try:
            porta = int(porta_str) if porta_str else 1433
        except ValueError:
            porta = 1433
        
        if not servidor or not utilizador or not password or not base_dados:
            messagebox.showwarning("Aviso", "Preencha todos os campos obrigatórios!")
            return
        
        def testar():
            try:
                # Atualizar status na thread principal
                self.app.root.after(0, lambda: self.conn_status_label.config(
                    text="Status: Testando conexão...", fg="orange"))
                
                # Usar o gerenciador de conexão da aplicação
                self.app.connection_manager.connect(
                    servidor, porta, utilizador, password, base_dados
                )
                
                # Verificar se a conexão foi estabelecida com sucesso
                # O connect() já testa a conexão, então se chegou aqui, está OK
                if not self.app.connection_manager.is_connected:
                    raise Exception("Conexão não foi marcada como ativa")
                
                # Obter a conexão para confirmar
                conn = self.app.connection_manager.get_connection()
                if not conn:
                    raise Exception("Não foi possível obter a conexão após estabelecimento")
                
                # Atualizar status na UI (thread principal)
                self.app.root.after(0, lambda: self.conn_status_label.config(
                    text="Status: ✅ Conexão estabelecida e ativa!", fg="green"))
                
                # Mostrar mensagem de sucesso (thread principal)
                self.app.root.after(0, lambda: messagebox.showinfo("Sucesso", 
                    "Conexão estabelecida com sucesso!\nA conexão está ativa para todas as abas."))
                
                # Atualizar todas as abas que têm método atualizar
                # Adicionar pequeno delay para garantir que a conexão está totalmente pronta
                def atualizar_abas():
                    import time
                    time.sleep(0.5)  # Pequeno delay para garantir sincronização
                    
                    # Verificar novamente se ainda está conectado
                    if not self.app.connection_manager.is_connected:
                        print("Conexão perdida antes de atualizar abas")
                        return
                    
                    # Coletar abas para atualizar
                    abas_para_atualizar = []
                    for tab_name, tab in self.app.tabs.items():
                        if hasattr(tab, 'atualizar') and tab_name != 'conexao':
                            abas_para_atualizar.append((tab_name, tab))
                    
                    # Atualizar cada aba na thread principal usando after()
                    def atualizar_uma_aba(tab_name, tab, index):
                        try:
                            # Verificar conexão antes de cada atualização
                            if self.app.connection_manager.is_connected:
                                tab.atualizar()
                                print(f"✓ Aba {tab_name} atualizada")
                            else:
                                print(f"Pulando atualização de {tab_name}: conexão perdida")
                        except Exception as e:
                            # Não mostrar erros ao atualizar abas após conexão
                            # Apenas logar para debug
                            print(f"Erro ao atualizar {tab_name}: {e}")
                            import traceback
                            traceback.print_exc()
                        
                        # Agendar próxima atualização se houver mais abas
                        # Aumentar delay para evitar conflitos de conexão (300ms entre cada)
                        if index + 1 < len(abas_para_atualizar):
                            next_tab_name, next_tab = abas_para_atualizar[index + 1]
                            self.app.root.after(300 * (index + 1), 
                                lambda tn=next_tab_name, t=next_tab, i=index+1: atualizar_uma_aba(tn, t, i))
                    
                    # Iniciar atualização da primeira aba
                    if abas_para_atualizar:
                        first_tab_name, first_tab = abas_para_atualizar[0]
                        self.app.root.after(0, 
                            lambda tn=first_tab_name, t=first_tab, i=0: atualizar_uma_aba(tn, t, i))
                
                # Atualizar abas em thread separada para não travar UI
                threading.Thread(target=atualizar_abas, daemon=True).start()
                    
            except Exception as e:
                self.app.connection_manager.disconnect()
                # Atualizar status na thread principal
                self.app.root.after(0, lambda: self.conn_status_label.config(
                    text=f"Status: ❌ Erro na conexão", fg="red"))
                # Mostrar erro apenas uma vez
                error_msg = str(e)
                # Evitar mostrar múltiplos erros iguais
                if "Já existe uma tentativa" not in error_msg:
                    self.app.root.after(0, lambda: messagebox.showerror("Erro", f"Erro ao conectar:\n{error_msg}"))
        
        threading.Thread(target=testar, daemon=True).start()
    
    def _salvar_configuracao(self):
        """Salva a configuração atual em um arquivo JSON"""
        try:
            config = {
                'servidor': self.conn_servidor.get(),
                'porta': self.conn_porta.get(),
                'utilizador': self.conn_utilizador.get(),
                'password': self.conn_password.get(),
                'base_dados': self.conn_base_dados.get(),
            }
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                title="Salvar Configuração"
            )
            
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=4, ensure_ascii=False)
                messagebox.showinfo("Sucesso", f"Configuração salva em:\n{filename}")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar configuração:\n{str(e)}")
    
    def _carregar_configuracao(self):
        """Carrega uma configuração de um arquivo JSON"""
        try:
            filename = filedialog.askopenfilename(
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                title="Carregar Configuração"
            )
            
            if filename:
                with open(filename, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                self.conn_servidor.set(config.get('servidor', ''))
                self.conn_porta.set(config.get('porta', '1433'))
                self.conn_utilizador.set(config.get('utilizador', ''))
                self.conn_password.set(config.get('password', ''))
                self.conn_base_dados.set(config.get('base_dados', ''))
                
                messagebox.showinfo("Sucesso", f"Configuração carregada de:\n{filename}")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar configuração:\n{str(e)}")
    
    def _aplicar_ao_env(self):
        """Aplica a configuração atual ao arquivo .env"""
        try:
            # Obter caminho do projeto raiz
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            env_path = os.path.join(project_root, '.env')
            
            # Ler .env existente ou criar novo
            env_vars = {}
            if os.path.exists(env_path):
                with open(env_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#') and '=' in line:
                            key, value = line.split('=', 1)
                            env_vars[key.strip()] = value.strip()
            
            # Atualizar com valores do formulário
            env_vars['DB_SERVER'] = self.conn_servidor.get()
            env_vars['DB_PORT'] = self.conn_porta.get()
            env_vars['DB_USER'] = self.conn_utilizador.get()
            env_vars['DB_PASSWORD'] = self.conn_password.get()
            env_vars['DB_NAME'] = self.conn_base_dados.get()
            
            # Escrever .env
            with open(env_path, 'w', encoding='utf-8') as f:
                f.write("# Configuração de Conexão SQL Server\n")
                f.write("# Gerado automaticamente pela aplicação\n\n")
                for key, value in env_vars.items():
                    f.write(f"{key}={value}\n")
            
            messagebox.showinfo("Sucesso", f"Configuração aplicada ao arquivo .env:\n{env_path}")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao aplicar configuração:\n{str(e)}")
    
    def _load_from_env(self):
        """Carrega configuração do arquivo .env"""
        try:
            from dotenv import load_dotenv
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            env_path = os.path.join(project_root, '.env')
            
            if os.path.exists(env_path):
                load_dotenv(env_path)
                
                if os.getenv('DB_SERVER'):
                    self.conn_servidor.set(os.getenv('DB_SERVER'))
                if os.getenv('DB_PORT'):
                    self.conn_porta.set(os.getenv('DB_PORT'))
                if os.getenv('DB_USER'):
                    self.conn_utilizador.set(os.getenv('DB_USER'))
                if os.getenv('DB_PASSWORD'):
                    self.conn_password.set(os.getenv('DB_PASSWORD'))
                if os.getenv('DB_NAME'):
                    self.conn_base_dados.set(os.getenv('DB_NAME'))
        except Exception as e:
            print(f"Erro ao carregar do .env: {e}")
