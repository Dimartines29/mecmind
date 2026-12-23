# O que veio do MecMind v1

Leitura completa do repositório em 23/12/2026: código, histórico do git, banco local e desenhos em `media/`.

## O que o v1 é

Site em Django 5.2 com OpenAI. A pessoa escolhe o tipo de peça, envia o desenho e recebe matéria-prima, máquinas e processos.

- **Duas chamadas por desenho**: `gpt-5` extrai as cotas; `gpt-4.1` planeja com estoque, máquinas e catálogo. A análise técnica
  (conjuntos) é uma chamada só.
- **Saída estruturada** com Pydantic (`schemas.py`) para eixo, tubo, chapa plana, chapa dobrada e análise técnica.
- **Chat de refino** com ferramentas: consultar estoque, ampliar o desenho, recalcular, salvar, pedir compra.
- **OC em CSV e OS em PDF**, com o conteúdo congelado na emissão.
- **Multiempresa**: perfis Gerente e Analista, limite mensal, uma chave da OpenAI por empresa.
- **Neon** em produção; SQLite antigo na pasta, com 126 análises de peça e 9 análises técnicas (jun a ago/2025).

## O que foi aproveitado

| Do v1 | Onde está no 2.0 |
|---|---|
| Prompts de cada tipo de peça | Skills `ler-desenho`, `eixo`, `chapa`, `tubo`, `conjunto` |
| Catálogos dentro dos prompts | `conhecimento/catalogos/*.csv` |
| Cadastro da empresa | `conhecimento/empresa/` |
| Campos dos schemas | `ler-desenho/references/formato-analise.md` |
| Validação de plausibilidade | `mm.py conferir`, ampliada com peso e soma de cotas |
| Cálculo de desenvolvimento | `mm.py dobra`, agora separando cota externa de trecho reto |
| OC, OS, snapshot, numeração | `mm.py gerar-ordens` |
| "Confirmar antes de gravar" | Aprovação registrada com nome |

## O que ficou para trás

Telas Django, login, limite de análises, multiempresa em um banco só, chaves da OpenAI, `ai_client.py` e o laço do
`chat_agent.py`. O Claude Code já faz o papel dos dois últimos.

## Problemas encontrados

### Leitura errada em desenhos reais

Comparei quatro análises salvas com o arquivo exato que cada uma recebeu.

| Peça (nº da análise) | Desenho | O que o v1 respondeu |
|---|---|---|
| Suporte da tampa (124) | AISI 304, 2 peças, haste Ø20 (R10) | SAE 1045; R10 lido como raio de acabamento; "Ø do furo interno não especificado" |
| Caixa do batedor (125) | AISI 1020, 6 furos Ø10 com rebaixo Ø17 | SAE 1045, 4 furos, sem rebaixo |
| Eixo do bojo (126) | Flange Ø270 x 10, com 2 furos Ø40 e 4 Ø14 | Barra maciça de 12" (144 kg) para peça de 7 kg; sem os furos Ø40 |
| Eixo polia (122) | AISI 1045 trefilado, Ø32 | Material e cotas principais certos |

São quatro peças, não uma estatística. Mostram o tipo de erro, não a taxa.

### Erros no código

1. **OC sempre com quantidade 1** (`documents.py`), qualquer que seja o pedido. O `Project` nem guarda a quantidade.
2. **Peso dos tubos 6 vezes maior**: a coluna "kg/m" é kg por barra de 6 m.
3. **Regra de tubo impossível**: +10 mm no diâmetro com catálogo de parede até 4,75 mm.
4. **Skills do chat vazias**: o código lê `.claude/skills/`, que não existe no repositório. A pasta `knowledge/` não é usada.
5. **Prompts só no banco**, fora do git. Agora há cópia em `v1-prompts-originais.md`.
6. **Prompts contraditórios**: os de chapa pedem texto corrido e o schema exige campos.

### Segurança

- A `SECRET_KEY` atual do Django está em commits antigos do histórico do git. **Troque-a** se o v1 continuar no ar.
- As chaves da OpenAI ficam em texto puro no banco. **Revogue-as** ao desligar o v1.
- `DEBUG = True` no `settings.py` atual.
