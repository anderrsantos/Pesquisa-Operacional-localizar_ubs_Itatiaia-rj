"""
main.py
-------
Trabalho Final – Otimização Combinatória
Problema: Localização de UBS via modelo p-mediana
Artigo : "Utilização do Modelo P-Mediana para Localizar Unidades Básicas
          de Saúde do Município de Itatiaia/RJ" (ENEGEP 2017)
"""

import json
import os
import sys

from src.p_mediana   import PMediana
from src.visualizacao import plotar_rede, plotar_comparacao

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def out(nome):
    return os.path.join(OUTPUT_DIR, nome)


def carregar_dados(caminho_json: str) -> dict:
    with open(caminho_json, "r", encoding="utf-8") as f:
        return json.load(f)


def separar_lados(dados: dict):
    """Retorna (bairros_A, bairros_B, demanda, distancias)."""
    bairros_A = [b["nome"] for b in dados["bairros"] if b["lado"] == "A"]
    bairros_B = [b["nome"] for b in dados["bairros"] if b["lado"] == "B"]

    demanda = {b["nome"]: b["populacao"] for b in dados["bairros"]}
    distancias = dados["distancias_entre_bairros_km"]["matriz"]

    return bairros_A, bairros_B, demanda, distancias


def atribuicoes_atuais_A():
    """Cenário atual Lado A (artigo) mapeado para o geocentro."""
    return {
        "Campo Alegre":   "Campo Alegre",
        "Nova Conquista": "Campo Alegre",
        "Vila Pinheiro":  "Campo Alegre",
        "Jardim Itatiaia": "Campo Alegre",
    }


def atribuicoes_atuais_B():
    """Cenário atual Lado B (artigo)."""
    return {
        "Vila Martins":     "Centro",
        "Centro":           "Centro",
        "Vila Paraíso":     "Centro",
        "Jardim Paineiras": "Centro",
        "Vila Niterói":     "Centro",
        "Vila Magnólia":    "Vila Magnólia",
        "Vila Maia":        "Vila Magnólia",
        "Vila Odete":       "Vila Magnólia",
        "Vila Esperança":   "Vila Esperança",
    }


def calcular_z(bairros, demanda, distancias, atribuicoes):
    """Cálculo manual do valor objetivo para validação de cenários fixos."""
    z = 0.0
    for j in bairros:
        i = atribuicoes.get(j, j)
        z += demanda[j] * distancias[i][j]
    return z


def secao(txt):
    linha = "─" * 65
    print(f"\n{linha}\n  {txt}\n{linha}")


