---
name: eixo
description: Planeja matéria-prima e roteiro de eixos, buchas, pinos, flanges torneados e outras peças de revolução maciças. Use depois de ler-desenho.
---
# Eixos e peças de revolução

## Matéria-prima

- Barra redonda, com sobremetal da empresa e a próxima bitola acima. Quem escolhe é o `mm.py`.
- **Trefilado com o maior diâmetro sem ajuste** (só tolerância geral): esse diâmetro talvez nem precise ser usinado. Pergunte
  se a empresa usa o trefilado direto; se sim, `sobremetal_diametro_mm: 0` com motivo. Faltam bitolas métricas no catálogo.
- **Flange grande em eixo fino**: compare com peça composta (eixo de barra + disco de chapa, soldados). O `mm.py` avisa
  quando o bruto pesa demais. Mudar para soldado altera o projeto: só com ok de quem projetou.

## Roteiro típico

1. Serra, só se o material sair do estoque
2. Facear, furar centro, desbaste
3. Acabamento: diâmetros com ajuste, canais, alívios, chanfros
4. Roscas externas e furos roscados no centro, no próprio torno
5. Rasgos de chaveta e furos fora de centro, no centro de usinagem ou na fresa
6. Tratamento térmico e retífica, externos, com inspeção na saída e na volta
7. Rebarbar e inspeção final

Peça esbelta (comprimento acima de umas 10 vezes o diâmetro): prever contraponto ou luneta.

## Atenção

- k6, h6, m6 ou rolamento indicado: micrômetro na inspeção. Se o torno não segura a tolerância, retífica externa.
- Chaveta com só a largura cotada: profundidade e comprimento viram dúvida.
- Rosca: anote designação, passo e comprimento. Designação estranha ("M25/3") vira dúvida.
