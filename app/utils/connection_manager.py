"""
Gerenciador centralizado de conexão com a base de dados
"""
import os
import sys

# Adicionar o diretório raiz ao path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)


class ConnectionManager:
    """Gerenciador de conexão com a base de dados"""
    
    def __init__(self):
        self.connection = None
        self.connection_params = None
        self.is_connected = False
    
    def connect(self, servidor, porta, utilizador, password, base_dados):
        """
        Estabelece conexão com a base de dados
        
        Args:
            servidor: Nome/IP do servidor
            porta: Porta do servidor
            utilizador: Nome de utilizador
            password: Password
            base_dados: Nome da base de dados
            
        Returns:
            bool: True se conectado com sucesso, False caso contrário
        """
        try:
            # Importar de db/connection.py na raiz
            from db.connection import get_connection
            
            # Fechar conexão anterior se existir
            if self.connection:
                try:
                    self.connection.close()
                except:
                    pass
            
            # Converter porta
            try:
                porta_int = int(porta) if porta else 1433
            except ValueError:
                porta_int = 1433
            
            # Estabelecer nova conexão
            self.connection = get_connection(servidor, porta_int, utilizador, password, base_dados)
            self.connection_params = {
                'servidor': servidor,
                'porta': porta_int,
                'utilizador': utilizador,
                'password': password,
                'base_dados': base_dados
            }
            self.is_connected = True
            return True
        except Exception as e:
            self.is_connected = False
            self.connection = None
            self.connection_params = None
            raise e
    
    def get_connection(self):
        """
        Retorna a conexão ativa
        
        Returns:
            Connection: Objeto de conexão ou None se não conectado
        """
        if self.is_connected and self.connection:
            try:
                # Testar se a conexão ainda está ativa
                cursor = self.connection.cursor()
                cursor.execute("SELECT 1")
                cursor.close()
                return self.connection
            except:
                # Conexão perdida, resetar
                self.is_connected = False
                self.connection = None
                return None
        return None
    
    def disconnect(self):
        """Fecha a conexão"""
        if self.connection:
            try:
                self.connection.close()
            except:
                pass
        self.connection = None
        self.connection_params = None
        self.is_connected = False
    
    def get_connection_params(self):
        """Retorna os parâmetros da conexão atual"""
        return self.connection_params.copy() if self.connection_params else None
