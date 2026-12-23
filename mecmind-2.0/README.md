# MecMind 2.0

Desenho mecânico entra, card no Kanban, matéria-prima, OC e OS saem. Três pilares: **Claude Code** (lê e decide),
**Neon** (guarda) e **Kanban** (as pessoas acompanham e aprovam).

## Começar

1. Crie um projeto **novo** no Neon e copie a conexão.
2. Nesta pasta:
   ```bash
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env      # cole a conexão em DATABASE_URL
   python3 ferramentas/mm.py iniciar
   ```
3. Opcional, ajuda a ler PDF: `brew install poppler`
4. Rode `claude` nesta pasta, com o venv ativo, ponha um desenho em `entrada/` e peça: *"analise o desenho X"*.

A tela do Kanban: `python3 kanban/manage.py runserver` e abra http://127.0.0.1:8000.

O teste das contas não precisa de banco: `python3 -m unittest discover -s ferramentas`

## Mapa

| Pasta | O que tem |
|---|---|
| `CLAUDE.md` | Papel e regras do agente |
| `.claude/skills/` | Como fazer cada trabalho |
| `conhecimento/` | A empresa e os catálogos. É o que muda de cliente para cliente |
| `ferramentas/mm.py` | Cálculo, conferência, banco, OC e OS |
| `kanban/` | A tela do Kanban |
| `docs/` | O que veio do v1, a visão, o Kanban e a consultoria |

Esta pasta não depende do resto do MecMind v1. Pode virar um repositório próprio.
