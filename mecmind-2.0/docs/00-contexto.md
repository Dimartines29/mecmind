# Contexto do projeto: leia antes de desenvolver

Passagem de bastão da sessão de 23/12/2026 para a próxima sessão do Claude Code. Diz o que o Diego quer, o que já existe, o
que é decisão e o que ainda é suposição.

## A ideia, como o Diego explicou

O MecMind nasceu no início de 2025 como SaaS: a empresa envia um desenho mecânico e recebe matéria-prima e processos. Ele
concluiu que não compensa como SaaS e quer usá-lo como base de uma **consultoria de automação de processo** para empresas de
usinagem e, no futuro, caldeiraria e solda.

- Entrar na empresa, entender o processo dela e automatizar de ponta a ponta, do desenho recebido até a produção.
- Fluxo: desenho > card no Kanban com o desenho anexado > matéria-prima e processos > ordem de compra e ordem de serviço.
- O mesmo caminho deve servir para **elaborar orçamento** para um cliente maior.
- O conhecimento de cada empresa e os catálogos de matéria-prima ficam em skills e markdowns.
- Meta comercial: contrato anual com cada empresa.

**Três pilares**, definidos por ele: Claude Code (no lugar das chamadas de API; começa no plano de US$ 20), Neon e um Kanban.
O Kanban é um que ele desenvolveu do zero, inspirado no Trello, na empresa onde trabalha. Ele vai enviar os detalhes.

## Como está hoje

| Parte | Situação |
|---|---|
| MecMind v1 (pasta de cima) | Intacto. Django + OpenAI. É só referência: não evoluir |
| Skills, catálogos, regras | Primeira versão pronta |
| `ferramentas/mm.py` | Pronto: cálculo, conferência, card, aprovação, OC, OS, estoque |
| Banco | `banco/schema.sql` pronto, testado em Postgres 16. **Ainda não rodou no Neon** |
| Kanban | Primeira tela em `kanban/`, sem login (ver `03-kanban.md`) |
| Orçamento | Não existe |
| Git | Commitada. `ferramentas/zerar_dev.py` zera o banco DEV do v1, na máquina do Diego |

### O que foi testado

- 10 testes de cálculo e conferência passam.
- Fluxo completo com um desenho real (Suporte da tampa) em um Postgres 16 temporário: card, análise, bloqueio, aprovação,
  OC, OS, nova versão e material vindo do estoque.
- Conferência de matéria-prima e peso com mais três desenhos reais.

### O que não foi testado

- As skills rodando no Claude Code: a leitura dos desenhos foi feita pelo Claude na conversa anterior.
- Chapa, tubo e conjunto com desenho real do início ao fim. As três skills são base inicial.
- Conexão com o Neon.
- As permissões de `.claude/settings.json` na prática.

## Decisões

**Do Diego:** abandonar o SaaS, os três pilares, usar o plano no lugar da API, reaproveitar o Kanban dele.

**Do Claude, abertas a mudança:**

- Uma cópia desta pasta e um projeto Neon por cliente, em vez de multiempresa.
- O Claude lê e decide; o `mm.py` calcula e grava.
- Uma pessoa sempre aprova antes de OC e OS, com o nome registrado.
- OC em CSV e sempre rascunho; nada é enviado a fornecedor.
- Desenho guardado dentro do banco. Rever quando chegar o Kanban real.

## Suposições que precisam de resposta

1. **Sobremetal de 10 mm** em diâmetro, comprimento e espessura: veio do v1. No eixo trefilado de Ø32 leva a comprar barra
   de 1 3/4". O Diego ainda não confirmou se é regra de fábrica.
2. Perda de corte (3 mm), folga do estoque (20 mm) e alerta de peso (6x) são valores escolhidos pelo Claude.
3. Máquinas e perfil são da empresa de demonstração do v1, não de um cliente.

## Lições do v1

- O erro perigoso é a leitura: material errado, furo a menos, quantidade ignorada. Detalhes em `01-o-que-veio-do-v1.md`.
- Comparar o peso das cotas com o da legenda ajuda, mas **não pega tudo**: material de densidade parecida e furo pequeno passam.
  Por isso a legenda e a contagem de furos são conferidas à parte.
- Desenho com nome de arquivo REV00 e legenda REV 01 existe de verdade. Vale a legenda, com aviso.

## Cuidados

- **Conta do Claude:** cada cliente usa e paga a dele. Ver `04-consultoria.md`.
- **Kanban:** foi feito na empresa onde o Diego trabalha. Resolver a autorização antes de trazer o código. Ver `03-kanban.md`.
- **Desenhos em `../media/`:** são de terceiros e proíbem reprodução. Usar só em teste local; não commitar nem usar em demonstração.
- **Segredos:** não ler nem imprimir `.env`. O banco do v1 guarda chaves da OpenAI em texto puro.

## Próximos passos

1. Criar um projeto Neon novo, preencher `.env`, rodar `mm.py iniciar` (passo a passo no `README.md`).
2. Rodar um desenho pela skill `novo-desenho` e corrigir o que falhar nas skills.
3. Login no Kanban, depois aprovar e emitir pela tela.
4. Provar com uns 20 desenhos de peças já fabricadas e registrar os acertos.
5. Orçamento, quando houver custo de hora das máquinas e preço de material.

## Pendências ao trocar de sessão

- **Banco DEV:** o Diego quer zerá-lo. A conexão está em `mecmind/settings.py` (fora do git). Ainda **não foi zerado**.
  Rodar primeiro `python3 mecmind-2.0/ferramentas/zerar_dev.py` (só mostra), confirmar com ele que é o DEV e só então
  usar `--apagar HOST`. Isso substitui a ideia de criar um projeto Neon novo, se ele quiser usar esse banco no 2.0.
- Depois de zerado: `DATABASE_URL` em `mecmind-2.0/.env` e `python3 ferramentas/mm.py iniciar`.
- **Kanban:** a tela foi testada só em Postgres local. O próximo passo é o login.
- O Diego enviou a receita e o código do Kanban da empresa onde trabalha como referência. Não estão no repositório.

## Para ler em seguida

`../CLAUDE.md` (papel do agente em operação), `02-visao.md`, `03-kanban.md`. Ao concluir algo, atualize este arquivo.