def main():
    JSON_PATH = "data/itatiaia_ubs_dados.json"
    if not os.path.exists(JSON_PATH):
        print(f"ERRO: arquivo não encontrado: {JSON_PATH}")
        sys.exit(1)

    dados = carregar_dados(JSON_PATH)
    bairros_info = dados["bairros"]

    secao("CARREGANDO DADOS DO MUNICÍPIO DE ITATIAIA/RJ")
    print(f"  Município  : {dados['municipio']} / {dados['estado']}")
    print(f"  Total bairros analisados : {len(bairros_info)}")
    print(f"  Unidades de saúde        : {len(dados['unidades_de_saude'])}")

    bairros_A, bairros_B, demanda, distancias = separar_lados(dados)
    print(f"\n  Lado A ({len(bairros_A)} bairros): {', '.join(bairros_A)}")
    print(f"  Lado B ({len(bairros_B)} bairros): {', '.join(bairros_B)}")

    ubs_atuais_A = ["Campo Alegre"]
    ubs_atuais_B = ["Centro", "Vila Magnólia", "Vila Esperança"]

    # ================================================================
    # LADO A
    # ================================================================
    secao("LADO A — REDE ANTES DA OTIMIZAÇÃO")
    plotar_rede(
        titulo="Lado A – Rede de Bairros e UBS Atuais",
        bairros_info=bairros_info,
        distancias=distancias,
        ubs_atuais=ubs_atuais_A,
        caminho_saida=out("lado_A_rede_atual.png"),
        lado="A"
    )

    atrib_atual_A = atribuicoes_atuais_A()
    z_atual_A = calcular_z(bairros_A, demanda, distancias, atrib_atual_A)
    print(f"\n  Zmín atual (calc. manual) = {z_atual_A:,.2f}")

    secao("LADO A — SOLUÇÃO ÓTIMA (p=1)")
    modelo_A_otimo = PMediana(
        bairros=bairros_A,
        demanda={b: demanda[b] for b in bairros_A},
        distancias={i: {j: distancias[i][j] for j in bairros_A} for i in bairros_A},
        p=1,
        nome="LadoA_Otimo"
    )
    modelo_A_otimo.resolver(verbose=True)
    modelo_A_otimo.imprimir_resultado("SOLUÇÃO ÓTIMA – LADO A (p=1)")

    plotar_comparacao(
        titulo="Lado A – Comparação: Atual vs Solução Ótima",
        bairros_info=bairros_info,
        distancias=distancias,
        ubs_atuais=ubs_atuais_A,
        ubs_otimas=modelo_A_otimo.localizacoes,
        atrib_atuais=atrib_atual_A,
        atrib_otimas=modelo_A_otimo.atribuicoes,
        caminho_saida=out("lado_A_comparacao.png"),
        lado="A"
    )

    secao("LADO A — EXPANSÃO (p=2): onde instalar a próxima UBS?")
    modelo_A_exp = PMediana(
        bairros=bairros_A,
        demanda={b: demanda[b] for b in bairros_A},
        distancias={i: {j: distancias[i][j] for j in bairros_A} for i in bairros_A},
        p=2,
        fixados=ubs_atuais_A,
        nome="LadoA_Expansao"
    )
    modelo_A_exp.resolver(verbose=False)
    modelo_A_exp.imprimir_resultado("EXPANSÃO – LADO A (p=2)")

    plotar_rede(
        titulo="Lado A – Cenário de Expansão (p=2)",
        bairros_info=bairros_info,
        distancias=distancias,
        ubs_atuais=ubs_atuais_A,
        ubs_otimas=modelo_A_exp.localizacoes,
        atribuicoes=modelo_A_exp.atribuicoes,
        caminho_saida=out("lado_A_expansao.png"),
        lado="A"
    )
    novas_A = [b for b in modelo_A_exp.localizacoes if b not in ubs_atuais_A]
    print(f"\n  → Nova UBS indicada para Lado A: {novas_A} [artigo indica: Jardim Itatiaia]")

    # ================================================================
    # LADO B
    # ================================================================
    secao("LADO B — REDE ANTES DA OTIMIZAÇÃO")
    plotar_rede(
        titulo="Lado B – Rede de Bairros e UBS Atuais",
        bairros_info=bairros_info,
        distancias=distancias,
        ubs_atuais=ubs_atuais_B,
        caminho_saida=out("lado_B_rede_atual.png"),
        lado="B"
    )

    atrib_atual_B = atribuicoes_atuais_B()
    z_atual_B = calcular_z(bairros_B, demanda, distancias, atrib_atual_B)
    print(f"\n  Zmín atual (calc. manual) = {z_atual_B:,.2f} ")

    secao("LADO B — SOLUÇÃO ÓTIMA (p=3)")
    modelo_B_otimo = PMediana(
        bairros=bairros_B,
        demanda={b: demanda[b] for b in bairros_B},
        distancias={i: {j: distancias[i][j] for j in bairros_B} for i in bairros_B},
        p=3,
        nome="LadoB_Otimo"
    )
    modelo_B_otimo.resolver(verbose=False)
    modelo_B_otimo.imprimir_resultado("SOLUÇÃO ÓTIMA – LADO B (p=3)")

    plotar_comparacao(
        titulo="Lado B – Comparação: Atual vs Solução Ótima",
        bairros_info=bairros_info,
        distancias=distancias,
        ubs_atuais=ubs_atuais_B,
        ubs_otimas=modelo_B_otimo.localizacoes,
        atrib_atuais=atrib_atual_B,
        atrib_otimas=modelo_B_otimo.atribuicoes,
        caminho_saida=out("lado_B_comparacao.png"),
        lado="B"
    )

    for cenario, p_total in enumerate([4, 5, 6], start=1):
        secao(f"LADO B — EXPANSÃO CENÁRIO {cenario} (p={p_total})")
        modelo_exp = PMediana(
            bairros=bairros_B,
            demanda={b: demanda[b] for b in bairros_B},
            distancias={i: {j: distancias[i][j] for j in bairros_B} for i in bairros_B},
            p=p_total,
            fixados=ubs_atuais_B,
            nome=f"LadoB_Cenario{cenario}"
        )
        modelo_exp.resolver(verbose=False)
        modelo_exp.imprimir_resultado(f"EXPANSÃO CENÁRIO {cenario} – LADO B (p={p_total})")

        novas = [b for b in modelo_exp.localizacoes if b not in ubs_atuais_B]
        plotar_rede(
            titulo=f"Lado B – Cenário {cenario} de Expansão (p={p_total})",
            bairros_info=bairros_info,
            distancias=distancias,
            ubs_atuais=ubs_atuais_B,
            ubs_otimas=modelo_exp.localizacoes,
            atribuicoes=modelo_exp.atribuicoes,
            caminho_saida=out(f"lado_B_expansao_cenario{cenario}.png"),
            lado="B"
        )
        print(f"\n  → Nova(s) UBS no cenário {cenario}: {novas}")

    # ================================================================
    # RESUMO COMPARATIVO
    # ================================================================
    secao("RESUMO COMPARATIVO COM O ARTIGO")
    print(f"\n  {'CENÁRIO':<35} {'Zmín Artigo':>14} {'Zmín Obtido':>14} {'Δ%':>7}")
    print(f"  {'-'*35} {'-'*14} {'-'*14} {'-'*7}")

    linhas = [
        ("Lado A – Atual (p=1)", 6761.89, z_atual_A),
        ("Lado A – Ótimo (p=1)", 6761.89, modelo_A_otimo.z_min if modelo_A_otimo.z_min else 0),
        ("Lado B – Atual (p=3)", 4202.95, z_atual_B),
        ("Lado B – Ótimo (p=3)", 3107.15, modelo_B_otimo.z_min if modelo_B_otimo.z_min else 0),
    ]

    for desc, z_art, z_obt in linhas:
        delta = ((z_obt - z_art) / z_art * 100) if z_art else 0
        print(f"  {desc:<35} {z_art:>14,.2f} {z_obt:>14,.2f} {delta:>6.1f}%")

    print("\n  UBS ótimas Lado B (artigo): Vila Esperança, Vila Odete, Jardim Paineiras")
    print(f"  UBS ótimas Lado B (modelo): {', '.join(modelo_B_otimo.localizacoes)}")

    secao("EXECUÇÃO CONCLUÍDA — imagens salvas em: " + OUTPUT_DIR)


if __name__ == "__main__":
    main()