import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import os
import threading
from datetime import datetime
from app.tabs.base_tab import BaseTab

class SQLTab(BaseTab):
    """Aba para executar queries SQL"""
    
    def __init__(self, notebook, app):
        super().__init__(notebook, app)
        self.create_frame("SQL")
        self._setup_ui()
    
    def _setup_ui(self):
        """Configura a interface da aba"""
        # Título
        titulo = tk.Label(self.frame, text="Editor SQL", 
                         font=("Arial", 16, "bold"))
        titulo.pack(pady=10)
        
        # Frame principal
        main_frame = ttk.Frame(self.frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Frame para o editor SQL
        sql_frame = ttk.LabelFrame(main_frame, text="SQL Query", padding=5)
        sql_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.sql_text = scrolledtext.ScrolledText(sql_frame, 
                                                  height=15, 
                                                  font=("Consolas", 10),
                                                  wrap=tk.NONE)
        self.sql_text.pack(fill=tk.BOTH, expand=True)
        self.sql_text.insert("1.0", "-- Digite sua query SQL aqui\n-- Exemplo: SELECT * FROM Asteroide")
        
        # Frame para botões
        botoes_frame = ttk.Frame(main_frame)
        botoes_frame.pack(fill=tk.X, pady=5)
        
        btn_formatar = tk.Button(botoes_frame, text="Formatar SQL", 
                                command=self._formatar_sql, 
                                bg="#FF9800", fg="white",
                                font=("Arial", 10, "bold"), padx=15, pady=5)
        btn_formatar.pack(side=tk.LEFT, padx=5)
        
        btn_executar = tk.Button(botoes_frame, text="▶ Executar Query", 
                                command=self._executar_query, 
                                bg="#4CAF50", fg="white",
                                font=("Arial", 10, "bold"), padx=15, pady=5)
        btn_executar.pack(side=tk.LEFT, padx=5)
        
        btn_limpar = tk.Button(botoes_frame, text="Limpar", 
                              command=self._limpar, 
                              bg="#757575", fg="white",
                              font=("Arial", 10, "bold"), padx=15, pady=5)
        btn_limpar.pack(side=tk.LEFT, padx=5)
        
        btn_guardar = tk.Button(botoes_frame, text="Guardar Script + Output", 
                               command=self._guardar_script_output, 
                               bg="#2196F3", fg="white",
                               font=("Arial", 10, "bold"), padx=15, pady=5)
        btn_guardar.pack(side=tk.LEFT, padx=5)
        
        # Frame para o output
        output_frame = ttk.LabelFrame(main_frame, text="Output", padding=5)
        output_frame.pack(fill=tk.BOTH, expand=True)
        
        self.sql_output = scrolledtext.ScrolledText(output_frame, 
                                                    height=15, 
                                                    font=("Consolas", 9),
                                                    wrap=tk.WORD,
                                                    state=tk.DISABLED,
                                                    bg="#f5f5f5")
        self.sql_output.pack(fill=tk.BOTH, expand=True)
    
    def _validar_seguranca_query(self, query):
        """
        Valida se a query é segura para executar.
        Retorna (is_safe, warning_message, requires_confirmation)
        """
        import re
        
        # Remover comentários para análise mais precisa
        query_sem_comentarios = re.sub(r'--.*?$', '', query, flags=re.MULTILINE)
        query_sem_comentarios = re.sub(r'/\*.*?\*/', '', query_sem_comentarios, flags=re.DOTALL)
        query_upper = query_sem_comentarios.upper().strip()
        
        # Palavras-chave perigosas que devem ser BLOQUEADAS completamente
        palavras_bloqueadas = [
            (r'\bDROP\s+DATABASE\b', 'DROP DATABASE'),
            (r'\bDROP\s+SCHEMA\b', 'DROP SCHEMA'),
            (r'\bSHUTDOWN\b', 'SHUTDOWN'),
            (r'\bKILL\b', 'KILL'),
            (r'\bDBCC\b', 'DBCC'),
            (r'\bBACKUP\s+DATABASE\b', 'BACKUP DATABASE'),
            (r'\bRESTORE\s+DATABASE\b', 'RESTORE DATABASE'),
        ]
        
        for pattern, nome in palavras_bloqueadas:
            if re.search(pattern, query_upper):
                return False, f"❌ Query BLOQUEADA por segurança!\n\nOperação perigosa detectada: '{nome}'\n\nEsta operação não é permitida para proteger a integridade da base de dados.", False
        
        # Operações que requerem CONFIRMAÇÃO explícita
        operacoes_perigosas = [
            (r'\bDROP\s+TABLE\b', 'DROP TABLE', 'Esta operação irá DELETAR permanentemente uma tabela e todos os seus dados!'),
            (r'\bTRUNCATE\s+TABLE\b', 'TRUNCATE TABLE', 'Esta operação irá DELETAR todos os registros da tabela permanentemente!'),
            (r'\bALTER\s+TABLE\b', 'ALTER TABLE', 'Esta operação pode modificar a estrutura da tabela.'),
            (r'\bALTER\s+DATABASE\b', 'ALTER DATABASE', 'Esta operação pode modificar a estrutura da base de dados.'),
            (r'\bCREATE\s+PROCEDURE\b', 'CREATE PROCEDURE', 'Esta operação criará uma stored procedure.'),
            (r'\bDROP\s+PROCEDURE\b', 'DROP PROCEDURE', 'Esta operação irá deletar uma stored procedure.'),
            (r'\bCREATE\s+FUNCTION\b', 'CREATE FUNCTION', 'Esta operação criará uma função.'),
            (r'\bDROP\s+FUNCTION\b', 'DROP FUNCTION', 'Esta operação irá deletar uma função.'),
            (r'\bCREATE\s+TRIGGER\b', 'CREATE TRIGGER', 'Esta operação criará um trigger.'),
            (r'\bDROP\s+TRIGGER\b', 'DROP TRIGGER', 'Esta operação irá deletar um trigger.'),
            (r'\bCREATE\s+INDEX\b', 'CREATE INDEX', 'Esta operação criará um índice.'),
            (r'\bDROP\s+INDEX\b', 'DROP INDEX', 'Esta operação irá deletar um índice.'),
            (r'\bEXEC\b', 'EXEC/EXECUTE', 'Esta operação executará uma stored procedure.'),
            (r'\bEXECUTE\b', 'EXEC/EXECUTE', 'Esta operação executará uma stored procedure.'),
        ]
        
        for pattern, nome, descricao in operacoes_perigosas:
            if re.search(pattern, query_upper):
                return True, f"⚠️ ATENÇÃO: Operação Potencialmente Perigosa!\n\nOperação: {nome}\n{descricao}\n\nTem CERTEZA que deseja continuar?", True
        
        # Verificar DELETE sem WHERE (muito perigoso!)
        if re.search(r'\bDELETE\s+FROM\b', query_upper):
            # Verificar se tem WHERE na query
            # Dividir query em partes para verificar se DELETE e WHERE estão na mesma "sentença"
            partes = re.split(r'[;]', query_upper)
            for parte in partes:
                if re.search(r'\bDELETE\s+FROM\b', parte):
                    if not re.search(r'\bWHERE\b', parte):
                        return True, f"⚠️⚠️⚠️ ATENÇÃO CRÍTICA ⚠️⚠️⚠️\n\nDELETE sem cláusula WHERE detectado!\n\nEsta operação irá DELETAR TODOS os registros da tabela!\n\nEsta é uma operação IRREVERSÍVEL que pode causar perda total de dados!\n\nTem ABSOLUTA CERTEZA que deseja continuar?", True
        
        # Verificar UPDATE sem WHERE (também perigoso)
        if re.search(r'\bUPDATE\b', query_upper):
            partes = re.split(r'[;]', query_upper)
            for parte in partes:
                if re.search(r'\bUPDATE\b', parte) and re.search(r'\bSET\b', parte):
                    if not re.search(r'\bWHERE\b', parte):
                        return True, f"⚠️⚠️ ATENÇÃO: UPDATE sem cláusula WHERE!\n\nEsta operação irá atualizar TODOS os registros da tabela!\n\nTem certeza que deseja continuar?", True
        
        return True, None, False
    
    def _formatar_sql(self):
        """Formata o código SQL no editor"""
        try:
            sql = self.sql_text.get("1.0", tk.END).strip()
            
            if not sql or sql.startswith("-- Digite sua query SQL"):
                messagebox.showwarning("Aviso", "Não há SQL para formatar!")
                return
            
            # Formatação básica de SQL
            sql_formatado = self._formatar_sql_texto(sql)
            
            # Substituir o texto formatado
            self.sql_text.delete("1.0", tk.END)
            self.sql_text.insert("1.0", sql_formatado)
            messagebox.showinfo("Sucesso", "SQL formatado com sucesso!")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao formatar SQL:\n{e}")
    
    def _formatar_sql_texto(self, sql):
        """Formata o texto SQL com indentação e palavras-chave em maiúsculas"""
        import re
        
        # Palavras-chave SQL para converter para maiúsculas
        keywords = [
            'SELECT', 'FROM', 'WHERE', 'JOIN', 'INNER', 'LEFT', 'RIGHT', 'FULL', 'OUTER',
            'INSERT', 'INTO', 'VALUES', 'UPDATE', 'SET', 'DELETE', 'DROP', 'CREATE',
            'ALTER', 'TABLE', 'DATABASE', 'INDEX', 'VIEW', 'PROCEDURE', 'FUNCTION',
            'TRIGGER', 'EXEC', 'EXECUTE', 'IF', 'ELSE', 'BEGIN', 'END', 'WHILE',
            'FOR', 'CASE', 'WHEN', 'THEN', 'ORDER', 'BY', 'GROUP', 'HAVING',
            'UNION', 'ALL', 'DISTINCT', 'TOP', 'AS', 'ON', 'AND', 'OR', 'NOT',
            'IN', 'EXISTS', 'LIKE', 'BETWEEN', 'IS', 'NULL', 'COUNT', 'SUM',
            'AVG', 'MAX', 'MIN', 'CAST', 'CONVERT', 'TRUNCATE', 'COMMIT',
            'ROLLBACK', 'TRANSACTION', 'GRANT', 'REVOKE', 'DENY'
        ]
        
        # Dividir em linhas preservando linhas vazias
        linhas_originais = sql.split('\n')
        resultado = []
        indentacao = 0
        indent_size = 4
        
        for linha_original in linhas_originais:
            linha = linha_original.strip()
            
            # Preservar linhas vazias e comentários
            if not linha or linha.startswith('--'):
                resultado.append(linha_original.rstrip())
                continue
            
            # Converter palavras-chave para maiúsculas usando regex
            def upper_keyword(match):
                word = match.group(0)
                if word.upper() in keywords:
                    return word.upper()
                return word
            
            # Converter palavras-chave (case-insensitive, mas preservar strings)
            # Usar regex para encontrar palavras-chave SQL
            palavras = re.findall(r'\b\w+\b|[^\w\s]', linha)
            linha_formatada = linha
            
            for keyword in keywords:
                # Substituir palavra-chave preservando case de strings e identificadores
                pattern = r'\b' + re.escape(keyword) + r'\b'
                linha_formatada = re.sub(pattern, keyword, linha_formatada, flags=re.IGNORECASE)
            
            # Ajustar indentação baseado em palavras-chave
            linha_upper = linha_formatada.upper().strip()
            
            # Reduzir indentação antes de certas palavras
            if linha_upper.startswith('END') or linha_upper.startswith('ELSE'):
                indentacao = max(0, indentacao - 1)
            
            # Adicionar linha com indentação
            linha_final = ' ' * (indentacao * indent_size) + linha_formatada.strip()
            resultado.append(linha_final)
            
            # Aumentar indentação após certas palavras
            if any(kw in linha_upper for kw in ['BEGIN', 'IF ', 'CASE ', 'WHILE ', 'FOR ']):
                indentacao += 1
        
        return '\n'.join(resultado)
    
    def _executar_query(self):
        """Executa a query SQL usando a conexão ativa"""
        query = self.sql_text.get("1.0", tk.END).strip()
        
        if not query or query.startswith("-- Digite sua query SQL"):
            messagebox.showwarning("Aviso", "Digite uma query SQL para executar!")
            return
        
        # Verificar segurança da query
        is_safe, warning_msg, requires_confirmation = self._validar_seguranca_query(query)
        
        if not is_safe:
            messagebox.showerror("Query Bloqueada", 
                f"{warning_msg}\n\nEsta operação não é permitida por razões de segurança.")
            return
        
        if requires_confirmation:
            resposta = messagebox.askyesno("Confirmar Execução", 
                f"{warning_msg}\n\nDeseja continuar mesmo assim?")
            if not resposta:
                return
        
        # Verificar se há conexão ativa
        if not self.app.connection_manager.is_connected:
            messagebox.showwarning("Aviso", 
                "Não há conexão ativa!\nConfigure a conexão na aba Conexão primeiro.")
            return
        
        self.sql_output.config(state=tk.NORMAL)
        self.sql_output.delete("1.0", tk.END)
        self.sql_output.insert("1.0", "Executando query...\n")
        self.sql_output.config(state=tk.DISABLED)
        self.app.root.update()
        
        def executar():
            try:
                # Usar conexão do gerenciador
                conn = self.app.connection_manager.get_connection()
                if not conn:
                    raise Exception("Não há conexão ativa. Configure a conexão na aba Conexão primeiro.")
                
                cursor = conn.cursor()
                
                query_upper = query.upper().strip()
                is_select = query_upper.startswith('SELECT')
                
                if is_select:
                    cursor.execute(query)
                    results = cursor.fetchall()
                    columns = [column[0] for column in cursor.description] if cursor.description else []
                    
                    output_text = f"Query executada com sucesso!\n"
                    output_text += f"Linhas retornadas: {len(results)}\n"
                    output_text += f"{'='*80}\n\n"
                    
                    if columns:
                        header = " | ".join([f"{col:20}" for col in columns])
                        output_text += header + "\n"
                        output_text += "-" * len(header) + "\n"
                        
                        max_rows = 1000
                        for i, row in enumerate(results[:max_rows]):
                            row_str = " | ".join([f"{str(val):20}" for val in row])
                            output_text += row_str + "\n"
                        
                        if len(results) > max_rows:
                            output_text += f"\n... ({len(results) - max_rows} linhas omitidas)\n"
                    else:
                        output_text += "Nenhum resultado retornado.\n"
                else:
                    cursor.execute(query)
                    conn.commit()
                    rows_affected = cursor.rowcount
                    output_text = f"Query executada com sucesso!\n"
                    output_text += f"Linhas afetadas: {rows_affected}\n"
                
                cursor.close()
                # NÃO fechar a conexão - ela é compartilhada entre as abas
                
                self.app.root.after(0, lambda: self._atualizar_output(output_text))
                
            except Exception as e:
                error_msg = f"Erro ao executar query:\n{str(e)}"
                self.app.root.after(0, lambda: self._atualizar_output(error_msg, is_error=True))
        
        threading.Thread(target=executar, daemon=True).start()
    
    def _atualizar_output(self, texto, is_error=False):
        """Atualiza o output"""
        self.sql_output.config(state=tk.NORMAL)
        self.sql_output.delete("1.0", tk.END)
        if is_error:
            self.sql_output.insert("1.0", texto)
            self.sql_output.tag_add("error", "1.0", tk.END)
            self.sql_output.tag_config("error", foreground="red")
        else:
            self.sql_output.insert("1.0", texto)
        self.sql_output.config(state=tk.DISABLED)
    
    def _limpar(self):
        """Limpa os textboxes"""
        self.sql_text.delete("1.0", tk.END)
        self.sql_output.config(state=tk.NORMAL)
        self.sql_output.delete("1.0", tk.END)
        self.sql_output.config(state=tk.DISABLED)
    
    def _guardar_script_output(self):
        """Guarda o script e output em arquivo"""
        try:
            script = self.sql_text.get("1.0", tk.END)
            output = self.sql_output.get("1.0", tk.END)
            
            if not script.strip():
                messagebox.showwarning("Aviso", "Não há script para salvar!")
                return
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("SQL files", "*.sql"), ("All files", "*.*")],
                title="Guardar Script + Output"
            )
            
            if filename:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write("="*80 + "\n")
                    f.write("SQL SCRIPT + OUTPUT\n")
                    f.write(f"Data/Hora: {timestamp}\n")
                    f.write("="*80 + "\n\n")
                    f.write("SCRIPT SQL:\n")
                    f.write("-"*80 + "\n")
                    f.write(script)
                    f.write("\n" + "="*80 + "\n\n")
                    f.write("OUTPUT:\n")
                    f.write("-"*80 + "\n")
                    f.write(output)
                    f.write("\n" + "="*80 + "\n")
                
                messagebox.showinfo("Sucesso", f"Script e output salvos em:\n{filename}")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao guardar arquivo:\n{str(e)}")
