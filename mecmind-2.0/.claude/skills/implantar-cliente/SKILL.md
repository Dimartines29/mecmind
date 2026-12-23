---
name: implantar-cliente
description: Roteiro de consultoria para conhecer uma empresa nova e preencher a base de conhecimento dela. Use ao começar um cliente ou revisar o processo de um cliente atual.
---
# Implantar em um cliente

Entreviste um assunto por vez e grave logo no arquivo. Não preencha por suposição.

1. **Processo hoje**: siga um pedido real, do desenho recebido até a entrega. Quem faz, em qual sistema, quanto demora, onde
   para. Grave em `conhecimento/empresa/processo-atual.md`. Meça agora: é a base para mostrar resultado depois.
2. **Capacidade**: `maquinas.csv` e `perfil.md`.
3. **Regras**: revise cada linha "Validar" de `regras.md` com quem programa a produção. Ajuste `parametros.json`.
4. **Documentos**: peça 3 OCs e 3 OSs reais. O modelo do MecMind deve ficar parecido com o que já usam.
5. **Compras**: fornecedores, catálogos, como cotam, quem aprova e até que valor.
6. **Estoque**: importe com `mm.py importar-estoque`. Sem estoque confiável, comece sem ele.
7. **Prova**: 20 desenhos já fabricados. Rode sem mostrar a resposta e compare material, bitola e roteiro com o que foi feito.
   Registre os acertos em `conhecimento/empresa/prova.md`. Só ligue OC e OS com pedidos reais depois disso.
