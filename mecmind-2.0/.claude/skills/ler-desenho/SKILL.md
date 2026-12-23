---
name: ler-desenho
description: Extrai cotas, tolerâncias, material e legenda de um desenho mecânico para o JSON de análise, com conferência. Use antes de planejar a fabricação de qualquer peça.
---
# Ler o desenho

## Método

1. **PDF de CAD tem texto.** Rode `pdftotext -layout ARQ.pdf -` (pacote poppler) e use para confirmar os números lidos na
   imagem. O texto não diz a que elemento a cota pertence: isso só a imagem mostra.
2. **Legenda primeiro**: material, quantidade, revisão, peso acabado, dimensões gerais, tolerância geral, unidade.
3. **Vista por vista**: siga a linha de chamada até o elemento. Depois cruze as vistas.
4. **Detalhes e cortes** mostram o que a vista principal esconde: canal, alívio, rebaixo, profundidade.
5. **Conte** furos e rasgos na vista de frente. Não deduza a quantidade.
6. **Amplie** o que for pequeno: `pdftoppm -r 300 -x X -y Y -W L -H A -png ARQ.pdf /tmp/zoom`.

## Erros que o v1 cometeu em desenhos reais

- Pôs SAE 1045 em peça cuja legenda dizia AISI 304, e em outra que dizia AISI 1020.
- Contou 4 furos onde havia 6, e perdeu o rebaixo que só aparecia no corte.
- Leu "R10" como raio de acabamento quando era o raio da haste (Ø20).
- Perdeu dois furos Ø40 em um flange.
- Ignorou a quantidade 2 da legenda.

## Comprimento

- Existe cota total: use-a, e ponha as parcelas em `cadeia_comprimento` para conferir.
- Não existe: some só as parcelas que cobrem a peça inteira, sem sobreposição.
- Canais e alívios cotados em detalhe entram na soma. Se não fechar, falta uma parcela ou há sobreposição.

## Saída

Grave `saida/card-N.json` no formato de `references/formato-analise.md`. Cada característica diz a `origem`:
`lido`, `calculado` ou `estimado`. Medida em polegada é convertida para mm. O que faltar vai para `duvidas`.
