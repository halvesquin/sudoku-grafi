# Resultados: Sudoku por coloração de grafos

Gerado por `python sudoku_grafos.py`. Cada solução foi conferida de dois jeitos: pelas 810 arestas do grafo (pontas com cores diferentes) e pelas regras do Sudoku (cada linha, coluna e bloco com os números de 1 a 9).

## O grafo

| Medida | Valor |
|---|---|
| Vértices | 81 |
| Arestas | 810 |
| Grau de cada vértice | 20 (8 da linha, 8 da coluna, 4 a mais do bloco) |
| Cliques K9 | 27 (9 linhas, 9 colunas, 9 blocos) |
| Número cromático | 9 |
| Conferência | idêntico ao `networkx.sudoku_graph()` |

## Exemplo do enunciado (Figura 1)

DSatur: 51 tentativas, 0 retrocessos. Solução única: sim.

## Comparação dos algoritmos

30 tabuleiros por quantidade de pistas. Limite de 200.000 tentativas por algoritmo (o guloso não tem limite porque nunca volta atrás).

| Pistas | Algoritmo | Completou | Mediana de tentativas | Máximo | Tempo médio (Python) |
|---|---|---|---|---|---|
| 17 | DSatur com reinícios | 30 de 30 | 68,5 | 572 | 1,6 ms |
| 17 | DSatur sem reinícios | 30 de 30 | 68,5 | 191.221 | 110,7 ms |
| 17 | Guloso (Welsh–Powell) | 0 de 30 | 50,5 | 56 | 0,4 ms |
| 17 | Backtracking simples | 26 de 30 | 790 | 200.000 | 228,8 ms |
| 20 | DSatur com reinícios | 30 de 30 | 68,5 | 361 | 1,5 ms |
| 20 | DSatur sem reinícios | 30 de 30 | 68,5 | 1.186 | 2,0 ms |
| 20 | Guloso (Welsh–Powell) | 0 de 30 | 48 | 52 | 0,4 ms |
| 20 | Backtracking simples | 24 de 30 | 2.238,5 | 200.000 | 341,9 ms |
| 25 | DSatur com reinícios | 30 de 30 | 63 | 455 | 1,9 ms |
| 25 | DSatur sem reinícios | 30 de 30 | 63 | 4.557 | 4,0 ms |
| 25 | Guloso (Welsh–Powell) | 0 de 30 | 43 | 46 | 0,4 ms |
| 25 | Backtracking simples | 29 de 30 | 3.209 | 200.000 | 118,6 ms |
| 30 | DSatur com reinícios | 30 de 30 | 63 | 431 | 1,9 ms |
| 30 | DSatur sem reinícios | 30 de 30 | 63 | 270 | 1,6 ms |
| 30 | Guloso (Welsh–Powell) | 0 de 30 | 38 | 43 | 0,4 ms |
| 30 | Backtracking simples | 30 de 30 | 1.016,5 | 21.005 | 22,2 ms |
| 40 | DSatur com reinícios | 30 de 30 | 41 | 57 | 0,7 ms |
| 40 | DSatur sem reinícios | 30 de 30 | 41 | 57 | 0,7 ms |
| 40 | Guloso (Welsh–Powell) | 0 de 30 | 30,5 | 34 | 0,3 ms |
| 40 | Backtracking simples | 30 de 30 | 124,5 | 1.017 | 1,5 ms |
| 50 | DSatur com reinícios | 30 de 30 | 31 | 31 | 0,6 ms |
| 50 | DSatur sem reinícios | 30 de 30 | 31 | 31 | 0,6 ms |
| 50 | Guloso (Welsh–Powell) | 0 de 30 | 24,5 | 28 | 0,3 ms |
| 50 | Backtracking simples | 30 de 30 | 38 | 113 | 0,4 ms |
| 60 | DSatur com reinícios | 30 de 30 | 21 | 21 | 0,5 ms |
| 60 | DSatur sem reinícios | 30 de 30 | 21 | 21 | 0,5 ms |
| 60 | Guloso (Welsh–Powell) | 6 de 30 | 18 | 21 | 0,3 ms |
| 60 | Backtracking simples | 30 de 30 | 21 | 34 | 0,3 ms |
| 81 | DSatur com reinícios | 30 de 30 | 0 | 0 | 0,3 ms |
| 81 | DSatur sem reinícios | 30 de 30 | 0 | 0 | 0,3 ms |
| 81 | Guloso (Welsh–Powell) | 30 de 30 | 0 | 0 | 0,3 ms |
| 81 | Backtracking simples | 30 de 30 | 0 | 0 | 0,2 ms |

## A cauda pesada (100 tabuleiros de 17 pistas)

| DSatur | Mediana | 99% abaixo de | Pior caso |
|---|---|---|---|
| sem reinícios | 69 | 224.698 | 224.698 |
| com reinícios | 69 | 247 | 247 |
