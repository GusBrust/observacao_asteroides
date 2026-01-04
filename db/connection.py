import pypyodbc
import os
from dotenv import load_dotenv

# Carregar variáveis de ambiente do arquivo .env
load_dotenv()


def get_connection(servidor=None, porta=None, utilizador=None, password=None, base_de_dados=None):
    """
    Estabelece conexão com o SQL Server.
    Se os parâmetros não forem fornecidos, usa variáveis de ambiente do arquivo .env

    Args:
        servidor (str, optional): Nome do servidor. Se None, usa DB_SERVER do .env
        porta (int, optional): Porta do servidor. Se None, usa DB_PORT do .env
        utilizador (str, optional): Nome do utilizador. Se None, usa DB_USER do .env
        password (str, optional): Password do utilizador. Se None, usa DB_PASSWORD do .env
        base_de_dados (str, optional): Nome da base de dados. Se None, usa DB_NAME do .env
        
    Returns:
        pyodbc.Connection: Objeto de conexão com a base de dados
    """
    
    driver = os.getenv('DB_DRIVER', 'ODBC Driver 18 for SQL Server')
    encrypt = os.getenv('DB_ENCRYPT', 'yes')
    trust_cert = os.getenv('DB_TRUST_SERVER_CERTIFICATE', 'yes')
    timeout = os.getenv('DB_TIMEOUT', '30')
    
    try:
        connection_string = (
            f"DRIVER={{{driver}}};"
            f"SERVER={servidor};"
            f"DATABASE={base_de_dados};"
            f"UID={utilizador};"
            f"PWD={password};"
            f"Encrypt={encrypt};"
            f"TrustServerCertificate={trust_cert};"
            f"Connection Timeout={timeout};"
        )
        connection = pypyodbc.connect(connection_string)
        return connection
    except pypyodbc.Error as e:
        print(f"Erro ao conectar à base de dados: {e}")
        raise





def test_connection():
    """
    Testa a conexão com a base de dados usando as configurações do .env.

    Returns:
        bool: True se a conexão for bem-sucedida, False caso contrário
    """
    Servidor = os.getenv('DB_SERVER')
    Porta = os.getenv('DB_PORT')
    Utilizador = os.getenv('DB_USER')
    Password = os.getenv('DB_PASSWORD')
    Base_de_dados = os.getenv('DB_NAME')
    
    try:
        conn = get_connection(Servidor, Porta, Utilizador, Password, Base_de_dados)
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.close()
        conn.close()
        print("Conexão estabelecida com sucesso!")
        return True
    except Exception as e:
        print(f"Erro ao testar conexão: {e}")
        return False


if __name__ == "__main__":
    test_connection()
