# Estrutura do Projeto - Sistema de Monitorização de NEOs

## Organização Modular

O projeto foi reorganizado em uma estrutura modular para melhor manutenibilidade:

```
asteroide_app/
├── app/                          # Aplicação desktop modular
│   ├── __init__.py
│   ├── main.py                   # Ponto de entrada principal
│   ├── app.py                    # Classe principal NEOsApp
│   ├── tabs/                     # Módulos de abas
│   │   ├── __init__.py
│   │   ├── base_tab.py           # Classe base para todas as abas
│   │   ├── conexao_tab.py        # ✅ Aba de configuração de conexão
│   │   ├── sql_tab.py            # ✅ Aba SQL para executar queries
│   │   ├── dashboard_tab.py       # ⏳ Aba Dashboard (a criar)
│   │   ├── asteroides_tab.py     # ⏳ Aba de Asteroides (a criar)
│   │   ├── alertas_tab.py        # ⏳ Aba de Alertas (a criar)
│   │   ├── observacoes_tab.py    # ⏳ Aba de Observações (a criar)
│   │   ├── estatisticas_tab.py   # ⏳ Aba de Estatísticas (a criar)
│   │   ├── dicionario_tab.py     # ⏳ Aba de Dicionário (a criar)
│   │   └── views_tab.py         # ⏳ Aba de Views (a criar)
│   └── utils/                    # Utilitários
│       ├── __init__.py
│       └── helpers.py            # Funções auxiliares
├── db/                           # Módulo de conexão com BD
│   └── connection.py
├── services/                     # Serviços de negócio
│   ├── base_service.py
│   ├── asteroide_service.py
│   ├── observacao_service.py
│   ├── alerta_service.py
│   └── estatisticas_service.py
├── App/                          # Backend da aplicação
│   ├── backend.py
│   └── __init__.py
├── app_desktop.py.backup         # Backup do arquivo original
├── run_app.py                    # Ponto de entrada alternativo
├── main.py                       # Ponto de entrada original (atualizar)
└── requirements.txt
```

## Como Executar

### Opção 1: Usando o novo módulo
```bash
python3 -m app.main
```

### Opção 2: Usando o script de entrada
```bash
python3 run_app.py
```

### Opção 3: Atualizar main.py
Editar `main.py` para importar de `app.main`:
```python
from app.main import main

if __name__ == "__main__":
    main()
```

## Padrão para Criar Novas Abas

Todas as abas devem herdar de `BaseTab` e seguir este padrão:

```python
from app.tabs.base_tab import BaseTab

class MinhaAba(BaseTab):
    def __init__(self, notebook, app):
        super().__init__(notebook, app)
        self.create_frame("Nome da Aba")
        self._setup_ui()
    
    def _setup_ui(self):
        # Configurar interface aqui
        pass
    
    def atualizar(self):
        # Método opcional para atualizar dados
        pass
```

## Benefícios da Nova Estrutura

1. **Modularidade**: Cada aba é um módulo independente
2. **Manutenibilidade**: Fácil localizar e modificar código específico
3. **Escalabilidade**: Fácil adicionar novas abas
4. **Testabilidade**: Cada módulo pode ser testado isoladamente
5. **Organização**: Código mais limpo e organizado

## Próximos Passos

1. Criar as abas restantes seguindo o padrão estabelecido
2. Extrair código comum para `utils/helpers.py`
3. Adicionar testes unitários para cada módulo
4. Documentar cada aba com docstrings

## Notas

- O arquivo original `app_desktop.py` foi movido para `app_desktop.py.backup`
- As abas `conexao_tab.py` e `sql_tab.py` já estão implementadas
- As outras abas podem ser criadas gradualmente extraindo código do backup
