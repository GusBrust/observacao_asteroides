import tkinter as tk
import sys
import os

# Adicionar o diretório raiz ao path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from app.app import NEOsApp


def main():
    """Função principal"""
    root = tk.Tk()
    app = NEOsApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
