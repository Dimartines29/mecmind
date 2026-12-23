# Formato da análise (JSON)

Exemplo fictício. O peso confere com as cotas, então serve de teste.

```json
{
  "titulo": "EIXO EXEMPLO",
  "tipo": "eixo",
  "quantidade": 3,
  "material": {"texto": "SAE 1045", "origem": "lido"},
  "peso_acabado_kg": 1.93,
  "cadeia_comprimento": {"total_mm": 200, "parcelas_mm": [50, 100, 50]},
  "trechos": [
    {"diametro_mm": 35, "comprimento_mm": 50},
    {"diametro_mm": 45, "comprimento_mm": 100},
    {"diametro_mm": 35, "comprimento_mm": 50}
  ],
  "caracteristicas": [
    {"descricao": "Assento de rolamento, 2 pontas", "cota": "Ø35 k6", "origem": "lido"}
  ],
  "materia_prima": [
    {"item": "Eixo", "forma": "barra", "material": "SAE 1045",
     "diametro_final_mm": 45, "comprimento_final_mm": 200, "pecas_por_conjunto": 1}
  ],
  "itens_comerciais": [],
  "operacoes": [
    {"nome": "Desbaste", "maquina": "Torno CNC Romi GL300", "descricao": "Facear, centrar e desbastar deixando 0,5 mm"},
    {"nome": "Acabamento", "maquina": "Torno CNC Romi GL300", "descricao": "Ø35 k6 nas duas pontas e Ø45"},
    {"nome": "Inspeção final", "maquina": "Bancada", "descricao": "Conforme plano de inspeção"}
  ],
  "inspecao": [{"caracteristica": "Ø35 k6", "instrumento": "Micrômetro externo 25-50"}],
  "duvidas": [{"pergunta": "Há exigência de batimento entre os assentos?", "bloqueante": false}],
  "observacoes": []
}
```

## Campos

- `tipo`: `eixo`, `chapa`, `tubo` ou `conjunto`.
- `material.origem`: `lido`, `informado` (a pessoa disse) ou `nao_especificado`.
- `trechos`: a peça de revolução em cilindros, para conferir o peso. Peça vazada usa `diametro_interno_mm`.
  Furos, rasgos e chanfros ficam de fora: o peso calculado pode passar um pouco do da legenda.
- `materia_prima[]`, sempre com as medidas **finais** da peça. O `mm.py` soma o sobremetal e escolhe a bitola.
  - `barra`: `diametro_final_mm`, `comprimento_final_mm`
  - `chapa`: `espessura_final_mm`, `comprimento_final_mm`, `largura_final_mm`, `usina_espessura` (true ou false)
  - `tubo`: `diametro_externo_final_mm`, `diametro_interno_final_mm`, `comprimento_final_mm`, `usina_diametros`
  - Para fugir do padrão: `sobremetal_diametro_mm`, `sobremetal_comprimento_mm` ou `sobremetal_espessura_mm`, com
    `motivo_sobremetal`.
- `itens_comerciais[]`: `descricao`, `especificacao`, `quantidade` por conjunto, `unidade`. Vão direto para a OC.
- `operacoes[]`: em ordem. Serviço de terceiros leva `"externo": true` e não precisa de máquina.
- `duvidas[].bloqueante`: true quando a resposta muda material, cota ou processo.
