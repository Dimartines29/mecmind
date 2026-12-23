# Visão do 2.0

De "software que a empresa assina" para "processo da empresa, automatizado". O produto é a consultoria; isto é a ferramenta.

```
desenho > card > leitura > conferência > pessoa aprova > OC e OS > produção
          Kanban  Claude    mm.py         Kanban         mm.py
```

## Decisões

| Decisão | Motivo |
|---|---|
| **Uma cópia da pasta e um projeto Neon por cliente** | Dados separados e regras próprias, sem o peso do multiempresa |
| **O Claude lê e decide; o `mm.py` calcula e grava** | Modelo erra conta e bitola. Código não, e dá para testar |
| **Conferir pelo peso da legenda** | O desenho traz o peso pronto. Calculado pelas cotas, denuncia leitura errada |
| **Uma pessoa sempre aprova** | Erro de material vira prejuízo. A decisão fica com nome e data |
| **Catálogo em CSV, conhecimento em markdown** | Dá para corrigir sem programar, e o git guarda o histórico |
| **Começar sem robô rodando sozinho** | Primeiro provar que acerta, com uma pessoa na conversa |

## Etapas

1. **Base** (feita): skills, catálogos, cálculo, banco, OC e OS.
2. **Kanban**: ligar ao Kanban próprio. Depende do material descrito em `03-kanban.md`.
3. **Prova**: 20 desenhos já fabricados, comparando com o que foi feito. É o número que vende a consultoria.
4. **Orçamento**: exige valor de hora por máquina, tempos e preço de material. Sem isso, seria chute.
5. **Caldeiraria**: catálogo de perfis, consumo de solda, desenhos reais.
6. **Entrada automática**: o desenho chega por e-mail ou pasta e vira card. Só depois da prova.

## O que ainda não existe

Orçamento, preço e lead time, envio a fornecedor, perfis estruturais, bitolas métricas, tubo mecânico e baixa automática de
estoque (hoje o item é só reservado para o card).
