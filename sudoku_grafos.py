# Sudoku por coloração de grafos: o algoritmo em Python e a verificação
#
# Este programa:
#   1. monta o grafo do Sudoku (81 vértices e 810 arestas);
#   2. resolve tabuleiros com DSatur + backtracking + reinícios;
#   3. confere cada solução de dois jeitos: pelas arestas do grafo e pelas
#      regras do Sudoku (cada linha, coluna e bloco com 1 a 9);
#   4. compara com o guloso (Welsh–Powell) e com o backtracking simples;
#   5. gera dados_referencia.json e RESULTADOS.md e atualiza os dados
#      dentro do index.html (entre /*DADOS_INICIO*/ e /*DADOS_FIM*/).
#
# Ao abrir, o index.html roda o mesmo algoritmo em JavaScript nos casos de
# referência gerados aqui e mostra se chegou exatamente aos mesmos números.
#
# Uso:  python sudoku_grafos.py

import json
import math
import random
import time

# =====================================================================
# 1. O grafo G = (V, E)
#    Vértice v = célula (linha, coluna), com v = 9 * linha + coluna.
#    Aresta entre duas células da mesma linha, coluna ou bloco 3x3.
#    Cores = dígitos 1 a 9; cor 0 = célula vazia; pistas = pré-coloração.
# =====================================================================

