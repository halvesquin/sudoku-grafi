# Figuras do relatório: Sudoku por coloração de grafos
#
# Lê o dados_referencia.json (gerado pelo sudoku_grafos.py) e desenha, com
# NetworkX e Matplotlib, as figuras do relatório; com PyVis, o grafo interativo.
#
# Uso:
#   pip install networkx matplotlib pyvis
#   python sudoku_grafos.py      (gera o dados_referencia.json)
#   python figuras.py            (gera a pasta figuras/)

import json
import os
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

with open("dados_referencia.json", encoding="utf-8") as arq:
    dados = json.load(arq)
os.makedirs("figuras", exist_ok=True)

# As mesmas 9 cores do index.html.
CORES = {1: "#e4572e", 2: "#f2a541", 3: "#9bc53d", 4: "#2a9d8f", 5: "#3a86ff",
         6: "#7b4fbf", 7: "#f06292", 8: "#8d6e4f", 9: "#5c6b80"}
TEXTO_CLARO = [1, 4, 5, 6, 8, 9]
TINTA = "#151a26"
VAZIO = "#e6e9f0"
COR_TIPO = {"linha": "#2563eb", "coluna": "#db2777", "bloco": "#059669"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.titlesize": 13,
                     "axes.titleweight": "bold", "figure.dpi": 150, "savefig.bbox": "tight"})

# O grafo, montado a partir das arestas que o Python gravou.
G = nx.Graph()
G.add_nodes_from(range(81))
for u, v, tipo in dados["grafo"]["arestas"]:
    G.add_edge(u, v, tipo=tipo)

# Cada vértice na posição da sua célula, com um espaço a mais entre os blocos.
pos = {}
for v in range(81):
    linha = v // 9
    coluna = v % 9
    pos[v] = (coluna + (coluna // 3) * 0.45, -(linha + (linha // 3) * 0.45))

pistas = [int(c) for c in dados["exemplo"]["tabuleiro"]]
solucao = [int(c) for c in dados["exemplo"]["solucao"]]


def desenhar_nos(ax, grade):
    cores = []
    bordas = []
    larguras = []
    for v in range(81):
        cores.append(CORES[grade[v]] if grade[v] else VAZIO)
        bordas.append(TINTA if pistas[v] else "white")
        larguras.append(2.2 if pistas[v] else 0.8)
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=cores, edgecolors=bordas, linewidths=larguras, node_size=330)
    for v in range(81):
        if grade[v]:
            ax.text(pos[v][0], pos[v][1], str(grade[v]), ha="center", va="center", fontsize=9,
                    fontweight="bold" if pistas[v] else "normal",
                    color="white" if grade[v] in TEXTO_CLARO else TINTA)


# ---------- Figura 1: o grafo e a vizinhança de um vértice ----------
fig, (a, b) = plt.subplots(1, 2, figsize=(13, 6.4))
nx.draw_networkx_edges(G, pos, ax=a, edge_color=TINTA, alpha=0.12, width=0.6,
                       arrows=True, arrowstyle="-", connectionstyle="arc3,rad=0.18")
nx.draw_networkx_nodes(G, pos, ax=a, node_color=TINTA, node_size=40)
a.set_title("G = (V, E): 81 vértices e 810 arestas")
centro = 40
outras = [(u, v) for u, v in G.edges if centro not in (u, v)]
nx.draw_networkx_edges(G, pos, ax=b, edgelist=outras, edge_color=TINTA, alpha=0.05, width=0.5,
                       arrows=True, arrowstyle="-", connectionstyle="arc3,rad=0.18")
for tipo in COR_TIPO:
    lista = [(centro, u) for u in G[centro] if G[centro][u]["tipo"] == tipo]
    nx.draw_networkx_edges(G, pos, ax=b, edgelist=lista, edge_color=COR_TIPO[tipo], width=2.2,
                           style="--" if tipo == "bloco" else "-", arrows=True, arrowstyle="-",
                           connectionstyle="arc3,rad=0.18")
cores_nos = []
tamanhos = []
for v in G.nodes:
    if v == centro:
        cores_nos.append(TINTA)
        tamanhos.append(160)
    elif v in G[centro]:
        cores_nos.append("#9aa3b5")
        tamanhos.append(60)
    else:
        cores_nos.append("#d6dbe4")
        tamanhos.append(60)
nx.draw_networkx_nodes(G, pos, ax=b, node_color=cores_nos, node_size=tamanhos)
b.set_title("A vizinhança da célula (5, 5): grau 20")
b.legend(handles=[Line2D([], [], color=COR_TIPO["linha"], lw=2.2, label="mesma linha (8)"),
                  Line2D([], [], color=COR_TIPO["coluna"], lw=2.2, label="mesma coluna (8)"),
                  Line2D([], [], color=COR_TIPO["bloco"], lw=2.2, ls="--", label="mesmo bloco (4)")],
         loc="lower center", bbox_to_anchor=(0.5, -0.12), ncol=3, frameon=False)
for ax in (a, b):
    ax.set_aspect("equal")
    ax.axis("off")
fig.savefig("figuras/fig1_grafo_e_vizinhanca.png")
plt.close(fig)
print("figuras/fig1_grafo_e_vizinhanca.png")

# ---------- Figura 2: pré-coloração e coloração final ----------
fig, (a, b) = plt.subplots(1, 2, figsize=(13, 6.4))
for ax, grade, titulo in ((a, pistas, "Pré-coloração: as 30 pistas do enunciado"),
                          (b, solucao, f"Coloração própria com 9 cores (DSatur: {dados['exemplo']['tentativas']} tentativas)")):
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color=TINTA, alpha=0.06, width=0.5,
                           arrows=True, arrowstyle="-", connectionstyle="arc3,rad=0.18")
    desenhar_nos(ax, grade)
    ax.set_title(titulo)
    ax.set_aspect("equal")
    ax.axis("off")
