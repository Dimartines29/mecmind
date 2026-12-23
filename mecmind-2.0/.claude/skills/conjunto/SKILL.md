---
name: conjunto
description: Analisa montagens, peças soldadas e caldeiraria, separando itens fabricados e comerciais e definindo a sequência. Use para desenho com lista de materiais, solda ou várias peças.
---
# Conjuntos e caldeiraria

> Base inicial, herdada da "análise técnica" do v1. Falta calibrar com caldeireiro e desenhos reais.

1. **Classifique**: montagem, peça composta (soldada) ou peça única. Peça única vai para a skill do tipo.
2. **Separe os itens** pela lista de materiais.
   - Fabricado: uma linha em `materia_prima` por item, com `pecas_por_conjunto`.
   - Comercial (parafuso, rolamento, anel, chaveta): `itens_comerciais`, com norma e classe. Se o desenho não diz, é dúvida.
3. **Perfis** (cantoneira, viga U, metalon): ainda não há catálogo nem cálculo. Registre como `itens_comerciais` com medida e
   comprimento, e avise.
4. **Sequência**: preparar as peças, chanfrar, gabaritar, pontear, soldar, aliviar tensão, usinar depois da solda, acabar.
   Diâmetro ou face com ajuste se acaba depois da solda.
5. **Solda**: registre símbolo, tamanho e processo. Aço médio carbono (1045) pede pré-aquecimento definido por quem responde
   pela solda. Não invente procedimento: sem EPS, é dúvida.
6. Item complexo merece card próprio.
