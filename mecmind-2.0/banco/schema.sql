-- MecMind 2.0: um banco (projeto Neon) por cliente. Pode rodar mais de uma vez.
-- Kanban: listas, cards, anexos e comentarios. A tela fica em kanban/ (docs/03-kanban.md).
create schema if not exists mecmind;
set local search_path to mecmind;

create table if not exists listas (
  id serial primary key, nome text not null unique, posicao int not null
);
insert into listas (nome, posicao) values
  ('Entrada', 1), ('Em análise', 2), ('Aguardando aprovação', 3), ('Compras', 4), ('Produção', 5), ('Concluído', 6)
on conflict (nome) do nothing;

create table if not exists cards (
  id serial primary key, lista_id int not null references listas(id),
  titulo text not null, cliente text, codigo_desenho text, revisao text,
  quantidade int not null check (quantidade > 0), prazo date,
  posicao int not null default 0, arquivado boolean not null default false,
  criado_em timestamptz not null default now(), atualizado_em timestamptz not null default now()
);
create index if not exists cards_ordem on cards (lista_id, posicao);
create table if not exists anexos (
  id serial primary key, card_id int not null references cards(id) on delete cascade,
  nome text not null, mime text not null, tamanho int not null, sha256 text not null, conteudo bytea not null,
  criado_em timestamptz not null default now(), unique (card_id, sha256)
);
create index if not exists anexos_sha on anexos (sha256);
create table if not exists comentarios (
  id serial primary key, card_id int not null references cards(id) on delete cascade,
  autor text not null, texto text not null, criado_em timestamptz not null default now()
);
create table if not exists analises (
  id serial primary key, card_id int not null references cards(id) on delete cascade,
  versao int not null, dados jsonb not null, materia jsonb not null,
  bloqueios jsonb not null default '[]', avisos jsonb not null default '[]',
  status text not null default 'rascunho' check (status in ('rascunho', 'aprovada', 'substituida')),
  aprovado_por text, ciente text, aprovado_em timestamptz, criado_em timestamptz not null default now(),
  unique (card_id, versao)
);
create table if not exists estoque (
  id serial primary key, codigo text not null unique, descricao text not null,
  forma text not null check (forma in ('barra', 'chapa', 'tubo')), material text not null,
  diametro_mm numeric, espessura_mm numeric, comprimento_mm numeric, largura_mm numeric,
  quantidade int not null check (quantidade >= 0)
);
create table if not exists reservas (
  estoque_id int not null references estoque(id), card_id int not null references cards(id) on delete cascade,
  criado_em timestamptz not null default now(), primary key (estoque_id, card_id)
);
-- "conteudo" é a cópia congelada no momento da emissão: a ordem não muda se a análise mudar.
create table if not exists ordens_compra (
  id serial primary key, numero text unique, card_id int not null references cards(id), analise_id int not null references analises(id),
  conteudo jsonb not null, status text not null default 'Rascunho', criado_em timestamptz not null default now()
);
create table if not exists ordens_servico (
  id serial primary key, numero text unique, card_id int not null references cards(id), analise_id int not null unique references analises(id),
  conteudo jsonb not null, status text not null default 'Aberta', criado_em timestamptz not null default now()
);
