"""
Script para criar executável (.exe) da aplicação usando PyInstaller
"""
import os
import sys
import subprocess

def build_exe():
    """Cria o executável da aplicação"""
    
    # Verificar se PyInstaller está instalado
    try:
        import PyInstaller
    except ImportError:
        print("PyInstaller não está instalado. Instalando...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
    
    # Caminhos
    script_path = os.path.join(os.path.dirname(__file__), "main.py")
    icon_path = None  # Pode adicionar um ícone .ico se tiver
    
    # Comando PyInstaller
    separator = ";" if sys.platform == "win32" else ":"
    
    cmd = [
        "pyinstaller",
        "--onefile",  # Criar um único arquivo executável
        "--name=NEOS_App",  # Nome do executável
        "--clean",  # Limpar cache antes de construir
        "--noconfirm",  # Não pedir confirmação
        # Excluir módulos Qt que não são usados (aplicação usa Tkinter)
        "--exclude-module=PyQt5",
        "--exclude-module=PyQt6",
        "--exclude-module=PySide2",
        "--exclude-module=PySide6",
        "--exclude-module=matplotlib",
        "--exclude-module=numpy",
        "--exclude-module=pandas",
        # Incluir arquivos adicionais
        f"--add-data=app{separator}app",  # Incluir pasta app
        # "--icon=icon.ico",  # Descomentar se tiver ícone
        script_path
    ]
    
    # No Windows, não mostrar console (GUI app)
    # No Linux, manter console para debug (pode remover se quiser)
    if sys.platform == "win32":
        cmd.insert(2, "--windowed")
    # No Linux, pode adicionar --windowed se quiser sem console
    # else:
    #     cmd.insert(2, "--windowed")
    
    print("Criando executável...")
    print(f"Comando: {' '.join(cmd)}")
    
    try:
        subprocess.check_call(cmd)
        print("\n✓ Executável criado com sucesso!")
        exe_name = 'NEOS_App.exe' if sys.platform == 'win32' else 'NEOS_App'
        exe_path = os.path.join(os.path.dirname(__file__), 'dist', exe_name)
        print(f"✓ Localização: {exe_path}")
        if sys.platform != "win32":
            print(f"  (Pode precisar de: chmod +x {exe_path})")
    except subprocess.CalledProcessError as e:
        print(f"\n✗ Erro ao criar executável: {e}")
        sys.exit(1)

if __name__ == "__main__":
    build_exe()