fig.savefig("figuras/fig2_pre_coloracao.png")
plt.close(fig)
print("figuras/fig2_pre_coloracao.png")

# ---------- Figura 3: o DSatur passo a passo, com a saturação ----------
def desenhar_tabuleiro(ax, grade, atual):
    for v in range(81):
        linha = v // 9
        coluna = v % 9
        x = coluna
        y = 8 - linha
        cor = grade[v]
        ax.add_patch(Rectangle((x, y), 1, 1, facecolor=CORES[cor] if cor else "white", edgecolor="#d6dbe4", lw=0.6))
        if cor:
            ax.text(x + 0.5, y + 0.5, str(cor), ha="center", va="center", fontsize=11,
                    fontweight="bold" if pistas[v] else "normal",
                    color="white" if cor in TEXTO_CLARO else TINTA)
        else:
            saturacao = len(set(grade[u] for u in dados["grafo"]["vizinhos"][v] if grade[u]))
            ax.text(x + 0.12, y + 0.82, str(saturacao), ha="left", va="center", fontsize=6.5, color="#596173")
        if v == atual:
            ax.add_patch(Rectangle((x + 0.05, y + 0.05), 0.9, 0.9, fill=False, edgecolor=TINTA, lw=2.4))
    for i in range(0, 10, 3):
        ax.plot([0, 9], [i, i], color=TINTA, lw=1.6)
        ax.plot([i, i], [0, 9], color=TINTA, lw=1.6)
    ax.set_xlim(-0.05, 9.05)
    ax.set_ylim(-0.05, 9.05)
    ax.set_aspect("equal")
    ax.axis("off")


marcos = [0, 12, 30, dados["exemplo"]["tentativas"]]
quadros = {}
grade = list(pistas)
feitas = 0
for p in dados["exemplo"]["passos"]:
    if p["tipo"] == "escolher" and feitas in marcos and feitas not in quadros:
        quadros[feitas] = (list(grade), p["v"], p["saturacao"])
    if p["tipo"] == "atribuir":
        grade[p["v"]] = p["cor"]
        feitas += 1
    elif p["tipo"] == "desfazer":
        grade[p["v"]] = 0
quadros[feitas] = (list(grade), None, None)
fig, eixos = plt.subplots(1, 4, figsize=(16, 4.6))
for i in range(4):
    g, escolhido, sat = quadros[marcos[i]]
    desenhar_tabuleiro(eixos[i], g, escolhido)
    if escolhido is None:
        eixos[i].set_title(f"Fim: {marcos[i]} cores atribuídas")
    else:
        eixos[i].set_title(f"Após {marcos[i]} atribuições\npróxima: ({escolhido // 9 + 1}, {escolhido % 9 + 1}), saturação {sat}", fontsize=11)
fig.suptitle("DSatur no exemplo do enunciado: o número pequeno em cada célula vazia é a saturação", fontsize=12, y=1.03)
fig.savefig("figuras/fig3_dsatur_passo_a_passo.png")
plt.close(fig)
print("figuras/fig3_dsatur_passo_a_passo.png")

