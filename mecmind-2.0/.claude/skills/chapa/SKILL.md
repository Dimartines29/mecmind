---
name: chapa
description: Planeja matéria-prima e roteiro de chapas planas e dobradas, incluindo desenvolvimento, furos perto da dobra e aproveitamento. Use depois de ler-desenho.
---
# Chapas

## Matéria-prima

- **Espessura fica como vem** (`usina_espessura: false`): o `mm.py` pega a espessura comercial mais próxima e avisa a
  diferença. Se houver tolerância na espessura, confira se a chapa atende.
- **Faces usinadas** (`usina_espessura: true`): espessura final + sobremetal, próxima acima. Rebaixo não aumenta a espessura:
  use a maior espessura da peça.
- Comprimento e largura são pedidos na medida, sem sobremetal, salvo se o contorno for usinado.
- Chapa comprada já vem cortada: não inclua o corte.

## Chapa dobrada

- Calcule sempre: `python3 ferramentas/mm.py dobra --abas 50,100,50 --angulos 90,90 --raio 3 --espessura 3 --medidas externas`
- `externas`: cotas por fora. `retas`: só os trechos planos entre as dobras. Trocar um pelo outro erra o blank.
- Ângulo é o quanto a chapa gira. Aba a 120° da outra gira 60°.
- O fator K padrão (0,33) é ponto de partida. Use o da dobradeira do cliente quando existir.
- Raio não indicado é dúvida. Menor que a espessura: risco de trinca.
- Furo a menos de 2 espessuras da dobra pode deformar: furar depois ou avisar.
- Compare com a capacidade da dobradeira em `maquinas.csv`.

## Roteiro típico

Usinar faces, furar e roscar, rebaixos, dobrar, rebarbar, acabamento, inspeção.
