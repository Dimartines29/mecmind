# Kanban

Tela própria em `kanban/` (Django sem ORM, HTML pronto no servidor, JavaScript só no arraste). Usa o mesmo banco e as mesmas
funções do `mm.py`, então o que o agente faz aparece na tela e vice-versa.

```bash
python3 kanban/manage.py runserver
```

Abra http://127.0.0.1:8000.

## O que já faz

Listas fixas, criar card com desenho, arrastar entre listas e reordenar, abrir o card (anexos, análise, bloqueios, histórico),
comentar e arquivar.

## O que falta

| Item | Observação |
|---|---|
| Login | **Obrigatório antes de abrir para a rede.** Hoje só atende o próprio computador e o nome do comentário é digitado |
| Aprovar pela tela e emitir OC e OS | Depende do login, para registrar quem aprovou |
| Editar card, restaurar arquivado, atualização automática | |
| Arraste por toque | O arraste nativo do navegador funciona com mouse |
| Vários quadros, etiquetas, checklists, lembretes | Só quando um cliente precisar |

## De quem é o código

O código daqui foi escrito do zero, sem copiar o Kanban que o Diego fez na empresa onde trabalha. As ideias gerais (listas,
cards, histórico) são as de qualquer Kanban, mas a receita daquele serviu de referência. O art. 4º da Lei 9.609/98 dá ao
empregador, salvo acordo em contrário, os direitos do programa ligado ao contrato de trabalho: antes de usar com clientes,
consiga autorização por escrito ou fale com um advogado. Não commitar a receita nem o anexo de código.
