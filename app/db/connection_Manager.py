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
            
            # Testar a conexão antes de marcar como conectado
            try:
                cursor = self.connection.cursor()
                cursor.execute("SELECT 1")
                cursor.close()
            except Exception as e:
                # Se o teste falhar, fechar conexão e relançar erro
                try:
                    self.connection.close()
                except:
                    pass
                self.connection = None
                raise Exception(f"Conexão estabelecida mas teste falhou: {str(e)}") from e
            
            # Só marcar como conectado após teste bem-sucedido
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
        Retorna None se não houver conexão ativa ou se a conexão estiver perdida
        """
        if not self.is_connected or not self.connection:
            return None
        
        # Verificar se a conexão ainda está válida sem fazer query pesada
        # Apenas verificar se o objeto ainda existe e não está fechado
        try:
            # Teste simples e rápido - apenas verificar se a conexão não está fechada
            # Não fazer query para evitar problemas com tabelas inexistentes
            if hasattr(self.connection, 'closed') and self.connection.closed:
                self.is_connected = False
                self.connection = None
                return None
            
            # Se não tem atributo 'closed', tentar um teste mínimo
            # Mas apenas se realmente necessário
            try:
                cursor = self.connection.cursor()
                cursor.close()
            except:
                # Se não conseguir criar cursor, conexão está morta
                self.is_connected = False
                self.connection = None
                return None
            
            return self.connection
        except Exception as e:
            # Qualquer erro significa que a conexão não está mais válida
            error_str = str(e).lower()
            if any(keyword in error_str for keyword in ['connection', 'timeout', 'server', 'network', 'closed', 'invalid']):
                self.is_connected = False
                self.connection = None
                return None
            # Outros erros - retornar conexão mesmo assim
            return self.connection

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