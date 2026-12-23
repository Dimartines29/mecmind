---
name: novo-desenho
description: Fluxo completo de um desenho mecânico novo, do arquivo até OC e OS no Kanban. Use quando receberem um desenho (PDF ou imagem) para analisar, orçar ou fabricar.
---
# Desenho novo

1. **Abra o desenho** e leia a legenda: descrição, código, revisão, quantidade, material, cliente.
   A quantidade do pedido vale mais que a da legenda. Se forem diferentes, pergunte.
2. **Crie o card**, que já anexa o desenho:
   `python3 ferramentas/mm.py novo-card entrada/ARQ.pdf --titulo "..." --quantidade N --codigo X --revisao Y --cliente Z`
   Se disser que o desenho já existe, pergunte se é pedido novo antes de usar `--repetir`.
   Código igual com revisão diferente: avise qual card tem a revisão antiga.
   Revisão do nome do arquivo diferente da legenda: vale a legenda, mas avise.
3. `python3 ferramentas/mm.py mover CARD "Em análise"`
4. **Extraia os dados** com a skill `ler-desenho`.
5. **Planeje a fabricação** com a skill do tipo: `eixo`, `chapa`, `tubo` ou `conjunto`.
6. **Confira**: `python3 ferramentas/mm.py conferir saida/card-N.json`.
   Bloqueio de peso ou de soma de cotas quase sempre é cota mal lida. Volte ao desenho e amplie.
   Nunca mexa num número só para a conta fechar.
7. **Salve**: `python3 ferramentas/mm.py salvar-analise CARD saida/card-N.json`
8. **Apresente** à pessoa em poucas linhas: matéria-prima, roteiro, bloqueios e dúvidas. Pergunte se aprova.
9. Só depois do ok: `aprovar CARD --por "Nome"` e `gerar-ordens CARD`.
   A OC sai apenas se o estoque não atender.
