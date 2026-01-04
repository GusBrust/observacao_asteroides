"""
Funções auxiliares para a aplicação
"""
import os
from dotenv import load_dotenv


def get_env_config():
    """Carrega e retorna configuração do .env"""
    load_dotenv()
    return {
        'servidor': os.getenv('DB_SERVER', '192.168.100.14'),
        'porta': os.getenv('DB_PORT', '1433'),
        'utilizador': os.getenv('DB_USER', 'User_BD_PL1_05'),
        'password': os.getenv('DB_PASSWORD', ''),
        'base_dados': os.getenv('DB_NAME', 'BD_PL1_05')
    }


def format_date(date_obj, format_str='%d/%m/%Y %H:%M'):
    """Formata objeto de data para string"""
    if date_obj and hasattr(date_obj, 'strftime'):
        return date_obj.strftime(format_str)
    return str(date_obj) if date_obj else ''
