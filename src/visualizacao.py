"""
visualizacao.py
Visualização simplificada e limpa para o problema da p-mediana.
"""

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx

COR_NO_COMUM = "#AED6F1"
COR_UBS_ATUAL = "#E74C3C"
COR_UBS_OTIMA = "#2ECC71"
COR_UBS_NOVA = "#F39C12"

COR_ARESTA = "#D5DBDB"
COR_ARESTA_AT = "#2980B9"
COR_ARESTA_OT = "#27AE60"
COR_FUNDO = "#FDFEFE"


def _posicoes(bairros_info):
    pos = {}
    for b in bairros_info:
        lat = b["coordenadas_aproximadas"]["lat"]
        lng = b["coordenadas_aproximadas"]["lng"]
        x = (lng + 44.58) * 111
        y = -(lat + 22.49) * 111
        pos[b["nome"]] = (x, y)
    return pos


def _construir_grafo(bairros, distancias, limiar_km=1.8):
    G = nx.Graph()
    G.add_nodes_from(bairros)
    for i in bairros:
        for j in bairros:
            if i < j and distancias[i][j] <= limiar_km:
                G.add_edge(i, j, weight=round(distancias[i][j], 1))
    return G


def _desenhar(ax, G, pos, ubs_atuais, ubs_otimas=None, atribuicoes=None, expansao=False):

    nx.draw_networkx_edges(
        G, pos, ax=ax,
        edge_color=COR_ARESTA,
        width=0.8,
        alpha=0.18
    )

    cores = []
    tamanhos = []

    for n in G.nodes():

        if expansao:
            if n in ubs_atuais:
                cores.append(COR_UBS_ATUAL)
                tamanhos.append(1500)
            elif ubs_otimas and n in ubs_otimas:
                cores.append(COR_UBS_NOVA)
                tamanhos.append(1500)
            else:
                cores.append(COR_NO_COMUM)
                tamanhos.append(800)

        else:
            if ubs_otimas is not None:
                if n in ubs_otimas:
                    cores.append(COR_UBS_OTIMA)
                    tamanhos.append(1500)
                else:
                    cores.append(COR_NO_COMUM)
                    tamanhos.append(800)
            else:
                if n in ubs_atuais:
                    cores.append(COR_UBS_ATUAL)
                    tamanhos.append(1500)
                else:
                    cores.append(COR_NO_COMUM)
                    tamanhos.append(800)

    if atribuicoes:
        for bairro, ubs in atribuicoes.items():
            if bairro == ubs:
                continue

            cor = COR_ARESTA_OT if ubs_otimas is not None else COR_ARESTA_AT

            ax.plot(
                [pos[bairro][0], pos[ubs][0]],
                [pos[bairro][1], pos[ubs][1]],
                color=cor,
                linewidth=2.5,
                alpha=0.9,
                zorder=1
            )

            xm = (pos[bairro][0] + pos[ubs][0]) / 2
            ym = (pos[bairro][1] + pos[ubs][1]) / 2

            ax.text(
                xm,
                ym,
                "",
                fontsize=7,
                bbox=dict(facecolor="white", alpha=0.6, edgecolor="none")
            )

    nx.draw_networkx_nodes(
        G,
        pos,
        ax=ax,
        node_color=cores,
        node_size=tamanhos,
        edgecolors="#2C3E50",
        linewidths=1.4
    )

    labels = {n: n for n in G.nodes()}
    nx.draw_networkx_labels(
        G,
        pos,
        labels,
        ax=ax,
        font_size=8,
        font_weight="bold"
    )

    xs = [v[0] for v in pos.values()]
    ys = [v[1] for v in pos.values()]
    mx = (max(xs)-min(xs))*0.08+0.3
    my = (max(ys)-min(ys))*0.08+0.3
    ax.set_xlim(min(xs)-mx,max(xs)+mx)
    ax.set_ylim(min(ys)-my,max(ys)+my)
    ax.axis("off")


def plotar_rede(titulo,bairros_info,distancias,ubs_atuais,
                ubs_otimas=None,atribuicoes=None,
                caminho_saida="rede.png",lado=None):

    if lado:
        bairros_info=[b for b in bairros_info if b["lado"]==lado]

    nomes=[b["nome"] for b in bairros_info]
    pos=_posicoes(bairros_info)
    G=_construir_grafo(nomes,distancias)

    expansao=False
    if ubs_otimas:
        novas=[x for x in ubs_otimas if x not in ubs_atuais]
        expansao=len(novas)>0

    fig,ax=plt.subplots(figsize=(10,7))
    fig.patch.set_facecolor(COR_FUNDO)
    ax.set_facecolor(COR_FUNDO)

    _desenhar(ax,G,pos,ubs_atuais,ubs_otimas,atribuicoes,expansao)

    legenda=[
        mpatches.Patch(color=COR_NO_COMUM,label="Bairro"),
        mpatches.Patch(color=COR_UBS_ATUAL,label="UBS atual"),
    ]

    if ubs_otimas:
        if expansao:
            legenda.append(mpatches.Patch(color=COR_UBS_NOVA,label="Nova UBS"))
        else:
            legenda.append(mpatches.Patch(color=COR_UBS_OTIMA,label="UBS ótima"))

    ax.legend(handles=legenda,loc="lower right",framealpha=0.95)

    ax.set_title(titulo,fontweight="bold",fontsize=15)
    plt.tight_layout()
    plt.savefig(caminho_saida,dpi=220,bbox_inches="tight")
    plt.close(fig)


def plotar_comparacao(titulo,bairros_info,distancias,
                      ubs_atuais,ubs_otimas,
                      atrib_atuais,atrib_otimas,
                      caminho_saida="comparacao.png",lado=None):

    if lado:
        bairros_info=[b for b in bairros_info if b["lado"]==lado]

    nomes=[b["nome"] for b in bairros_info]
    pos=_posicoes(bairros_info)
    G=_construir_grafo(nomes,distancias)

    fig,axes=plt.subplots(1,2,figsize=(16,7))
    fig.patch.set_facecolor(COR_FUNDO)
    fig.suptitle(titulo,fontweight="bold",fontsize=16)

    _desenhar(
        axes[0],G,pos,
        ubs_atuais=ubs_atuais,
        ubs_otimas=None,
        atribuicoes=atrib_atuais,
        expansao=False
    )
    axes[0].set_title("Cenário Atual")

    _desenhar(
        axes[1],G,pos,
        ubs_atuais=[],
        ubs_otimas=ubs_otimas,
        atribuicoes=atrib_otimas,
        expansao=False
    )
    axes[1].set_title("Solução Ótima")

    axes[0].legend(handles=[
        mpatches.Patch(color=COR_NO_COMUM,label="Bairro"),
        mpatches.Patch(color=COR_UBS_ATUAL,label="UBS atual")
    ],loc="lower right")

    axes[1].legend(handles=[
        mpatches.Patch(color=COR_NO_COMUM,label="Bairro"),
        mpatches.Patch(color=COR_UBS_OTIMA,label="UBS ótima")
    ],loc="lower right")

    plt.tight_layout()
    plt.savefig(caminho_saida,dpi=220,bbox_inches="tight")
    plt.close(fig)