# ---------- Figura 4: comparação e cauda pesada ----------
fig, (a, b) = plt.subplots(1, 2, figsize=(14, 5.4), gridspec_kw={"width_ratios": [1.25, 1]})
pistas_testadas = []
medianas = {"DSatur com reinícios": [], "Backtracking simples": []}
completos_guloso = 0
total_guloso = 0
completos_bt = 0
total_bt = 0
for linha_k in dados["comparacao"]:
    if linha_k["pistas"] > 50:
        continue
    pistas_testadas.append(linha_k["pistas"])
    for alg in linha_k["algoritmos"]:
        if alg["nome"] in medianas:
            medianas[alg["nome"]].append(alg["mediana_tentativas"])
        if alg["nome"] == "Guloso (Welsh–Powell)":
            completos_guloso += alg["completos"]
            total_guloso += alg["tabuleiros"]
        if alg["nome"] == "Backtracking simples":
            completos_bt += alg["completos"]
            total_bt += alg["tabuleiros"]
estilos = {"DSatur com reinícios": (TINTA, "o"), "Backtracking simples": ("#3a86ff", "^")}
for nome in estilos:
    cor, marca = estilos[nome]
    a.plot(pistas_testadas, medianas[nome], marker=marca, color=cor, lw=2.4)
    altura = 560 if nome == "Backtracking simples" else 46
    a.text(20.5, altura, nome, ha="left", va="center", fontsize=10, color=cor, fontweight="bold")
a.set_yscale("log")
a.set_xlabel("Número de pistas")
a.set_ylabel("Tentativas (mediana, escala log)")
a.set_title("O DSatur precisa de muito menos tentativas")
a.set_xticks(pistas_testadas)
a.set_xlim(pistas_testadas[0] - 2, pistas_testadas[-1] + 2)
a.grid(axis="y", color="#e6e9f0")
a.spines[["top", "right"]].set_visible(False)
limite_txt = f"{dados['limite_comparacao']:,}".replace(",", ".")
a.text(0.98, 0.97, f"Guloso (Welsh–Powell):\ncompletou {completos_guloso} de {total_guloso};\nsem voltar atrás, trava.\n\n"
       f"Backtracking simples:\n{completos_bt} de {total_bt} dentro do\nlimite de {limite_txt} tentativas.",
       transform=a.transAxes, ha="right", va="top", fontsize=9, color="#596173")

valores = [dados["cauda"]["sem_reinicios"]["valores"], dados["cauda"]["com_reinicios"]["valores"]]
b.boxplot(valores, orientation="horizontal", whis=(0, 100), widths=0.5,
          medianprops={"color": TINTA, "lw": 2}, boxprops={"color": "#596173"},
          whiskerprops={"color": "#596173"}, capprops={"color": "#596173"})
b.set_xscale("log")
b.set_yticks([1, 2], ["sem reinícios", "com reinícios"])
for i in range(2):
    maximo = max(valores[i])
    b.annotate("máx. " + f"{maximo:,}".replace(",", "."), (maximo, i + 1), xytext=(0, 14),
               textcoords="offset points", ha="right", fontsize=9)
    b.annotate(f"mediana {statistics.median(valores[i]):.0f}", (statistics.median(valores[i]), i + 1),
               xytext=(0, -20), textcoords="offset points", ha="center", fontsize=9, color="#596173")
b.set_xlabel("Tentativas por tabuleiro (escala log)")
b.set_title(f"{len(valores[0])} tabuleiros de 17 pistas: os reinícios cortam a cauda")
b.grid(axis="x", color="#e6e9f0")
b.spines[["top", "right"]].set_visible(False)
fig.savefig("figuras/fig4_comparacao.png")
plt.close(fig)
print("figuras/fig4_comparacao.png")

# ---------- Grafo interativo com PyVis ----------
try:
    from pyvis.network import Network
    rede = Network(height="760px", width="100%", bgcolor="#ffffff", font_color=TINTA, cdn_resources="remote")
    for v in range(81):
        x, y = pos[v]
        rede.add_node(v, label=str(solucao[v]), x=x * 70, y=-y * 70, physics=False, shape="circle",
                      color={"background": CORES[solucao[v]], "border": TINTA if pistas[v] else CORES[solucao[v]]},
                      borderWidth=3 if pistas[v] else 1,
                      font={"color": "white" if solucao[v] in TEXTO_CLARO else TINTA, "size": 18},
                      title=f"Célula ({v // 9 + 1}, {v % 9 + 1}), cor {solucao[v]}" + (", pista" if pistas[v] else ""))
    for u, v, tipo in dados["grafo"]["arestas"]:
        rede.add_edge(u, v, color={"color": "rgba(21,26,38,0.10)", "highlight": COR_TIPO[tipo]}, width=1)
    rede.set_options('{"physics": {"enabled": false}, "edges": {"smooth": {"type": "curvedCW", "roundness": 0.16}},'
                     ' "interaction": {"hover": true, "dragNodes": false}}')
    rede.write_html("figuras/grafo_interativo_pyvis.html", notebook=False)
    print("figuras/grafo_interativo_pyvis.html")
except ImportError:
    print("PyVis não instalado: o grafo interativo não foi gerado (pip install pyvis)")
