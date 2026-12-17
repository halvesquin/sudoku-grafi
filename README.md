# Sudoku por coloração de grafos

Atividade 4: Sudoku. O programa gera tabuleiros de Sudoku e os resolve tratando o tabuleiro como um **grafo de 81 vértices e 810 arestas**: resolver é **colorir o grafo com 9 cores** sem que dois vizinhos tenham a mesma cor. O algoritmo usado é o **DSatur com backtracking e reinícios**.

## Como usar

Abra o `index.html` em qualquer navegador (Chrome, Edge, Firefox, Safari), no computador ou no celular. Não precisa instalar nada.

Também dá para abrir pelo link do GitHub Pages: [https://halvesquin.github.io/sudoku-coloracaodegrafo/](https://halvesquin.github.io/sudoku-grafi/)

| Etapa | O que fazer |
|---|---|
| 1. Gerar | Escolha de 17 a 81 pistas e toque em **Gerar**. **Exemplo** carrega o tabuleiro da Figura 1 do enunciado. |
| 2. Resolver | **Resolver** colore o grafo e mostra o tempo, as tentativas, os retrocessos e os reinícios. **Animar** mostra a coloração passo a passo, com narração e uma nota musical para cada cor. |
| 3. Explorar | Exibir como **Números** ou **Cores**, mostrar a **saturação** das células vazias, verificar a **unicidade** e resolver **à mão**. |

As abas trazem o **Grafo** desenhado em SVG (ao tocar num vértice, as 20 arestas dele acendem, separadas por linha, coluna e bloco), a **Comparação** entre algoritmos e o texto **Como funciona**.

Atalhos: `G` gerar, `E` exemplo, `Enter` resolver, `Espaço` animar ou pausar, `←` `→` passo a passo, `L` limpar, `U` unicidade, `D` resolver à mão (digite de `1` a `9`), `C` números ou cores, `S` saturação, `M` liga ou desliga o som.

## Requisitos do enunciado e onde estão no programa

| Requisito | Como foi feito |
|---|---|
| Escolher a quantidade de pistas, de 17 a 81 | Campo com botões − e + e controle deslizante, limitados a 17–81 |
| Gerar um tabuleiro válido, com pistas aleatórias | O DSatur colore o grafo vazio sorteando os desempates (um Sudoku completo) e são sorteadas as células que ficam como pistas; assim sempre existe solução |
| Resolver por coloração de grafos | DSatur com backtracking e reinícios, sobre o grafo de 81 vértices e 810 arestas |
| Distinguir pistas de números encontrados | Pistas em negrito sobre fundo cinza; números do algoritmo em azul; digitados à mão em roxo; no modo Cores, as pistas têm contorno duplo |
| Mostrar o tempo de execução | Mostrador "Tempo do algoritmo", medido sem contar o desenho da tela (execuções curtas são repetidas e é mostrada a média) |
| Gerar novos tabuleiros e repetir | Botão **Gerar** e tecla `G`, quantas vezes quiser |
| Extra: visualização do processo de coloração | Player com linha do tempo, narração de cada escolha e som |
| Extra: representação gráfica do grafo | Aba **Grafo**, em SVG, sincronizada com o tabuleiro e com a animação |
| Extra: número de tentativas | Tentativas, retrocessos e reinícios no mostrador e no player |
| Extra: verificação de solução única | Botão **Unicidade**: procura até 2 soluções e marca as células que mudam |
| Extra: resolução manual | Botão **À mão**, com teclado numérico e conflitos em vermelho |
| Extra: comparação de algoritmos | Aba **Comparação**: DSatur com e sem reinícios, guloso (Welsh–Powell) e backtracking simples, no tabuleiro atual e em lote (Python) |

## Python: verificação e dados

O `sudoku_grafos.py` tem o mesmo algoritmo em Python e confere tudo:

- o grafo: grau 20 em todos os vértices, 810 arestas, 27 cliques K₉ e, se o NetworkX estiver instalado, igualdade com o `networkx.sudoku_graph()`;
- o exemplo do enunciado: a solução conhecida e a unicidade;
- que o DSatur escolhe sempre um vértice de saturação máxima;
- 340 tabuleiros gerados e resolvidos, cada solução conferida de dois jeitos: pelas arestas do grafo e pelas regras do Sudoku (cada linha, coluna e bloco com os números de 1 a 9);
- a comparação entre os algoritmos e o efeito dos reinícios na "cauda pesada".

```
python sudoku_grafos.py
```

O programa também gera o `dados_referencia.json` e o `RESULTADOS.md`, e atualiza os dados dentro do `index.html`. Ao abrir, a página refaz em JavaScript os casos de referência gravados pelo Python e mostra no alto, em "Conferido com o Python", se chegou exatamente aos mesmos tabuleiros, soluções e números de tentativas.

As figuras do relatório saem do `figuras.py`, com NetworkX, Matplotlib e PyVis:

```
pip install networkx matplotlib pyvis
python figuras.py
```

## Arquivos

- `index.html`: o programa completo (HTML, CSS e JavaScript em um arquivo só, sem bibliotecas externas).
- `sudoku_grafos.py`: o algoritmo em Python, a verificação e a geração dos dados.
- `figuras.py`: as figuras do relatório.
- `dados_referencia.json`: dados exportados pelo Python.
- `RESULTADOS.md`: tabelas de resultados geradas pelo Python.
- `figuras/`: as figuras já geradas e o grafo interativo do PyVis.
- `LICENSE`: licença GNU GPL v3.

## Tecnologias

HTML, CSS e JavaScript puro; SVG para o grafo; Web Audio API para os sons (não há arquivos de áudio); Python para o algoritmo de referência, a verificação e os dados; NetworkX, Matplotlib e PyVis para as figuras. Ferramentas de IA (Claude) foram usadas como apoio no desenvolvimento.

## Equipe

- Heitor Alves Francisquini

## Uso de IA
Este trabalho foi desenvolvido com o apoio do Claude (Anthropic), um assistente de inteligência artificial.

