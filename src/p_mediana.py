"""
p_mediana.py
------------
Classe PMediana: encapsula a formulação e resolução do modelo p-mediana
via Gurobi, conforme Daskin & Maass (2015).

Formulação (programação linear inteira binária):
    min  sum_i sum_j  d_j * c_ij * x_ij
    s.t. sum_i x_ij  = 1         para todo j  (cada demanda é atendida)
         sum_i y_i   = p                      (exatamente p facilidades)
         x_ij - y_i <= 0         para todo i,j (só atende se houver UBS)
         y_i  in {0,1}
         x_ij >= 0

Variáveis:
    y_i  = 1 se UBS localizada no bairro i, 0 caso contrário
    x_ij = proporção da demanda de j atendida pela facilidade em i
"""

import gurobipy as gp
from gurobipy import GRB


class PMediana:
    """
    Resolve o problema p-mediana para localização de UBS.

    Parâmetros
    ----------
    bairros : list[str]
        Nomes dos bairros candidatos a receber UBS (nós da rede).
    demanda : dict[str, float]
        Demanda (população) de cada bairro.
    distancias : dict[str, dict[str, float]]
        Matriz de distâncias entre bairros (km via Google Maps).
    p : int
        Número de facilidades a localizar.
    fixados : list[str], opcional
        Bairros que já possuem UBS e devem ser mantidos (y_i = 1 forçado).
        Usado nas simulações de expansão.
    """

    def __init__(self, bairros, demanda, distancias, p,
                 fixados=None, nome="p-mediana"):
        self.bairros   = bairros
        self.demanda   = demanda
        self.distancias = distancias
        self.p         = p
        self.fixados   = fixados or []
        self.nome      = nome

        # Resultados (preenchidos após resolver)
        self.z_min          = None          # valor objetivo ótimo
        self.localizacoes   = []            # bairros escolhidos para UBS
        self.atribuicoes    = {}            # {bairro_demanda: bairro_UBS}
        self.abrangencias   = {}            # {bairro_UBS: [bairros_servidos]}
        self.status         = None

    # ------------------------------------------------------------------
    # Construção e resolução do modelo
    # ------------------------------------------------------------------
    def resolver(self, verbose=False):
        """
        Constrói e resolve o modelo p-mediana via Gurobi.

        Retorna True se solução ótima (ou viável) encontrada.
        """
        B = self.bairros        # conjunto I = J = bairros
        d = self.demanda
        c = self.distancias
        p = self.p

        # Verificação lógica de consistência para cenários de expansão
        if len(self.fixados) > p:
            raise ValueError(f"O número de UBS fixadas ({len(self.fixados)}) não pode ser maior que p ({p}).")

        model = gp.Model(self.nome)
        model.Params.LogToConsole = 1 if verbose else 0
        model.Params.OutputFlag   = 1 if verbose else 0

        # ---- Variáveis -----------------------------------------------
        # y_i ∈ {0,1}: UBS localizada em i?
        y = model.addVars(B, vtype=GRB.BINARY, name="y")

        # x_ij >= 0: fração da demanda de j atendida pela UBS em i
        x = model.addVars(B, B, lb=0.0, name="x")

        # ---- Função objetivo -----------------------------------------
        # min Σ_i Σ_j  d_j * c_ij * x_ij
        model.setObjective(
            gp.quicksum(
                d[j] * c[i][j] * x[i, j]
                for i in B for j in B
            ),
            GRB.MINIMIZE
        )

        # ---- Restrições ----------------------------------------------
        # (1) Toda demanda de j deve ser atendida por exatamente uma UBS
        for j in B:
            model.addConstr(
                gp.quicksum(x[i, j] for i in B) == 1,
                name=f"dem_{j}"
            )

        # (2) Exatamente p facilidades
        model.addConstr(
            gp.quicksum(y[i] for i in B) == p,
            name="num_facilidades"
        )

        # (3) Demanda de j só pode ser atendida em i se houver UBS em i
        for i in B:
            for j in B:
                model.addConstr(
                    x[i, j] - y[i] <= 0,
                    name=f"link_{i}_{j}"
                )

        # (4) Forçar UBS nos bairros já existentes (cenários de expansão)
        for i in self.fixados:
            if i in B:
                model.addConstr(y[i] == 1, name=f"fix_{i}")

        # ---- Resolver ------------------------------------------------
        model.optimize()

        # ---- Extrair resultados --------------------------------------
        self.status = model.Status

        if model.Status in (GRB.OPTIMAL, GRB.SUBOPTIMAL):
            self.z_min = model.ObjVal

            # Localização das UBS
            self.localizacoes = [
                i for i in B if y[i].X > 0.5
            ]

            # Atribuição geométrica robusta: vincula o bairro à UBS aberta mais próxima.
            # Isso evita que pequenos resíduos fracionários do solver quebrem a atribuição textual.
            self.atribuicoes = {}
            for j in B:
                # Determina qual das UBSs ativas minimiza a distância c[i][j]
                ubs_mais_proxima = min(self.localizacoes, key=lambda i: c[i][j])
                self.atribuicoes[j] = ubs_mais_proxima

            # Abrangência: mapeia de volta quais bairros pertencem a cada UBS
            self.abrangencias = {loc: [] for loc in self.localizacoes}
            for j, i in self.atribuicoes.items():
                self.abrangencias[i].append(j)

            return True

        return False

    # ------------------------------------------------------------------
    # Relatório textual
    # ------------------------------------------------------------------
    def imprimir_resultado(self, titulo="RESULTADO"):
        sep = "=" * 60
        print(f"\n{sep}")
        print(f"  {titulo}")
        print(sep)

        if self.z_min is None:
            print("  Solução não encontrada.")
            return

        print(f"  Zmín (carga-distância) : {self.z_min:,.2f}")
        print(f"  Número de UBS          : {self.p}")
        print(f"  Localização das UBS    : {', '.join(self.localizacoes)}")
        print()
        print("  Abrangência de atendimento:")
        for ubs, servidos in self.abrangencias.items():
            atende = ", ".join(servidos)
            print(f"    UBS em {ubs:20s} → atende: {atende}")
        print(sep)