vizinhos = []
for v in range(81):
    linha_v = v // 9
    coluna_v = v % 9
    bloco_v = (linha_v // 3) * 3 + coluna_v // 3
    lista = []
    for u in range(81):
        if u == v:
            continue
        linha_u = u // 9
        coluna_u = u % 9
        bloco_u = (linha_u // 3) * 3 + coluna_u // 3
        if linha_u == linha_v or coluna_u == coluna_v or bloco_u == bloco_v:
            lista.append(u)
    vizinhos.append(lista)

# Cada aresta uma vez (u < v), com o motivo da adjacência.
arestas = []
for u in range(81):
    for v in vizinhos[u]:
        if u < v:
            if u // 9 == v // 9:
                tipo = "linha"
            elif u % 9 == v % 9:
                tipo = "coluna"
            else:
                tipo = "bloco"
            arestas.append((u, v, tipo))

# Tabuleiro da Figura 1 do enunciado (30 pistas) e a solução conhecida.
EXEMPLO = []
for c in "530070000600195000098000060800060003400803001700020006060000280000419005000080079":
    EXEMPLO.append(int(c))
SOLUCAO_EXEMPLO = []
for c in "534678912672195348198342567859761423426853791713924856961537284287419635345286179":
    SOLUCAO_EXEMPLO.append(int(c))

LIMITE_TENTATIVAS = 5_000_000
LIMITE_PASSOS = 200_000


# =====================================================================
# 2. Funções (só as necessárias)
# =====================================================================

def criar_aleatorio(semente):
    """Gerador mulberry32: o mesmo do JavaScript, para a mesma semente dar o mesmo tabuleiro."""
    estado = [semente & 0xFFFFFFFF]

    def aleatorio():
        estado[0] = (estado[0] + 0x6D2B79F5) & 0xFFFFFFFF
        t = estado[0]
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296

    return aleatorio


def embaralhar(lista, aleatorio):
    """Fisher–Yates, na mesma ordem de sorteios do JavaScript."""
    i = len(lista) - 1
    while i > 0:
        j = math.floor(aleatorio() * (i + 1))
        lista[i], lista[j] = lista[j], lista[i]
        i -= 1
    return lista


def conflitos(grade):
    """Vértices com algum vizinho da mesma cor (vazios não contam)."""
    resultado = set()
    for u, v, tipo in arestas:
        if grade[u] != 0 and grade[u] == grade[v]:
            resultado.add(u)
            resultado.add(v)
    return resultado


def coloracao_propria(grade, pistas):
    """Visão do grafo: 81 cores de 1 a 9, pistas intactas e as 810 arestas com pontas de cores diferentes."""
    for v in range(81):
        if grade[v] < 1 or grade[v] > 9:
            return False
        if pistas[v] != 0 and pistas[v] != grade[v]:
            return False
    for u, v, tipo in arestas:
        if grade[u] == grade[v]:
            return False
    return True


def regras_do_sudoku(grade):
    """Visão do Sudoku, sem usar o grafo: cada linha, coluna e bloco tem exatamente os números de 1 a 9."""
    for i in range(9):
        linha = set()
        coluna = set()
        bloco = set()
        for j in range(9):
            linha.add(grade[9 * i + j])
            coluna.add(grade[9 * j + i])
            bloco.add(grade[9 * ((i // 3) * 3 + j // 3) + (i % 3) * 3 + j % 3])
        if linha != set(range(1, 10)) or coluna != set(range(1, 10)) or bloco != set(range(1, 10)):
            return False
    return True


def novo_estado(tabuleiro):
    """Coloração parcial. Para cada vértice guarda quantos vizinhos têm cada cor,
    a saturação (cores distintas entre os vizinhos) e quantos vizinhos estão sem cor."""
    e = {"cor": list(tabuleiro), "contagem": [0] * 810, "saturacao": [0] * 81,
         "grau_livre": [0] * 81, "livres": 0}
    for v in range(81):
        if tabuleiro[v] == 0:
            e["livres"] += 1
        for u in vizinhos[v]:
            if tabuleiro[u] == 0:
                e["grau_livre"][v] += 1
    for v in range(81):
        c = tabuleiro[v]
        if c != 0:
            for u in vizinhos[v]:
                if e["contagem"][u * 10 + c] == 0:
                    e["saturacao"][u] += 1
                e["contagem"][u * 10 + c] += 1
    return e


def colorir(e, v, c):
    e["cor"][v] = c
    e["livres"] -= 1
    for u in vizinhos[v]:
        e["grau_livre"][u] -= 1
        if e["contagem"][u * 10 + c] == 0:
            e["saturacao"][u] += 1
        e["contagem"][u * 10 + c] += 1


def descolorir(e, v):
    c = e["cor"][v]
    e["cor"][v] = 0
    e["livres"] += 1
    for u in vizinhos[v]:
        e["grau_livre"][u] += 1
        e["contagem"][u * 10 + c] -= 1
        if e["contagem"][u * 10 + c] == 0:
            e["saturacao"][u] -= 1


def cores_livres(e, v):
    """Candidatos da célula: cores que nenhum vizinho usa (são 9 - saturação)."""
    lista = []
    for c in range(1, 10):
        if e["contagem"][v * 10 + c] == 0:
            lista.append(c)
    return lista


def busca(tabuleiro, aleatorio=None, gravar=False, limite_passos=LIMITE_PASSOS,
          limite_tentativas=LIMITE_TENTATIVAS, max_solucoes=1):
    """DSatur com backtracking.
    1. escolhe o vértice sem cor de MAIOR saturação (desempate: mais vizinhos sem cor; depois menor índice);
    2. tenta, em ordem, cada cor que nenhum vizinho usa;
    3. sem cor possível = beco sem saída: desfaz a última escolha e tenta a próxima cor."""
    r = {"completo": False, "tentativas": 0, "retrocessos": 0, "excedeu_limite": False,
         "contraditorio": False, "solucoes": [], "passos": [], "passos_cortados": False}
    if len(conflitos(tabuleiro)) > 0:
        r["contraditorio"] = True
        r["solucao"] = list(tabuleiro)
        return r
    e = novo_estado(tabuleiro)

    def passo(p):
        if gravar:
            if len(r["passos"]) < limite_passos:
                r["passos"].append(p)
            else:
                r["passos_cortados"] = True

    def escolher():
        melhor = -1
        empates = []
        for v in range(81):
            if e["cor"][v] != 0:
                continue
            s = e["saturacao"][v]
            g = e["grau_livre"][v]
            if melhor == -1 or s > e["saturacao"][melhor] or (s == e["saturacao"][melhor] and g > e["grau_livre"][melhor]):
                melhor = v
                empates = [v]
            elif s == e["saturacao"][melhor] and g == e["grau_livre"][melhor]:
                empates.append(v)
        if aleatorio is not None and len(empates) > 1:
            return empates[math.floor(aleatorio() * len(empates))]
        return melhor

    def buscar():
        # devolve True para PARAR (soluções suficientes ou limite estourado)
        if e["livres"] == 0:
            r["solucoes"].append(list(e["cor"]))
            return len(r["solucoes"]) >= max_solucoes
        v = escolher()
        candidatos = cores_livres(e, v)
        if aleatorio is not None:
            embaralhar(candidatos, aleatorio)
        passo({"tipo": "escolher", "v": v, "saturacao": e["saturacao"][v], "candidatos": list(candidatos)})
        if len(candidatos) == 0:
            passo({"tipo": "beco", "v": v})
            return False
        for c in candidatos:
            if r["tentativas"] >= limite_tentativas:
                r["excedeu_limite"] = True
                return True
            r["tentativas"] += 1
            colorir(e, v, c)
            passo({"tipo": "atribuir", "v": v, "cor": c})
            if buscar():
                return True
            descolorir(e, v)
            r["retrocessos"] += 1
            passo({"tipo": "desfazer", "v": v, "cor": c})
        return False

    buscar()
    r["completo"] = not r["excedeu_limite"] and len(r["solucoes"]) > 0
    if len(r["solucoes"]) > 0:
        r["solucao"] = r["solucoes"][0]
    else:
        r["solucao"] = list(e["cor"])
    return r


def busca_com_reinicios(tabuleiro, max_solucoes=1, gravar=False, limite_passos=LIMITE_PASSOS,
                        limite_tentativas=LIMITE_TENTATIVAS, limite_inicial=100):
    """Reinícios contra a "cauda pesada": cada rodada tem um limite (100, 200, 400, ...).
    Se estourar, recomeça das pistas com outro desempate (semente = número da rodada).
    O limite cresce sempre, então nenhuma solução se perde."""
    total_tentativas = 0
    total_retrocessos = 0
    passos = []
    cortados = False
    rodada = 0
    while True:
        limite_rodada = min(limite_inicial * 2 ** rodada, limite_tentativas - total_tentativas)
        if rodada > 0 and gravar:
            if len(passos) < limite_passos:
                passos.append({"tipo": "reiniciar", "rodada": rodada, "limite": limite_rodada})
            else:
                cortados = True
        aleatorio = None
        if rodada > 0:
            aleatorio = criar_aleatorio(rodada)
        r = busca(tabuleiro, aleatorio, gravar, limite_passos - len(passos), limite_rodada, max_solucoes)
        total_tentativas += r["tentativas"]
        total_retrocessos += r["retrocessos"]
        for p in r["passos"]:
            passos.append(p)
        cortados = cortados or r["passos_cortados"]
        if r["contraditorio"] or not r["excedeu_limite"] or total_tentativas >= limite_tentativas:
            r["tentativas"] = total_tentativas
            r["retrocessos"] = total_retrocessos
            r["reinicios"] = rodada
            r["passos"] = passos
            r["passos_cortados"] = cortados
            return r
        rodada += 1


def resolver_dsatur(tabuleiro, reinicios=True, gravar=False, limite_tentativas=LIMITE_TENTATIVAS):
    if reinicios:
        return busca_com_reinicios(tabuleiro, 1, gravar, LIMITE_PASSOS, limite_tentativas)
    r = busca(tabuleiro, None, gravar, LIMITE_PASSOS, limite_tentativas, 1)
    r["reinicios"] = 0
    return r


def contar_solucoes(tabuleiro, limite=2):
    """Procura até 2 soluções: 1 = solução única; 2 = há pelo menos duas."""
    r = busca_com_reinicios(tabuleiro, limite)
    return {"quantidade": len(r["solucoes"]), "solucoes": r["solucoes"],
            "tentativas": r["tentativas"], "excedeu_limite": r["excedeu_limite"]}


def gerar_tabuleiro(pistas, aleatorio):
    """Colore o grafo vazio com DSatur sorteando os desempates (um Sudoku completo)
    e mantém só k células sorteadas como pistas. Sempre tem ao menos uma solução."""
    if not isinstance(pistas, int) or pistas < 17 or pistas > 81:
        raise ValueError("A quantidade de pistas deve ser um inteiro de 17 a 81.")
    completo = busca([0] * 81, aleatorio)["solucao"]
    posicoes = embaralhar(list(range(81)), aleatorio)
    tabuleiro = [0] * 81
    for v in posicoes[:pistas]:
        tabuleiro[v] = completo[v]
    return tabuleiro, completo


def resolver_guloso(tabuleiro):
    """Guloso no estilo Welsh–Powell: ordena os vazios por grau (só vizinhos vazios,
    porque no grafo inteiro todos têm grau 20) e dá a menor cor livre. Nunca volta atrás."""
    e = novo_estado(tabuleiro)
    ordem = []
    for v in range(81):
        if e["cor"][v] == 0:
            ordem.append(v)
    ordem.sort(key=lambda v: (-e["grau_livre"][v], v))
    sem_cor = 0
    tentativas = 0
    for v in ordem:
        livres = cores_livres(e, v)
        if len(livres) == 0:
            sem_cor += 1
        else:
            tentativas += 1
            colorir(e, v, livres[0])
    return {"solucao": list(e["cor"]), "completo": sem_cor == 0, "sem_cor": sem_cor,
            "tentativas": tentativas, "retrocessos": 0}


def resolver_backtracking_simples(tabuleiro, limite_tentativas=LIMITE_TENTATIVAS):
    """Backtracking sem heurística: células vazias em ordem de leitura, cores de 1 a 9."""
    r = {"completo": False, "tentativas": 0, "retrocessos": 0, "excedeu_limite": False}
    e = novo_estado(tabuleiro)
    vazias = []
    for v in range(81):
        if e["cor"][v] == 0:
            vazias.append(v)

    def buscar(i):
        if i == len(vazias):
            return True
        v = vazias[i]
        for c in range(1, 10):
            if e["contagem"][v * 10 + c] != 0:
                continue
            if r["tentativas"] >= limite_tentativas:
                r["excedeu_limite"] = True
                return True
            r["tentativas"] += 1
            colorir(e, v, c)
            if buscar(i + 1):
                return True
            descolorir(e, v)
            r["retrocessos"] += 1
        return False

    terminou = buscar(0)
    r["completo"] = terminou and not r["excedeu_limite"]
    r["solucao"] = list(e["cor"])
    return r


def mediana(valores):
    ordenados = sorted(valores)
    meio = len(ordenados) // 2
    if len(ordenados) % 2 == 1:
        return ordenados[meio]
    return (ordenados[meio - 1] + ordenados[meio]) / 2


# =====================================================================
# 3. Verificação
# =====================================================================

inicio_total = time.perf_counter()
erros = []

# --- o grafo ---
for v in range(81):
    if len(vizinhos[v]) != 20:
        erros.append(f"vértice {v} tem grau {len(vizinhos[v])}, deveria ter 20")
    for u in vizinhos[v]:
        if v not in vizinhos[u]:
            erros.append(f"aresta {v}-{u} não é simétrica")
if len(arestas) != 810:
    erros.append(f"o grafo tem {len(arestas)} arestas, deveria ter 810")
cliques = []
for i in range(9):
    cliques.append([9 * i + j for j in range(9)])
    cliques.append([9 * j + i for j in range(9)])
    cliques.append([9 * ((i // 3) * 3 + j // 3) + (i % 3) * 3 + j % 3 for j in range(9)])
for clique in cliques:
    for a in clique:
        for b in clique:
            if a != b and b not in vizinhos[a]:
                erros.append(f"{a} e {b} estão na mesma clique e não são vizinhos")
try:
    import networkx
    referencia = networkx.sudoku_graph(3)
    nosso = networkx.Graph()
    nosso.add_nodes_from(range(81))
    for u, v, tipo in arestas:
        nosso.add_edge(u, v)
    if not networkx.utils.graphs_equal(nosso, referencia):
        erros.append("o grafo é diferente do networkx.sudoku_graph()")
    conferido_networkx = True
except ImportError:
    conferido_networkx = False

# --- o exemplo do enunciado ---
r_exemplo = resolver_dsatur(EXEMPLO, gravar=True)
if r_exemplo["solucao"] != SOLUCAO_EXEMPLO:
    erros.append("o DSatur não chegou à solução conhecida do exemplo do enunciado")
unicidade_exemplo = contar_solucoes(EXEMPLO)
if unicidade_exemplo["quantidade"] != 1:
    erros.append("o exemplo do enunciado deveria ter solução única")

# A cada escolha gravada, o vértice escolhido tem a maior saturação entre os vazios.
grade = list(EXEMPLO)
for p in r_exemplo["passos"]:
    if p["tipo"] == "escolher":
        maior = -1
        for v in range(81):
            if grade[v] == 0:
                s = len(set(grade[u] for u in vizinhos[v] if grade[u] != 0))
                if s > maior:
                    maior = s
        if p["saturacao"] != maior:
            erros.append("o DSatur escolheu um vértice que não tinha a maior saturação")
    elif p["tipo"] == "atribuir":
        grade[p["v"]] = p["cor"]
    elif p["tipo"] == "desfazer":
        grade[p["v"]] = 0
if grade != r_exemplo["solucao"]:
    erros.append("os passos gravados não reconstroem a solução")

# --- lote: vários tabuleiros por quantidade de pistas ---
PISTAS_TESTADAS = [17, 20, 25, 30, 40, 50, 60, 81]
POR_QUANTIDADE = 30
LIMITE_COMPARACAO = 200_000
ALGORITMOS = ["DSatur com reinícios", "DSatur sem reinícios", "Guloso (Welsh–Powell)", "Backtracking simples"]
comparacao = []
for k in PISTAS_TESTADAS:
    dados_k = {}
    for nome in ALGORITMOS:
        dados_k[nome] = {"tentativas": [], "completos": 0, "tempo_ms": 0.0}
    for s in range(POR_QUANTIDADE):
        tabuleiro, completo = gerar_tabuleiro(k, criar_aleatorio(10_000 * k + s))
        if not coloracao_propria(completo, tabuleiro) or not regras_do_sudoku(completo):
            erros.append(f"tabuleiro gerado inválido (k={k}, semente {10_000 * k + s})")
        contagem_pistas = 0
        for x in tabuleiro:
            if x != 0:
                contagem_pistas += 1
        if contagem_pistas != k:
            erros.append(f"o tabuleiro gerado tem {contagem_pistas} pistas, deveria ter {k}")
        for nome in ALGORITMOS:
            t0 = time.perf_counter()
            if nome == "DSatur com reinícios":
                r = resolver_dsatur(tabuleiro, True, False, LIMITE_COMPARACAO)
            elif nome == "DSatur sem reinícios":
                r = resolver_dsatur(tabuleiro, False, False, LIMITE_COMPARACAO)
            elif nome == "Guloso (Welsh–Powell)":
                r = resolver_guloso(tabuleiro)
            else:
                r = resolver_backtracking_simples(tabuleiro, LIMITE_COMPARACAO)
            dados_k[nome]["tempo_ms"] += (time.perf_counter() - t0) * 1000
            dados_k[nome]["tentativas"].append(r["tentativas"])
            if r["completo"]:
                dados_k[nome]["completos"] += 1
                if not coloracao_propria(r["solucao"], tabuleiro) or not regras_do_sudoku(r["solucao"]):
                    erros.append(f"{nome} deu uma solução inválida (k={k}, semente {10_000 * k + s})")
        if not dados_k["DSatur com reinícios"]["completos"] == s + 1:
            erros.append(f"o DSatur com reinícios não resolveu um tabuleiro (k={k}, semente {10_000 * k + s})")
    linha_resumo = {"pistas": k, "algoritmos": []}
    for nome in ALGORITMOS:
        d = dados_k[nome]
        linha_resumo["algoritmos"].append({
            "nome": nome, "completos": d["completos"], "tabuleiros": POR_QUANTIDADE,
            "mediana_tentativas": mediana(d["tentativas"]), "max_tentativas": max(d["tentativas"]),
            "tempo_medio_ms": round(d["tempo_ms"] / POR_QUANTIDADE, 3),
        })
    comparacao.append(linha_resumo)
    print(f"  {k} pistas: {POR_QUANTIDADE} tabuleiros conferidos")

# --- a "cauda pesada" com 17 pistas, com e sem reinícios ---
CAUDA_TABULEIROS = 100
cauda = {"sem_reinicios": [], "com_reinicios": []}
for s in range(CAUDA_TABULEIROS):
    tabuleiro, completo = gerar_tabuleiro(17, criar_aleatorio(7919 * (s + 1) + 17))
    cauda["sem_reinicios"].append(resolver_dsatur(tabuleiro, False)["tentativas"])
    r = resolver_dsatur(tabuleiro, True)
    cauda["com_reinicios"].append(r["tentativas"])
    if not r["completo"] or not regras_do_sudoku(r["solucao"]):
        erros.append(f"o DSatur com reinícios falhou na cauda (semente {7919 * (s + 1) + 17})")
print(f"  cauda pesada: {CAUDA_TABULEIROS} tabuleiros de 17 pistas conferidos")

# --- casos de referência para o JavaScript conferir no navegador ---
casos = []
pistas_dos_casos = [17, 17, 18, 20, 22, 25, 28, 30, 35, 40, 50, 81]
for i in range(len(pistas_dos_casos)):
    semente = 1000 + i
    k = pistas_dos_casos[i]
    tabuleiro, completo = gerar_tabuleiro(k, criar_aleatorio(semente))
    r = resolver_dsatur(tabuleiro)
    sem = resolver_dsatur(tabuleiro, False)
    guloso = resolver_guloso(tabuleiro)
    casos.append({"semente": semente, "pistas": k, "tabuleiro": "".join(str(x) for x in tabuleiro),
                  "solucao": "".join(str(x) for x in r["solucao"]), "tentativas": r["tentativas"],
                  "retrocessos": r["retrocessos"], "reinicios": r["reinicios"],
                  "tentativas_sem_reinicios": sem["tentativas"], "guloso_sem_cor": guloso["sem_cor"]})
# O tabuleiro de 17 pistas em que o DSatur sem reinícios mais se perde nos nossos testes rápidos.
tabuleiro_caro, completo = gerar_tabuleiro(17, criar_aleatorio(1306652))
caro_sem = resolver_dsatur(tabuleiro_caro, False)
caro_com = resolver_dsatur(tabuleiro_caro, True)
casos.append({"semente": 1306652, "pistas": 17, "tabuleiro": "".join(str(x) for x in tabuleiro_caro),
              "solucao": "".join(str(x) for x in caro_com["solucao"]), "tentativas": caro_com["tentativas"],
              "retrocessos": caro_com["retrocessos"], "reinicios": caro_com["reinicios"],
              "tentativas_sem_reinicios": caro_sem["tentativas"],
              "guloso_sem_cor": resolver_guloso(tabuleiro_caro)["sem_cor"]})
if caro_com["tentativas"] * 10 > caro_sem["tentativas"]:
    erros.append("os reinícios deveriam reduzir muito as tentativas no tabuleiro caro")

if erros:
    for e in erros:
        print("ERRO", e)
    raise SystemExit(1)

tempo_total = time.perf_counter() - inicio_total
print(f"Tudo conferido em {tempo_total:.1f} s: grafo (grau 20, 810 arestas, 27 cliques K9"
      + (", igual ao networkx.sudoku_graph()" if conferido_networkx else "") + "), "
      + f"{len(PISTAS_TESTADAS) * POR_QUANTIDADE + CAUDA_TABULEIROS} tabuleiros resolvidos e validados.")


# =====================================================================
# 4. Saídas: JSON, RESULTADOS.md e os dados dentro do index.html
# =====================================================================

def numero_br(n):
    if isinstance(n, float) and not n.is_integer():
        return f"{n:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{int(n):,}".replace(",", ".")


cauda_resumo = {}
for chave in cauda:
    ordenados = sorted(cauda[chave])
    cauda_resumo[chave] = {"mediana": mediana(ordenados), "p99": ordenados[int(0.99 * len(ordenados))],
                           "maximo": ordenados[-1], "valores": cauda[chave]}

dados = {
    "grafo": {"vizinhos": vizinhos, "arestas": [[u, v, tipo] for u, v, tipo in arestas]},
    "exemplo": {"tabuleiro": "".join(str(x) for x in EXEMPLO), "solucao": "".join(str(x) for x in SOLUCAO_EXEMPLO),
                "tentativas": r_exemplo["tentativas"], "retrocessos": r_exemplo["retrocessos"],
                "unica": unicidade_exemplo["quantidade"] == 1, "passos": r_exemplo["passos"]},
    "casos": casos,
    "comparacao": comparacao,
    "limite_comparacao": LIMITE_COMPARACAO,
    "cauda": cauda_resumo,
}
with open("dados_referencia.json", "w", encoding="utf-8") as arq:
    json.dump(dados, arq, ensure_ascii=False, indent=1)

linhas = ["# Resultados: Sudoku por coloração de grafos", ""]
linhas.append("Gerado por `python sudoku_grafos.py`. Cada solução foi conferida de dois jeitos: pelas 810 arestas do grafo (pontas com cores diferentes) e pelas regras do Sudoku (cada linha, coluna e bloco com os números de 1 a 9).")
linhas.append("")
linhas.append("## O grafo")
linhas.append("")
linhas.append("| Medida | Valor |")
linhas.append("|---|---|")
linhas.append("| Vértices | 81 |")
linhas.append("| Arestas | 810 |")
linhas.append("| Grau de cada vértice | 20 (8 da linha, 8 da coluna, 4 a mais do bloco) |")
linhas.append("| Cliques K9 | 27 (9 linhas, 9 colunas, 9 blocos) |")
linhas.append("| Número cromático | 9 |")
if conferido_networkx:
    linhas.append("| Conferência | idêntico ao `networkx.sudoku_graph()` |")
linhas.append("")
linhas.append("## Exemplo do enunciado (Figura 1)")
linhas.append("")
linhas.append(f"DSatur: {r_exemplo['tentativas']} tentativas, {r_exemplo['retrocessos']} retrocessos. Solução única: {'sim' if unicidade_exemplo['quantidade'] == 1 else 'não'}.")
linhas.append("")
linhas.append("## Comparação dos algoritmos")
linhas.append("")
linhas.append(f"{POR_QUANTIDADE} tabuleiros por quantidade de pistas. Limite de {numero_br(LIMITE_COMPARACAO)} tentativas por algoritmo (o guloso não tem limite porque nunca volta atrás).")
linhas.append("")
linhas.append("| Pistas | Algoritmo | Completou | Mediana de tentativas | Máximo | Tempo médio (Python) |")
linhas.append("|---|---|---|---|---|---|")
for linha_k in comparacao:
    for a in linha_k["algoritmos"]:
        linhas.append(f"| {linha_k['pistas']} | {a['nome']} | {a['completos']} de {a['tabuleiros']} | {numero_br(a['mediana_tentativas'])} | {numero_br(a['max_tentativas'])} | {numero_br(a['tempo_medio_ms'])} ms |")
linhas.append("")
linhas.append(f"## A cauda pesada ({CAUDA_TABULEIROS} tabuleiros de 17 pistas)")
linhas.append("")
linhas.append("| DSatur | Mediana | 99% abaixo de | Pior caso |")
linhas.append("|---|---|---|---|")
linhas.append(f"| sem reinícios | {numero_br(cauda_resumo['sem_reinicios']['mediana'])} | {numero_br(cauda_resumo['sem_reinicios']['p99'])} | {numero_br(cauda_resumo['sem_reinicios']['maximo'])} |")
linhas.append(f"| com reinícios | {numero_br(cauda_resumo['com_reinicios']['mediana'])} | {numero_br(cauda_resumo['com_reinicios']['p99'])} | {numero_br(cauda_resumo['com_reinicios']['maximo'])} |")
linhas.append("")
with open("RESULTADOS.md", "w", encoding="utf-8") as arq:
    arq.write("\n".join(linhas))
print("Gerados: dados_referencia.json e RESULTADOS.md")

# Dentro do index.html vai tudo menos a lista completa da cauda e os passos do exemplo.
para_pagina = {"grafo": dados["grafo"], "casos": casos, "comparacao": comparacao,
               "limite_comparacao": LIMITE_COMPARACAO,
               "exemplo": {"tabuleiro": dados["exemplo"]["tabuleiro"], "solucao": dados["exemplo"]["solucao"],
                           "tentativas": r_exemplo["tentativas"], "retrocessos": r_exemplo["retrocessos"]},
               "cauda": {"sem_reinicios": {k: cauda_resumo["sem_reinicios"][k] for k in ("mediana", "p99", "maximo")},
                         "com_reinicios": {k: cauda_resumo["com_reinicios"][k] for k in ("mediana", "p99", "maximo")},
                         "tabuleiros": CAUDA_TABULEIROS}}
try:
    with open("index.html", encoding="utf-8") as arq:
        pagina = arq.read()
    inicio = pagina.index("/*DADOS_INICIO*/") + len("/*DADOS_INICIO*/")
    fim = pagina.index("/*DADOS_FIM*/")
    texto = json.dumps(para_pagina, ensure_ascii=False, separators=(",", ":"))
    with open("index.html", "w", encoding="utf-8") as arq:
        arq.write(pagina[:inicio] + texto + pagina[fim:])
    print("Dados atualizados dentro do index.html")
except (FileNotFoundError, ValueError):
    print("index.html não encontrado: os dados não foram copiados para a página")
