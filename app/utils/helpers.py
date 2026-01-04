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
    if not date_obj:
        return ''
    
    # Se já é string, tentar parsear
    if isinstance(date_obj, str):
        # Se contém notação científica (ex: "2.45e+05"), converter
        if 'e+' in date_obj.lower() or 'e-' in date_obj.lower():
            try:
                date_obj = float(date_obj)
            except:
                pass
        
        # Tentar parsear string de data comum
        from datetime import datetime
        try:
            # Tentar formatos comuns
            for fmt in ['%Y-%m-%d %H:%M:%S', '%Y-%m-%d', '%d/%m/%Y %H:%M:%S', '%d/%m/%Y']:
                try:
                    dt = datetime.strptime(date_obj, fmt)
                    return dt.strftime(format_str)
                except:
                    continue
        except:
            pass
    
    # Se é número (float/int), pode ser data juliana ou timestamp
    if isinstance(date_obj, (int, float)):
        # Converter para float para garantir
        date_obj = float(date_obj)
        # Verificar se é data juliana (JD > 2400000)
        if date_obj > 2400000:
            try:
                from datetime import datetime, timedelta
                # Data Juliana: JD = 2451545.0 corresponde a 2000-01-01 12:00:00 UTC
                jd_epoch = 2451545.0
                date_epoch = datetime(2000, 1, 1, 12, 0, 0)
                days_since_epoch = float(date_obj) - jd_epoch
                calculated_date = date_epoch + timedelta(days=days_since_epoch)
                return calculated_date.strftime(format_str)
            except:
                pass
        # Se não, pode ser timestamp Unix
        elif date_obj > 1000000000:  # Timestamp Unix (segundos desde 1970)
            try:
                from datetime import datetime
                dt = datetime.fromtimestamp(date_obj)
                return dt.strftime(format_str)
            except:
                pass
    
    # Se tem método strftime, usar diretamente
    if hasattr(date_obj, 'strftime'):
        return date_obj.strftime(format_str)
    
    # Último recurso: converter para string
    return str(date_obj)
