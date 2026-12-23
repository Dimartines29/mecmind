"""SQL das telas. O que muda o quadro reusa o mm.py, para a tela e o agente seguirem as mesmas regras."""
import mm


def quadro():
    with mm.conectar() as con:
        listas = con.execute('select id, nome from listas order by posicao').fetchall()
        cards = con.execute(
            'select c.id, c.lista_id, c.titulo, c.cliente, c.quantidade, c.prazo, a.status as analise, '
            'coalesce(jsonb_array_length(a.bloqueios), 0) as bloqueios '
            'from cards c left join lateral (select status, bloqueios from analises where card_id = c.id '
            'order by versao desc limit 1) a on true where not c.arquivado order by c.posicao, c.id').fetchall()
    por_lista = {l['id']: l for l in listas}
    for l in listas:
        l['cards'] = []
    for c in cards:
        por_lista[c['lista_id']]['cards'].append(c)
    return listas


def detalhe(cid):
    with mm.conectar() as con:
        c = con.execute('select c.*, l.nome as lista from cards c join listas l on l.id = c.lista_id where c.id = %s',
                        (cid,)).fetchone()
        if not c:
            return None
        return {
            'card': c,
            'anexos': con.execute('select id, nome, tamanho from anexos where card_id = %s order by id', (cid,)).fetchall(),
            'analise': con.execute('select * from analises where card_id = %s order by versao desc limit 1', (cid,)).fetchone(),
            'comentarios': con.execute('select autor, texto, criado_em from comentarios where card_id = %s order by id desc',
                                       (cid,)).fetchall(),
        }


def anexo(aid):
    with mm.conectar() as con:
        return con.execute('select nome, mime, conteudo from anexos where id = %s', (aid,)).fetchone()


def novo_card(**campos):
    with mm.conectar() as con:
        return mm.criar_card(con, autor='kanban', **campos)


def mover(cid, lista_id, indice):
    """False se o card ou a lista não existe mais. Só registra no histórico a troca de lista."""
    with mm.conectar() as con:
        c = con.execute('select lista_id from cards where id = %s and not arquivado for update', (cid,)).fetchone()
        l = con.execute('select nome from listas where id = %s', (lista_id,)).fetchone()
        if not c or not l:
            return False
        mm.posicionar(con, cid, lista_id, indice)
        if c['lista_id'] != lista_id:
            mm.comentar(con, cid, f'Movido para {l["nome"]}', 'kanban')
    return True


def comentar(cid, texto, autor):
    with mm.conectar() as con:
        mm.achar_card(con, cid)
        mm.comentar(con, cid, texto, autor)


def arquivar(cid):
    with mm.conectar() as con:
        c = mm.achar_card(con, cid, travar=True)
        if c['arquivado']:
            return
        con.execute('update cards set arquivado = true, atualizado_em = now() where id = %s', (cid,))
        mm.renumerar(con, [r['id'] for r in con.execute(
            'select id from cards where lista_id = %s and not arquivado order by posicao, id', (c['lista_id'],))])
        mm.comentar(con, cid, 'Card arquivado', 'kanban')
