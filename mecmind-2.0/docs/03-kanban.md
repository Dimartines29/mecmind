# Kanban: o que preciso para ligar

Hoje há um Kanban mínimo no banco (`listas`, `cards`, `anexos`, `comentarios`), só para o fluxo funcionar e ser testado.
Ele **não tem tela**: vê-se por `mm.py board` e `mm.py card N`. Quando o seu entrar, essas tabelas saem.

## O que o agente precisa conseguir fazer

| Ação | Hoje em `mm.py` |
|---|---|
| Criar card com título, cliente, quantidade, prazo | `novo-card` |
| Anexar e baixar arquivo | `novo-card`, `gerar-ordens`, `baixar` |
| Mover de lista | `mover` |
| Comentar | `comentar` |
| Ler um card inteiro | `card` |
| Saber quem aprovou | `aprovar` |

## O que enviar

1. O repositório, ou os modelos do banco e a lista de rotas
2. Linguagem e framework
3. Onde ficam os anexos (banco, disco, S3)
4. Como é o login e se existe API
5. Dois ou três prints: board, card aberto, anexos

## Antes: de quem é o código

O Kanban foi feito na empresa onde você trabalha. O art. 4º da Lei 9.609/98 dá ao empregador, salvo acordo em contrário, os
direitos do programa ligado ao contrato de trabalho. Antes de usar o código com clientes, consiga autorização por escrito ou
fale com um advogado. A saída limpa é refazer do zero, com as funções da tabela acima, fora do horário e dos equipamentos de lá.
