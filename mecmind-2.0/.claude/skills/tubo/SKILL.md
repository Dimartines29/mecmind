---
name: tubo
description: Planeja matéria-prima e roteiro de peças feitas de tubo redondo. Use depois de ler-desenho.
---
# Tubos

- **Tubo usado como vem** (`usina_diametros: false`): estrutura, espaçador, tubulação. O `mm.py` acha o mais próximo.
- **Diâmetros usinados** (`usina_diametros: true`): precisa de parede sobrando por dentro e por fora. O catálogo atual vai só
  até 4,75 mm de parede e quase nunca atende. Aí é tubo mecânico (cotar) ou barra furada, tratada como `eixo`.
- O v1 somava 10 mm ao diâmetro e procurava no catálogo de parede fina: dava tubo que não servia para a peça.
- Parede = (externo - interno) / 2. Se o desenho der os três valores, confira.

Roteiro: serrar, facear e chanfrar, tornear se houver ajuste, furar, soldar, rebarbar, inspecionar.
Lote pequeno em máquina convencional; lote grande em CNC ou corte a laser.
