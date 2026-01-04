import tkinter as tk
from tkinter import ttk
from app.tabs.base_tab import BaseTab


class DicionarioTab(BaseTab):
    """Aba de dicionário de dados"""
    
    def __init__(self, notebook, app):
        super().__init__(notebook, app)
        self.create_frame("Dicionário")
        self._setup_ui()
        self._carregar_dicionario()
    
    def _setup_ui(self):
        """Configura a interface da aba"""
        # Frame superior com seleção
        top_frame = ttk.Frame(self.frame)
        top_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(top_frame, text="Dicionário de Dados",
                 font=("Arial", 14, "bold")).pack(side=tk.LEFT)
        
        # Seleção de dicionário
        select_frame = ttk.Frame(top_frame)
        select_frame.pack(side=tk.RIGHT)
        
        tk.Label(select_frame, text="Ficheiro:").pack(side=tk.LEFT, padx=5)
        self.combo_dicionario = ttk.Combobox(select_frame,
                                             values=["neo.csv", "MPCORB.csv"],
                                             state="readonly", width=15)
        self.combo_dicionario.set("neo.csv")
        self.combo_dicionario.pack(side=tk.LEFT, padx=5)
        self.combo_dicionario.bind(
            "<<ComboboxSelected>>", lambda e: self._carregar_dicionario())
        
        # Frame principal (tabela + legenda)
        main_frame = tk.Frame(self.frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Frame para tabela (esquerda)
        table_frame = tk.Frame(main_frame)
        table_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Treeview
        columns = ("Parâmetro", "Descrição", "Unidade", "Exemplo")
        self.tree_dicionario = ttk.Treeview(
            table_frame, columns=columns, show="headings", height=20)
        
        # Configurar colunas
        for col in columns:
            self.tree_dicionario.heading(col, text=col)
        
        self.tree_dicionario.column("Parâmetro", width=150)
        self.tree_dicionario.column("Descrição", width=350)
        self.tree_dicionario.column("Unidade", width=100)
        self.tree_dicionario.column("Exemplo", width=150)
        
        # Scrollbars para tabela
        scrollbar_y = ttk.Scrollbar(
            table_frame, orient=tk.VERTICAL, command=self.tree_dicionario.yview)
        scrollbar_x = ttk.Scrollbar(
            table_frame, orient=tk.HORIZONTAL, command=self.tree_dicionario.xview)
        self.tree_dicionario.configure(
            yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.tree_dicionario.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Frame para legenda (direita)
        legenda_frame = ttk.LabelFrame(
            main_frame, text="Legenda das Unidades", padding=10)
        legenda_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(10, 0))
        legenda_frame.configure(width=300)
        
        legenda_text = """#Ops - representa as oposições. Períodos em que o asteroide está em posição oposta ao Sol, ideal para observação

anos - anos terrestres

dias - dias terrestres

E - representa a Excentricidade, 0 = órbita circular, próximo de 1 = órbita muito alongada

graus - Unidade angular

H - representa a Magnitude Absoluta. Quanto menor o valor de H, maior e/ou mais refletivo é o asteroide

JD - Data Juliana

Km - Quilómetros

LD - Indica a distância Lunar (distância média entre a Terra e a Lua = 384.400 km)

mag - Magnitude astronómica

Perts - indica as perturbações que incluem efeitos gravitacionais de planetas (ex: M-v = Vénus, Marte)

rms - Mede a precisão do modelo orbital – valores menores indicam maior precisão

UA - Unidade astronómica representa a distância média entre a Terra e o Sol (≈149,6 milhões de km)"""
        
        legenda_label = tk.Label(legenda_frame, text=legenda_text,
                                 font=("Arial", 9), justify=tk.LEFT, anchor=tk.NW)
        legenda_label.pack(fill=tk.BOTH, expand=True)
    
    def _obter_dicionario_neo(self):
        return [
            ("id", "Número único que identifica cada asteroide na base de dados.", "-", "bJ95S75G"),
            ("spkid", "Código único usado pela NASA para identificar objetos no sistema solar.", "-", "3884266"),
            ("full_name", "Nome completo do asteroide, incluindo números ou letras.",
             "-", "(1995 SG75)"),
            ("pdes", "Código principal do asteroide, geralmente um número ou combinação.", "-", "1995 SG75"),
            ("name", "Nome próprio do asteroide, se existir, normalmente é atribuído em homenagem a pessoas.", "-", "Bennu"),
            ("prefix", "Letra ou código que indica o tipo de designação do asteroide.", "-", "B"),
            ("neo", "Indica se o asteroide é um Near-Earth Object (próximo da Terra).",
             "-", "N (Não) / Y (Sim)"),
            ("pha", "Indica se o asteroide é Potentially Hazardous Asteroid (potencialmente perigoso).",
             "-", "N (Não) / Y (Sim)"),
            ("H", "Brilho do asteroide visto da Terra, medido numa escala chamada magnitude absoluta (menor o valor, mais brilhante).", "mag", "16.6"),
            ("diameter", "Tamanho do asteroide.", "km", "1.2"),
            ("albedo", "Percentagem de luz solar que o asteroide reflete (ex.: superfícies brilhantes têm albedo alto).", "-", "0.15"),
            ("diameter_sigma",
             "Margem de erro na medição do tamanho do asteroide.", "km", "0.1"),
            ("orbit_id", "Código único que identifica a órbita específica de um asteroide.", "-", "E2019-UR1"),
            ("epoch", "Momento exato (data e hora) usado como referência para calcular a órbita do asteroide.", "JD", "2458600.5"),
            ("epoch_mjd", "Data de referência em formato de dias contados desde 1858 (Data Juliana Modificada).", "dias", "58600"),
            ("epoch_cal", "Data de referência no formato de calendário.",
             "data", "20190427"),
            ("equinox", "Ponto de referência no céu usado para calcular a posição do asteroide.", "-", "J2000"),
            ("e", "Forma da órbita do asteroide (ex.: 0 é um círculo perfeito, valores maiores indicam órbitas mais alongadas).", "-", "0.3309536"),
            ("a", "Tamanho médio da órbita.", "UA", "3.0739748"),
            ("q", "Distância mínima do asteroide ao Sol.", "UA", "2.0566318"),
            ("i", "Inclinação da órbita do asteroide em relação ao plano do sistema solar.",
             "graus", "13.83928"),
            ("om", "Ângulo que indica a posição de um ponto específico da órbita (nodo ascendente).",
             "graus", "304.08253"),
            ("w", "Ângulo que define onde a órbita está mais próxima do Sol (argumento do periélio).", "graus", "46.82946"),
            ("ma", "Posição do asteroide na sua órbita em um momento específico.",
             "graus", "120.75702"),
            ("ad", "Distância máxima do asteroide ao Sol.", "UA", "4.0913178"),
            ("n", "Velocidade média com que o asteroide se move na sua órbita.",
             "graus/dia", "0.1828747"),
            ("tp", "Momento exato em que o asteroide está mais próximo do Sol (periélio).",
             "JD", "2457940.1734485"),
            ("tp_cal", "Data do periélio no formato de calendário.",
             "data", "20170705.6734485"),
            ("per", "Tempo que o asteroide leva para completar uma órbita.",
             "dias", "1968.5609874"),
            ("per_y", "Tempo que o asteroide leva para completar uma órbita.",
             "anos", "5.38962624887064"),
            ("moid", "Distância mínima entre a órbita do asteroide e a órbita da Terra.", "UA", "0.05"),
            ("moid_ld", "Distância mínima entre a órbita do asteroide e a da Terra.", "LD", "19.5"),
            ("sigma_e", "Margem de erro na medição da excentricidade da órbita.",
             "-", "0.000001"),
            ("sigma_a", "Margem de erro na medição do semieixo maior da órbita.",
             "UA", "0.000001"),
            ("sigma_q", "Margem de erro na medição da distância do periélio.",
             "UA", "0.000001"),
            ("sigma_i", "Margem de erro na medição da inclinação da órbita.",
             "graus", "0.0001"),
            ("sigma_om", "Margem de erro na medição da longitude do nodo ascendente.",
             "graus", "0.0001"),
            ("sigma_w", "Margem de erro na medição do argumento do periélio.",
             "graus", "0.0001"),
            ("sigma_ma", "Margem de erro na medição da anomalia média.", "graus", "0.0001"),
            ("sigma_ad", "Margem de erro na medição da distância do afélio.",
             "UA", "0.000001"),
            ("sigma_n", "Margem de erro na medição do movimento médio diário.",
             "graus/dia", "0.0000001"),
            ("sigma_tp", "Margem de erro na medição do tempo de periélio.", "JD", "0.000001"),
            ("sigma_per", "Margem de erro na medição do período orbital.", "dias", "0.0001"),
            ("class", "Classificação do asteroide baseada na sua órbita e características.", "-", "MBA"),
            ("rms", "Raiz quadrada média do ajuste orbital, indicando a qualidade dos dados.", "-", "0.33"),
            ("class_description", "Descrição detalhada da classe do asteroide.",
             "-", "Main-Belt Asteroid"),
        ]
    
    def _obter_dicionario_mpcorb(self):
        return [
            ("Des'n", "Número de designação do asteroide no catálogo oficial", "-", "00001"),
            ("H", "Magnitude absoluta - brilho intrínseco do asteroide",
             "magnitude", "3.35"),
            ("G", "Parâmetro de magnitude de fase (coeficiente de inclinação)", "-", "0.15"),
            ("Epoch", "Época de referência para os elementos orbitais", "JD", "K25BL"),
            ("M", "Anomalia média - posição angular na órbita", "grau", "231.53975"),
            ("Peri.", "Argumento do periélio - orientação orbital", "graus", "73.29974"),
            ("Node", "Longitude do nó ascendente", "graus", "80.24963"),
            ("Incl.", "Inclinação orbital em relação ao plano da eclíptica",
             "graus", "10.58789"),
            ("e", "Excentricidade orbital - medida do \"achatamento\" da órbita",
             "-", "0.0795763"),
            ("n", "Movimento médio diário - velocidade angular média",
             "graus/dia", "0.21429712"),
            ("a", "Semi-eixo maior - distância média do Sol", "UA", "2.7656157"),
            ("Reference", "Código da referência/publicação dos dados",
             "texto", "MPO950947"),
            ("#Obs", "Número total de observações utilizadas", "-", "7369"),
            ("#Opp", "Número de oposições observadas", "-", "126"),
            ("Arc", "Período temporal coberto pelas observações", "anos", "1801-2025"),
            ("rms", "Raiz quadrada média dos resíduos - qualidade do ajuste",
             "segundos de arco", "0.69"),
            ("Perts", "Tipo de perturbações consideradas nos cálculos", "código", "M-v"),
            ("Computer", "Software/método usado para cálculo orbital",
             "texto", "MPCORBFIT"),
            ("Nome", "Nome próprio do asteroide", "texto", "(1) Ceres"),
            ("Data", "Data da última atualização dos dados", "anomesdia", "20251003"),
        ]
    
    def _carregar_dicionario(self):
        """Carrega o dicionário selecionado"""
        # Limpar tabela
        for item in self.tree_dicionario.get_children():
            self.tree_dicionario.delete(item)
        
        # Obter dicionário
        tipo = self.combo_dicionario.get()
        if tipo == "neo.csv":
            dados = self._obter_dicionario_neo()
        else:  # MPCORB.csv
            dados = self._obter_dicionario_mpcorb()
        
        # Inserir dados
        for parametro, descricao, unidade, exemplo in dados:
            self.tree_dicionario.insert("", tk.END, values=(
                parametro, descricao, unidade, exemplo))
