# Regras da empresa

Os números usados nos cálculos ficam em `parametros.json`. Aqui fica o porquê.

| Regra | Valor atual | Situação |
|---|---|---|
| Sobremetal no diâmetro | +10 mm | Veio do v1. **Validar com a fábrica** |
| Sobremetal no comprimento | +10 mm | Veio do v1. **Validar** |
| Sobremetal na espessura de chapa usinada | +10 mm | Veio do v1. **Validar**: parece alto para chapa |
| Perda por corte de serra | 3 mm | Suposição. **Validar** |
| Barra do estoque pode ser maior que o necessário em até | 20 mm | Suposição; o v1 dizia só "razoavelmente maior" |
| Alerta quando o bruto pesa mais que | 6x a peça pronta | Suposição |

## Decisões que valem sempre

- Material comprado chega cortado na medida. Serra só entra no roteiro quando o material sai do estoque.
- Estoque tem prioridade. A barra pode ser cortada no comprimento, mas nunca pode ter diâmetro menor.
- Uma máquina por operação, a mais adequada. Não listar alternativas.

## Exceções aprendidas

_Quando alguém corrigir uma análise e a correção valer para as próximas, registre aqui: data, regra, quem disse._
