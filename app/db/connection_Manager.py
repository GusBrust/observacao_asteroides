from json import load
import pypyodbc
import os
import sys
import threading
from dotenv import load_dotenv

# Adicionar o diretório raiz ao path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)
load_dotenv()

class ConnectionManager:
    """Gerenciador de conexão com a base de dados"""

    def __init__(self):
        self.connection = None
        self.connection_params = None
        self.is_connected = False
        self.is_connecting = False  # Flag para evitar múltiplas tentativas simultâneas
        self._lock = threading.Lock()  # Lock para thread-safety
    
    def connect(self, servidor=None, porta=None, utilizador=None, password=None, base_de_dados=None):
        """
        Estabelece conexão com a base de dados
        
        Args:
            servidor: Nome/IP do servidor
            porta: Porta do servidor
            utilizador: Nome do utilizador
            password: Password do utilizador
            base_de_dados: Nome da base de dados
        """
        # Verificar se já está conectando para evitar múltiplas tentativas simultâneas
        with self._lock:
            if self.is_connecting:
                raise Exception("Já existe uma tentativa de conexão em andamento. Aguarde...")
            
            # Se já está conectado, retornar conexão existente
            if self.is_connected and self.connection:
                try:
                    cursor = self.connection.cursor()
                    cursor.execute("SELECT 1")
                    cursor.close()
                    return self.connection
                except:
                    # Conexão perdida, continuar para reconectar
                    self.is_connected = False
                    self.connection = None
            
            self.is_connecting = True
        
        try:
            servidor = servidor or os.getenv('DB_SERVER')
            porta = porta or os.getenv('DB_PORT', '1433')
            utilizador = utilizador or os.getenv('DB_USER')
            password = password or os.getenv('DB_PASSWORD')
            base_de_dados = base_de_dados or os.getenv('DB_NAME')
            driver = os.getenv('DB_DRIVER', 'ODBC Driver 18 for SQL Server')
            encrypt = os.getenv('DB_ENCRYPT', 'yes')
            trust_cert = os.getenv('DB_TRUST_SERVER_CERTIFICATE', 'yes')
            timeout = os.getenv('DB_TIMEOUT', '2')
            
            if porta and porta != 1433:
                server_str = f"{servidor},{porta}"
            else:
                server_str = servidor

            connection_string = (
                f"DRIVER={{{driver}}};"
                f"SERVER={server_str};"
                f"DATABASE={base_de_dados};"
                f"UID={utilizador};"
                f"PWD={password};"
                f"Encrypt={encrypt};"
                f"TrustServerCertificate={trust_cert};"
                f"Connection Timeout={timeout};"
            )
            
            self.connection = pypyodbc.connect(connection_string)
            self.is_connected = True
            self.connection_params = {
                'servidor': servidor,
                'porta': porta,
                'utilizador': utilizador,
                'password': password,
                'base_de_dados': base_de_dados
            }
            return self.connection
        except pypyodbc.Error as e:
            self.is_connected = False
            self.connection = None
            self.connection_params = None
            error_msg = f"Erro de conexão SQL Server:\n{str(e)}\n\n"
            error_msg += f"Verifique:\n"
            error_msg += f"- Se está conectado à VPN ou na rede da universidade\n"
            error_msg += f"- Se o servidor está acessível\n"
            error_msg += f"- Se as credenciais estão corretas\n"
            raise Exception(error_msg) from e
        finally:
            with self._lock:
                self.is_connecting = False
    
    def get_connection(self):
        """
        Obtém a conexão com a base de dados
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
        """Obtém os parâmetros da conexão"""
        return self.connection_params.copy() if self.connection_params else None

    def test_connection(self):
        """Testa a conexão com a base de dados"""
        conn = self.get_connection()
        return conn is not None


if __name__ == "__main__":
    manager = ConnectionManager()
    print(manager.test_connection())