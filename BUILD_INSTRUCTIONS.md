# Instruções para Criar Executável (.exe)

Este guia explica como criar um executável da aplicação NEOS usando PyInstaller.

## Pré-requisitos

1. Python 3.7 ou superior instalado
2. Todas as dependências instaladas (execute `pip install -r requirements.txt`)

## Método 1: Usando o Script Automático (Recomendado)

1. Execute o script de build:
   ```bash
   python build_exe.py
   ```

2. O executável será criado na pasta `dist/`:
   - Windows: `dist/NEOS_App.exe`
   - Linux: `dist/NEOS_App`

## Método 2: Usando PyInstaller Diretamente

### Windows:
```bash
pyinstaller --onefile --windowed --name=NEOS_App --add-data="app;app" main.py
```

### Linux:
```bash
pyinstaller --onefile --name=NEOS_App --add-data="app:app" main.py
```

## Método 3: Usando o Arquivo .spec (Mais Controle)

1. Edite `build_exe.spec` se necessário (para adicionar ícones, ajustar configurações, etc.)

2. Execute:
   ```bash
   pyinstaller build_exe.spec
   ```

## Notas Importantes

### Windows:
- O executável será `NEOS_App.exe` na pasta `dist/`
- Pode ser necessário instalar drivers ODBC no sistema onde o executável será executado
- O arquivo `.exe` pode ser grande (50-100MB) pois inclui o Python e todas as dependências

### Linux:
- O executável será `NEOS_App` na pasta `dist/`
- Pode precisar de permissões de execução: `chmod +x dist/NEOS_App`
- O executável pode não funcionar em distribuições diferentes da que foi usado para criar

### Distribuição:
- Para distribuir o aplicativo, envie apenas o arquivo executável da pasta `dist/`
- Certifique-se de que o sistema destino tenha os drivers ODBC necessários instalados
- Considere criar um instalador usando ferramentas como Inno Setup (Windows) ou AppImage (Linux)

## Solução de Problemas

### Erro: "ModuleNotFoundError"
- Adicione o módulo faltante em `hiddenimports` no arquivo `.spec`

### Executável muito grande:
- Use `--exclude-module` para excluir módulos não utilizados
- Considere usar `--onedir` em vez de `--onefile` (cria uma pasta com múltiplos arquivos)

### Erro ao executar:
- Teste primeiro com `--console` para ver mensagens de erro
- Verifique se todos os arquivos necessários estão incluídos em `datas`

## Personalização

Para adicionar um ícone ao executável:
1. Crie ou obtenha um arquivo `.ico` (Windows) ou `.png` (Linux)
2. Adicione `--icon=icon.ico` ao comando PyInstaller
3. Ou edite `build_exe.spec` e adicione `icon='icon.ico'` na seção `EXE`
