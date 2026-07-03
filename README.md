# Localizar Unidade de Saúde em Itatiaia/RJ

Modelo de otimização **p-mediana** aplicado à localização de Unidades Básicas de Saúde (UBS) no município de Itatiaia/RJ. O projeto reproduz e valida os resultados de um estudo de caso, comparando a rede de UBS atualmente em operação com soluções ótimas geradas via programação linear inteira (Gurobi), incluindo cenários de expansão da rede.

## Sobre o projeto

O município é dividido em dois grupos de bairros ("Lado A" e "Lado B"), cada um analisado separadamente:

- **Lado A** – rede atual com 1 UBS; solução ótima (p=1) e cenário de expansão (p=2).
- **Lado B** – rede atual com 3 UBS; solução ótima (p=3) e três cenários de expansão (p=4, 5 e 6).

Para cada cenário, o modelo calcula a localização ótima das UBS que minimiza a soma ponderada das distâncias entre a população de cada bairro e a unidade de saúde que a atende (função de carga-distância), e compara o resultado com os valores obtidos no artigo de referência.

## Estrutura do repositório

```
.
├── main.py                          # Script principal: carrega dados, roda os cenários e gera os gráficos
├── data/
│   └── itatiaia_ubs_dados.json      # Dados de bairros, população, UBS e matriz de distâncias
├── src/
│   ├── p_mediana.py                 # Classe PMediana: formulação e resolução do modelo via Gurobi
│   └── visualizacao.py              # Funções de plotagem da rede (matplotlib + networkx)
├── output/                          # Imagens geradas pela execução (redes, comparações, expansões)
└── Relatório...pdf                  # Artigo/relatório do projeto
```

## Requisitos

- Python 3.10+
- [Gurobi](https://www.gurobi.com/) com licença ativa (acadêmica ou comercial) e o pacote `gurobipy`
- Dependências Python:
  - `gurobipy`
  - `networkx`
  - `matplotlib`

Instale as dependências com:

```bash
pip install gurobipy networkx matplotlib
```

> **Nota:** o `gurobipy` requer uma licença válida do Gurobi Optimizer instalada e configurada na máquina para resolver os modelos.

## Como executar

A partir da raiz do repositório:

```bash
python main.py
```

O script irá:

1. Carregar os dados de `data/itatiaia_ubs_dados.json`;
2. Calcular o valor objetivo (Zmín) dos cenários atuais dos Lados A e B;
3. Resolver o modelo p-mediana para as soluções ótimas e para os cenários de expansão;
4. Gerar as imagens de rede/comparação em `output/`;
5. Imprimir no terminal um resumo comparativo entre os resultados do artigo e os obtidos pelo modelo.

## Saídas geradas

As imagens são salvas em `output/`:

| Arquivo | Descrição |
|---|---|
| `lado_A_rede_atual.png` | Rede de bairros e UBS atuais — Lado A |
| `lado_A_comparacao.png` | Comparação cenário atual vs. solução ótima — Lado A |
| `lado_A_expansao.png` | Cenário de expansão (p=2) — Lado A |
| `lado_B_rede_atual.png` | Rede de bairros e UBS atuais — Lado B |
| `lado_B_comparacao.png` | Comparação cenário atual vs. solução ótima — Lado B |
| `lado_B_expansao_cenario1.png` | Expansão p=4 — Lado B |
| `lado_B_expansao_cenario2.png` | Expansão p=5 — Lado B |
| `lado_B_expansao_cenario3.png` | Expansão p=6 — Lado B |

## Referência

O modelo segue a formulação clássica do problema p-mediana descrita em **Daskin & Maass (2015)**, e os resultados são comparados com os valores apresentados no relatório incluído neste repositório (`Relatório... Itatiaia_RJ.pdf`).

## Licença

Este projeto é disponibilizado para fins acadêmicos e educacionais.
