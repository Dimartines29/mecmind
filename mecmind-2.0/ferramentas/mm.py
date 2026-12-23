#!/usr/bin/env python3
"""mm: comandos do MecMind 2.0.

O agente lê o desenho e decide; este programa faz o que não pode ser "de cabeça":
cálculo de matéria-prima, conferência, gravação no Neon e emissão de OC e OS.

Uso: python3 ferramentas/mm.py <comando> --help
"""
import argparse
import csv
import hashlib
import io
import json
import math
import mimetypes
import os
import re
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CATALOGOS = RAIZ / 'conhecimento' / 'catalogos'
EMPRESA = RAIZ / 'conhecimento' / 'empresa'
SAIDA = RAIZ / 'saida'


class Erro(Exception):
    """Erro esperado: vira mensagem curta, sem traceback."""


# ---------------------------------------------------------------- utilidades

def parametros():
    return json.loads((EMPRESA / 'parametros.json').read_text(encoding='utf-8'))


def ler_csv(caminho):
    with open(caminho, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def num(v, nome='valor'):
    if v is None or v == '' or isinstance(v, bool):
        return None
    try:
        n = float(str(v).replace(',', '.')) if not isinstance(v, (int, float)) else float(v)
    except ValueError:
        raise Erro(f'{nome} não é número: {v!r}')
    if not math.isfinite(n):
        raise Erro(f'{nome} inválido: {v!r}')
    return n


def positivo(v, nome):
    n = num(v, nome)
    if n is None or n <= 0:
        raise Erro(f'{nome} precisa ser maior que zero')
    return n


def br(n, casas=2):
    s = f'{n:,.{casas}f}'.replace(',', '_').replace('.', ',').replace('_', '.')
    return s.rstrip('0').rstrip(',') if ',' in s else s


def densidade(material):
    """kg/mm³. Sem material reconhecido, assume aço carbono."""
    m = (material or '').lower()
    for padrao, d in (
        (r'inox|\b(304|316|310|410|420|430)l?\b', 7.93), (r'alum|\b(6061|6351|6063|7075|5052)\b', 2.70),
        (r'lat[aã]o', 8.50), (r'bronze|tm23', 8.80), (r'cobre', 8.96),
        (r'ferro fundido|gg-?\d|fc-?\d', 7.20), (r'nylon|poliamida', 1.15), (r'uhmw', 0.94),
    ):
        if re.search(padrao, m):
            return d * 1e-6
    return 7.85e-6


def grau(material):
    """'AISI 1045 trefilado' e 'SAE 1045' são o mesmo grau: '1045'."""
    m = (material or '').lower().strip()
    g = re.search(r'\b(\d{3,4}l?)\b', m)
    return g.group(1) if g else m


# ------------------------------------------------------------- matéria-prima

def calcular_barra(mp, p):
    df = positivo(mp.get('diametro_final_mm'), 'diametro_final_mm')
    lf = positivo(mp.get('comprimento_final_mm'), 'comprimento_final_mm')
    sd = num(mp.get('sobremetal_diametro_mm'))
    sl = num(mp.get('sobremetal_comprimento_mm'))
    sd = p['sobremetal_diametro_mm'] if sd is None else sd
    sl = p['sobremetal_comprimento_mm'] if sl is None else sl
    if sd < 0 or sl < 0:
        raise Erro('sobremetal não pode ser negativo')
    alvo, comp = df + sd, lf + sl
    linhas = sorted(ler_csv(CATALOGOS / 'barras-redondas.csv'), key=lambda r: float(r['diametro_mm']))
    escolha = next((r for r in linhas if float(r['diametro_mm']) + 1e-6 >= alvo), None)
    if not escolha:
        raise Erro(f'nenhuma barra do catálogo atende Ø{br(alvo)} mm; avalie chapa, forjado ou peça composta')
    d = float(escolha['diametro_mm'])
    return {
        'diametro_minimo_mm': round(alvo, 2), 'bitola': escolha['bitola'], 'diametro_mm': d,
        'comprimento_mm': round(comp, 2),
        'peso_unitario_kg': round(math.pi / 4 * d * d * comp * densidade(mp.get('material')), 2),
        'descricao': f'Barra redonda - {mp.get("material")} - Ø {escolha["bitola"]} ({br(d)} mm) x {br(comp)} mm',
    }


def calcular_chapa(mp, p):
    ef = positivo(mp.get('espessura_final_mm'), 'espessura_final_mm')
    a = positivo(mp.get('comprimento_final_mm'), 'comprimento_final_mm')
    b = positivo(mp.get('largura_final_mm'), 'largura_final_mm')
    linhas = sorted(ler_csv(CATALOGOS / 'chapas.csv'), key=lambda r: float(r['espessura_mm']))
    aviso = None
    if mp.get('usina_espessura'):
        s = num(mp.get('sobremetal_espessura_mm'))
        s = p['sobremetal_espessura_mm'] if s is None else s
        if s < 0:
            raise Erro('sobremetal não pode ser negativo')
        esc = next((r for r in linhas if float(r['espessura_mm']) + 1e-6 >= ef + s), None)
        if not esc:
            raise Erro(f'nenhuma chapa do catálogo atende {br(ef + s)} mm')
    else:
        esc = min(linhas, key=lambda r: abs(float(r['espessura_mm']) - ef))
        dif = float(esc['espessura_mm']) - ef
        if abs(dif) > 0.05:
            aviso = (f'chapa comercial mais próxima de {br(ef)} mm tem {br(float(esc["espessura_mm"]))} mm '
                     f'({"+" if dif > 0 else "-"}{br(abs(dif))}); confirme se o desenho aceita')
    e = float(esc['espessura_mm'])
    r = {
        'bitola': esc['bitola'], 'espessura_mm': e, 'comprimento_mm': a, 'largura_mm': b,
        'peso_unitario_kg': round(e * a * b * densidade(mp.get('material')), 2),
        'descricao': f'Chapa - {mp.get("material")} - {esc["bitola"]} ({br(e)} mm) x {br(a)} x {br(b)} mm',
    }
    if aviso:
        r['aviso'] = aviso
    return r


def calcular_tubo(mp, p):
    de = positivo(mp.get('diametro_externo_final_mm'), 'diametro_externo_final_mm')
    di = positivo(mp.get('diametro_interno_final_mm'), 'diametro_interno_final_mm')
    lf = positivo(mp.get('comprimento_final_mm'), 'comprimento_final_mm')
    if di >= de:
        raise Erro('diâmetro interno maior ou igual ao externo')
    sl = num(mp.get('sobremetal_comprimento_mm'))
    comp = lf + (p['sobremetal_comprimento_mm'] if sl is None else sl)
    tubos = [(float(r['diametro_externo_mm']), float(r['parede_mm'])) for r in ler_csv(CATALOGOS / 'tubos.csv')]
    aviso = None
    if mp.get('usina_diametros'):
        s = num(mp.get('sobremetal_diametro_mm'))
        s = p['sobremetal_diametro_mm'] if s is None else s
        ok = [(d, t) for d, t in tubos if d >= de + s - 1e-6 and d - 2 * t <= di - s + 1e-6]
        if not ok:
            raise Erro(f'nenhum tubo do catálogo tem parede para usinar Ø{br(de)}/{br(di)} com {br(s)} mm de '
                       'sobremetal; cote tubo mecânico (falta esse catálogo) ou use barra')
        d, t = min(ok, key=lambda x: x[1] * (x[0] - x[1]))
    else:
        parede = (de - di) / 2
        d, t = min(tubos, key=lambda x: (abs(x[0] - de), abs(x[1] - parede)))
        if abs(d - de) > 0.3 or abs(t - parede) > 0.1:
            aviso = (f'não há tubo Ø{br(de)} x {br(parede)}; o mais próximo é Ø{br(d)} x {br(t)}. '
                     'Confirme com o projetista')
    r = {
        'diametro_externo_mm': d, 'parede_mm': t, 'comprimento_mm': round(comp, 2),
        'peso_unitario_kg': round(math.pi * t * (d - t) * comp * densidade(mp.get('material')), 2),
        'descricao': f'Tubo - {mp.get("material")} - Ø {br(d)} x parede {br(t)} mm x {br(comp)} mm',
    }
    if aviso:
        r['aviso'] = aviso
    return r


CALCULO = {'barra': calcular_barra, 'chapa': calcular_chapa, 'tubo': calcular_tubo}


def calcular_materia(mp, p):
    forma = mp.get('forma')
    if forma not in CALCULO:
        raise Erro(f'forma de matéria-prima desconhecida: {forma!r} (use barra, chapa ou tubo)')
    return CALCULO[forma](mp, p)


def calcular_dobra(abas, angulos, raio, espessura, k, externas):
    """Desenvolvimento plano. Ângulo = quanto a chapa gira na dobra (aba em pé = 90)."""
    if len(abas) != len(angulos) + 1:
        raise Erro('o número de abas precisa ser o número de dobras + 1')
    if not 0 < k <= 0.5:
        raise Erro('fator K fora de 0 a 0,5')
    if any(not 0 < a < 180 for a in angulos):
        raise Erro('ângulo de dobra precisa estar entre 0 e 180')
    if any(a <= 0 for a in abas) or raio < 0 or espessura <= 0:
        raise Erro('medidas inválidas')
    retos = list(abas)
    if externas:
        for i, a in enumerate(angulos):
            recuo = math.tan(math.radians(a) / 2) * (raio + espessura)
            retos[i] -= recuo
            retos[i + 1] -= recuo
        if min(retos) <= 0:
            raise Erro('aba menor que a região de dobra; não dá para dobrar assim')
    arcos = [math.radians(a) * (raio + k * espessura) for a in angulos]
    return {'desenvolvimento_mm': round(sum(retos) + sum(arcos), 2),
            'trechos_retos_mm': [round(x, 2) for x in retos], 'arcos_mm': [round(x, 2) for x in arcos]}


# --------------------------------------------------------------- conferência

def conferir(a, p=None):
    """Devolve (bloqueios, avisos, materia). Bloqueio impede aprovar sem ciência explícita."""
    p = p or parametros()
    bloq, avisos, materia = [], [], []
    for campo in ('titulo', 'tipo', 'quantidade', 'material', 'operacoes', 'materia_prima'):
        if not a.get(campo):
            bloq.append(f'campo obrigatório vazio: {campo}')

    q = a.get('quantidade')
    if q is not None and (isinstance(q, bool) or not isinstance(q, int) or q < 1):
        bloq.append(f'quantidade inválida: {q!r}')

    mat = a.get('material') or {}
    if isinstance(mat, dict) and (mat.get('origem') == 'nao_especificado' or not mat.get('texto')):
        bloq.append('material não especificado no desenho: perguntar antes de comprar')

    cad = a.get('cadeia_comprimento') or {}
    if cad.get('total_mm') and cad.get('parcelas_mm'):
        soma = sum(num(x) for x in cad['parcelas_mm'])
        if abs(soma - num(cad['total_mm'])) > 0.05:
            bloq.append(f'cotas não fecham: parcelas somam {br(soma)} mm e o total é {br(num(cad["total_mm"]))} mm')

    trechos = a.get('trechos') or []
    peso_calc = 0
    for t in trechos:
        d, i, c = num(t.get('diametro_mm')), num(t.get('diametro_interno_mm')) or 0, num(t.get('comprimento_mm'))
        if not d or not c or i >= d:
            bloq.append(f'trecho inválido: {t}')
            continue
        peso_calc += math.pi / 4 * (d * d - i * i) * c * densidade(mat.get('texto') if isinstance(mat, dict) else '')
    peso = num(a.get('peso_acabado_kg'))
    if peso and peso_calc and not 0.97 <= peso_calc / peso <= 1.15:
        bloq.append(f'peso não bate: pelas cotas lidas daria {br(peso_calc)} kg, a legenda diz {br(peso)} kg; '
                    'alguma cota foi lida errada ou falta geometria')

    bruto_total = 0
    for mp in a.get('materia_prima') or []:
        try:
            r = calcular_materia(mp, p)
        except Erro as e:
            bloq.append(f'matéria-prima "{mp.get("item", "?")}": {e}')
            continue
        n = mp.get('pecas_por_conjunto', 1)
        if isinstance(n, bool) or not isinstance(n, int) or n < 1:
            bloq.append(f'pecas_por_conjunto inválido em "{mp.get("item", "?")}": {n!r}')
            continue
        if not mp.get('material'):
            bloq.append(f'matéria-prima "{mp.get("item", "?")}" sem material')
        if 'aviso' in r:
            avisos.append(r['aviso'])
        bruto_total += r['peso_unitario_kg'] * n
        materia.append(dict(r, item=mp.get('item'), forma=mp['forma'], material=mp.get('material'), por_conjunto=n))
        if any(mp.get(k) is not None for k in mp if k.startswith('sobremetal')) and not mp.get('motivo_sobremetal'):
            avisos.append(f'"{mp.get("item")}": sobremetal fora do padrão da empresa sem motivo registrado')
        if mp['forma'] == 'barra' and trechos and a.get('tipo') == 'eixo':
            maior = max(num(t.get('diametro_mm')) or 0 for t in trechos)
            if num(mp.get('diametro_final_mm')) + 0.01 < maior:
                bloq.append(f'barra calculada para Ø{mp["diametro_final_mm"]}, mas a peça tem Ø{br(maior)}')
    if peso and bruto_total / peso > p['alerta_relacao_bruto_acabado']:
        avisos.append(f'material bruto de {br(bruto_total, 1)} kg para peça de {br(peso)} kg '
                      f'({br(bruto_total / peso, 1)}x): avaliar peça composta (ex.: eixo + chapa soldada)')

    maquinas = {r['nome'].strip().lower() for r in ler_csv(EMPRESA / 'maquinas.csv')}
    for op in a.get('operacoes') or []:
        if op.get('externo'):
            continue
        if not op.get('maquina'):
            avisos.append(f'operação sem máquina: {op.get("nome")}')
        elif op['maquina'].strip().lower() not in maquinas:
            avisos.append(f'máquina fora do cadastro da empresa: {op["maquina"]}')

    for c in a.get('caracteristicas') or []:
        if c.get('origem') == 'estimado':
            avisos.append(f'valor ESTIMADO, não lido: {c.get("descricao")} = {c.get("cota")}')
    for d in a.get('duvidas') or []:
        (bloq if d.get('bloqueante') else avisos).append('dúvida: ' + d.get('pergunta', ''))
    if not a.get('inspecao'):
        avisos.append('sem plano de inspeção')
    return bloq, avisos, materia


# --------------------------------------------------------------------- banco

def conectar():
    try:
        import psycopg
        from psycopg.rows import dict_row
    except ImportError:
        raise Erro('falta instalar as dependências: pip install -r requirements.txt')
    url = os.environ.get('DATABASE_URL')
    env = RAIZ / '.env'
    if not url and env.exists():
        for linha in env.read_text(encoding='utf-8').splitlines():
            if linha.strip().startswith('DATABASE_URL='):
                url = linha.split('=', 1)[1].strip().strip('"\'')
    if not url:
        raise Erro('DATABASE_URL não definida: copie .env.example para .env e cole a conexão do Neon')
    try:
        # prepare_threshold=None: compatível com a conexão "pooled" do Neon.
        con = psycopg.connect(url, row_factory=dict_row, prepare_threshold=None, connect_timeout=15)
    except psycopg.OperationalError as e:
        raise Erro('não conectei ao banco: ' + re.sub(r'postgres(ql)?://\S+', '<url>', str(e)).strip())
    con.execute('set local search_path to mecmind')
    return con


def achar_card(con, cid, travar=False):
    c = con.execute('select c.*, l.nome as lista from cards c join listas l on l.id = c.lista_id where c.id = %s'
                    + (' for update of c' if travar else ''), (cid,)).fetchone()
    if not c:
        raise Erro(f'card {cid} não existe')
    return c


def mover(con, cid, lista, autor='mecmind'):
    l = con.execute('select * from listas where lower(nome) = lower(%s)', (lista,)).fetchone()
    if not l:
        nomes = ', '.join(r['nome'] for r in con.execute('select nome from listas order by posicao'))
        raise Erro(f'lista {lista!r} não existe. Listas: {nomes}')
    posicionar(con, cid, l['id'])
    comentar(con, cid, f'Movido para {l["nome"]}', autor)


def posicionar(con, cid, lista_id, indice=None):
    """Põe o card na lista, no índice pedido (ou no fim), e renumera a lista. Arquivados não contam."""
    # Trava as listas envolvidas: dois arrastes ao mesmo tempo não embaralham a ordem.
    origem = con.execute('select lista_id from cards where id = %s', (cid,)).fetchone()['lista_id']
    con.execute('select id from listas where id = any(%s) order by id for update', ([origem, lista_id],))
    ordem = [r['id'] for r in con.execute('select id from cards where lista_id = %s and id <> %s and not arquivado '
                                          'order by posicao, id', (lista_id, cid))]
    ordem.insert(len(ordem) if indice is None else max(0, min(indice, len(ordem))), cid)
    con.execute('update cards set lista_id = %s, atualizado_em = now() where id = %s', (lista_id, cid))
    renumerar(con, ordem)
    if origem != lista_id:
        renumerar(con, [r['id'] for r in con.execute('select id from cards where lista_id = %s and not arquivado '
                                                     'order by posicao, id', (origem,))])


def renumerar(con, ids):
    con.execute('update cards c set posicao = n.ordem - 1 from unnest(%s::int[]) with ordinality as n(id, ordem) '
                'where c.id = n.id', (ids,))


def criar_card(con, titulo, quantidade, nome_arquivo, conteudo, cliente=None, codigo=None, revisao=None,
               prazo=None, repetir=False, autor='mecmind'):
    if quantidade < 1:
        raise Erro('quantidade precisa ser ao menos 1')
    con.execute('select pg_advisory_xact_lock(727001)')
    rep = con.execute('select card_id from anexos where sha256 = %s order by card_id limit 1',
                      (hashlib.sha256(conteudo).hexdigest(),)).fetchone()
    if rep and not repetir:
        raise Erro(f'este desenho já está no card {rep["card_id"]}. Se for um novo pedido, marque como repetido (--repetir)')
    lista = con.execute('select id from listas order by posicao limit 1').fetchone()
    cid = con.execute('insert into cards (lista_id, titulo, cliente, codigo_desenho, revisao, quantidade, prazo) '
                      'values (%s,%s,%s,%s,%s,%s,%s) returning id',
                      (lista['id'], titulo, cliente, codigo, revisao, quantidade, prazo)).fetchone()['id']
    posicionar(con, cid, lista['id'])
    anexar(con, cid, nome_arquivo, conteudo)
    comentar(con, cid, f'Card criado a partir do desenho {nome_arquivo}', autor)
    return cid


def comentar(con, cid, texto, autor='mecmind'):
    con.execute('insert into comentarios (card_id, autor, texto) values (%s, %s, %s)', (cid, autor, texto))


def anexar(con, cid, nome, conteudo):
    mime = mimetypes.guess_type(nome)[0] or 'application/octet-stream'
    con.execute('insert into anexos (card_id, nome, mime, tamanho, sha256, conteudo) values (%s,%s,%s,%s,%s,%s) '
                'on conflict (card_id, sha256) do nothing',
                (cid, nome, mime, len(conteudo), hashlib.sha256(conteudo).hexdigest(), conteudo))


def buscar_estoque(con, m, total, cid, p, usados):
    """Menor item do estoque que atende. Item reservado por outro card não é oferecido."""
    linhas = con.execute(
        "select * from estoque e where forma = %s and quantidade > 0 and not exists "
        "(select 1 from reservas r where r.estoque_id = e.id and r.card_id <> %s)", (m['forma'], cid)).fetchall()
    ok = []
    corte = p['perda_por_corte_mm']
    for e in linhas:
        if e['id'] in usados or grau(e['material']) != grau(m['material']):
            continue
        comp = float(e['comprimento_mm'] or 0)
        if m['forma'] == 'chapa':
            if abs(float(e['espessura_mm'] or 0) - m['espessura_mm']) > 0.05:
                continue
            A, B, a, b = comp, float(e['largura_mm'] or 0), m['comprimento_mm'] + corte, m['largura_mm'] + corte
            cabem = max(int((A + corte) // a) * int((B + corte) // b), int((A + corte) // b) * int((B + corte) // a))
            folga = 0
        elif m['forma'] == 'barra':
            folga = float(e['diametro_mm'] or 0) - m['diametro_minimo_mm']
            if folga < -1e-6 or folga > p['excesso_maximo_diametro_estoque_mm']:
                continue
            cabem = int((comp + corte) // (m['comprimento_mm'] + corte))
        else:
            if (abs(float(e['diametro_mm'] or 0) - m['diametro_externo_mm']) > 0.05
                    or abs(float(e['espessura_mm'] or 0) - m['parede_mm']) > 0.05):
                continue
            folga, cabem = 0, int((comp + corte) // (m['comprimento_mm'] + corte))
        if cabem * e['quantidade'] >= total:
            ok.append((folga, comp, e))
    return min(ok, key=lambda x: (x[0], x[1], x[2]['id']))[2] if ok else None


# ------------------------------------------------------------------ comandos

def cmd_iniciar(a):
    with conectar() as con:
        con.execute((RAIZ / 'banco' / 'schema.sql').read_text(encoding='utf-8'))
    print('Banco pronto (schema "mecmind").')


def cmd_novo_card(a):
    arq = Path(a.desenho).expanduser()
    if not arq.is_file():
        raise Erro(f'desenho não encontrado: {arq}')
    with conectar() as con:
        cid = criar_card(con, a.titulo, a.quantidade, arq.name, arq.read_bytes(), a.cliente, a.codigo, a.revisao,
                         a.prazo, a.repetir)
    print(f'Card {cid} criado com o desenho anexado.')


def cmd_board(a):
    with conectar() as con:
        for l in con.execute('select * from listas order by posicao').fetchall():
            cs = con.execute('select * from cards where lista_id = %s and not arquivado order by posicao, id', (l['id'],)).fetchall()
            print(f'\n{l["nome"]} ({len(cs)})')
            for c in cs:
                print(f'  #{c["id"]} {c["titulo"]} | {c["quantidade"]} pç' + (f' | prazo {c["prazo"]:%d/%m/%Y}' if c['prazo'] else ''))


def cmd_card(a):
    with conectar() as con:
        c = achar_card(con, a.card)
        print(f'#{c["id"]} {c["titulo"]} [{c["lista"]}] | {c["quantidade"]} pç | cliente: {c["cliente"] or "-"} | '
              f'desenho: {c["codigo_desenho"] or "-"} rev {c["revisao"] or "-"}')
        for x in con.execute('select id, nome, tamanho from anexos where card_id = %s order by id', (a.card,)):
            print(f'  anexo {x["id"]}: {x["nome"]} ({x["tamanho"] // 1024} KB)')
        an = con.execute('select * from analises where card_id = %s order by versao desc limit 1', (a.card,)).fetchone()
        if an:
            print(f'  análise v{an["versao"]}: {an["status"]}')
            for b in an['bloqueios']:
                print(f'    BLOQUEIO: {b}')
            for v in an['avisos']:
                print(f'    aviso: {v}')
        for t in ('ordens_compra', 'ordens_servico'):
            for o in con.execute(f'select numero, status from {t} where card_id = %s order by id', (a.card,)):
                print(f'  {o["numero"]}: {o["status"]}')
        for m in con.execute('select * from comentarios where card_id = %s order by id', (a.card,)):
            print(f'  {m["criado_em"]:%d/%m %H:%M} {m["autor"]}: {m["texto"]}')


def cmd_mover(a):
    with conectar() as con:
        achar_card(con, a.card)
        mover(con, a.card, a.lista, a.autor)
    print('Movido.')


def cmd_comentar(a):
    with conectar() as con:
        achar_card(con, a.card)
        comentar(con, a.card, a.texto, a.autor)
    print('Comentado.')


def cmd_baixar(a):
    with conectar() as con:
        x = con.execute('select nome, conteudo from anexos where id = %s', (a.anexo,)).fetchone()
    if not x:
        raise Erro('anexo não existe')
    SAIDA.mkdir(exist_ok=True)
    destino = SAIDA / Path(x['nome']).name
    destino.write_bytes(x['conteudo'])
    print(destino)


def carregar_analise(caminho):
    try:
        a = json.loads(Path(caminho).read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError) as e:
        raise Erro(f'não li a análise: {e}')
    if not isinstance(a, dict):
        raise Erro('a análise precisa ser um objeto JSON')
    return a


def mostrar_conferencia(bloq, avisos, materia, qtd):
    for m in materia:
        n = m['por_conjunto'] * (qtd or 1)
        print(f'MATÉRIA-PRIMA {m["item"]}: {n} x {m["descricao"]} | {br(m["peso_unitario_kg"] * n)} kg')
    for b in bloq:
        print(f'BLOQUEIO: {b}')
    for v in avisos:
        print(f'aviso: {v}')
    if not bloq and not avisos:
        print('Conferência sem pendências.')


def cmd_conferir(a):
    an = carregar_analise(a.arquivo)
    bloq, avisos, materia = conferir(an)
    mostrar_conferencia(bloq, avisos, materia, an.get('quantidade') if isinstance(an.get('quantidade'), int) else 1)


def cmd_salvar(a):
    an = carregar_analise(a.arquivo)
    bloq, avisos, materia = conferir(an)
    with conectar() as con:
        c = achar_card(con, a.card, travar=True)
        if an.get('quantidade') != c['quantidade']:
            bloq.append(f'quantidade da análise ({an.get("quantidade")}) difere da do card ({c["quantidade"]})')
        v = con.execute('select coalesce(max(versao), 0) + 1 as v from analises where card_id = %s', (a.card,)).fetchone()['v']
        con.execute("update analises set status = 'substituida' where card_id = %s", (a.card,))
        con.execute('insert into analises (card_id, versao, dados, materia, bloqueios, avisos) values (%s,%s,%s,%s,%s,%s)',
                    (a.card, v, *[json.dumps(x, ensure_ascii=False) for x in (an, materia, bloq, avisos)]))
        comentar(con, a.card, f'Análise v{v} salva: {len(bloq)} bloqueio(s), {len(avisos)} aviso(s)')
        mover(con, a.card, 'Aguardando aprovação')
    mostrar_conferencia(bloq, avisos, materia, c['quantidade'])
    print(f'Análise v{v} salva no card {a.card}. Falta uma pessoa aprovar.')


def cmd_aprovar(a):
    with conectar() as con:
        achar_card(con, a.card, travar=True)
        an = con.execute("select * from analises where card_id = %s and status = 'rascunho'", (a.card,)).fetchone()
        if not an:
            raise Erro('não há análise aguardando aprovação neste card')
        if an['bloqueios'] and not a.ciente:
            raise Erro('há bloqueios em aberto:\n  - ' + '\n  - '.join(an['bloqueios'])
                       + '\nCorrija a análise e salve de novo, ou registre a decisão com --ciente "motivo"')
        con.execute("update analises set status = 'aprovada', aprovado_por = %s, ciente = %s, aprovado_em = now() where id = %s",
                    (a.por, a.ciente, an['id']))
        comentar(con, a.card, f'Análise v{an["versao"]} aprovada' + (f'. Ciente dos bloqueios: {a.ciente}' if a.ciente else ''), a.por)
    print(f'Análise v{an["versao"]} aprovada por {a.por}.')


def cmd_ordens(a):
    p = parametros()
    empresa = p['empresa']
    with conectar() as con:
        c = achar_card(con, a.card, travar=True)
        con.execute('lock table reservas in share row exclusive mode')
        an = con.execute("select * from analises where card_id = %s and status = 'aprovada'", (a.card,)).fetchone()
        if not an:
            raise Erro('a análise mais recente ainda não foi aprovada por uma pessoa')
        ja = con.execute('select numero from ordens_servico where analise_id = %s', (an['id'],)).fetchone()
        if ja:
            raise Erro(f'esta análise já gerou a {ja["numero"]}')
        presas = con.execute("select numero from ordens_compra where card_id = %s and status not in ('Rascunho','Cancelada') "
                             "union all select numero from ordens_servico where card_id = %s and status not in ('Aberta','Cancelada')",
                             (a.card, a.card)).fetchall()
        if presas:
            raise Erro('já existe ordem em andamento neste card (' + ', '.join(o['numero'] for o in presas)
                       + '); resolva com compras/produção antes de emitir outra')
        con.execute("update ordens_compra set status = 'Cancelada' where card_id = %s and status = 'Rascunho'", (a.card,))
        con.execute("update ordens_servico set status = 'Cancelada' where card_id = %s and status = 'Aberta'", (a.card,))
        con.execute('delete from reservas where card_id = %s', (a.card,))

        dados, itens, separar, usados = an['dados'], [], [], set()
        for m in an['materia']:
            total = m['por_conjunto'] * c['quantidade']
            e = buscar_estoque(con, m, total, a.card, p, usados)
            if e:
                usados.add(e['id'])
                con.execute('insert into reservas (estoque_id, card_id) values (%s, %s) on conflict do nothing', (e['id'], a.card))
                separar.append(f'{total} x {m["descricao"]}: retirar do estoque {e["codigo"]} ({e["descricao"]})')
            else:
                separar.append(f'{total} x {m["descricao"]}: comprar')
                itens.append({'descricao': m['descricao'], 'material': m['material'], 'quantidade': total, 'unidade': 'pç',
                              'peso_kg': round(m['peso_unitario_kg'] * total, 2), 'observacao': m['item'] or ''})
        for i in dados.get('itens_comerciais') or []:
            itens.append({'descricao': i['descricao'], 'material': i.get('especificacao', ''),
                          'quantidade': i.get('quantidade', 1) * c['quantidade'], 'unidade': i.get('unidade', 'pç'),
                          'peso_kg': None, 'observacao': i.get('observacao', '')})
        SAIDA.mkdir(exist_ok=True)
        gerados = []

        def emitir(tabela, prefixo, conteudo):
            o = con.execute(f"insert into {tabela} (card_id, analise_id, conteudo) values (%s, %s, %s) returning id",
                            (a.card, an['id'], json.dumps(conteudo, ensure_ascii=False))).fetchone()
            n = f'{prefixo}-{date.today().year}-{o["id"]:05d}'
            con.execute(f'update {tabela} set numero = %s where id = %s', (n, o['id']))
            return n

        if itens:
            oc = emitir('ordens_compra', 'OC', {'itens': itens})
            gerados.append((f'{oc}.csv', csv_oc(oc, empresa, c, itens)))
        os_ = emitir('ordens_servico', 'OS', {'analise': dados, 'separar': separar, 'avisos': an['avisos']})
        gerados.append((f'{os_}.pdf', pdf_os(os_, empresa, c, an, separar)))
        for nome, conteudo in gerados:
            anexar(con, a.card, nome, conteudo)
        comentar(con, a.card, 'Emitido: ' + ', '.join(n for n, _ in gerados))
        mover(con, a.card, 'Compras' if itens else 'Produção')
    for nome, conteudo in gerados:
        (SAIDA / nome).write_bytes(conteudo)
        print(SAIDA / nome)


def cmd_estoque_importar(a):
    linhas = ler_csv(a.arquivo)
    with conectar() as con:
        for i, r in enumerate(linhas, 2):
            if not r.get('codigo') or r.get('forma') not in CALCULO or not r.get('material'):
                raise Erro(f'linha {i}: precisa de codigo, material e forma (barra, chapa ou tubo). Nada foi importado')
            q = num(r.get('quantidade'), f'linha {i} quantidade')
            if q is None or q < 0 or q != int(q):
                raise Erro(f'linha {i}: quantidade inválida. Nada foi importado')
            con.execute(
                'insert into estoque (codigo, descricao, forma, material, diametro_mm, espessura_mm, comprimento_mm, largura_mm, quantidade) '
                'values (%s,%s,%s,%s,%s,%s,%s,%s,%s) on conflict (codigo) do update set descricao=excluded.descricao, '
                'forma=excluded.forma, material=excluded.material, diametro_mm=excluded.diametro_mm, espessura_mm=excluded.espessura_mm, '
                'comprimento_mm=excluded.comprimento_mm, largura_mm=excluded.largura_mm, quantidade=excluded.quantidade',
                (r['codigo'], r.get('descricao') or r['codigo'], r['forma'], r['material'], num(r.get('diametro_mm')),
                 num(r.get('espessura_mm')), num(r.get('comprimento_mm')), num(r.get('largura_mm')), int(q)))
    print(f'{len(linhas)} itens de estoque importados.')


def cmd_dobra(a):
    print(json.dumps(calcular_dobra(a.abas, a.angulos, a.raio, a.espessura, a.k, a.medidas == 'externas'), ensure_ascii=False))


# ---------------------------------------------------------------- documentos

def celula(v):
    """Evita que texto vindo de um desenho vire fórmula no Excel."""
    s = '' if v is None else (br(v) if isinstance(v, float) else str(v))
    return "'" + s if s[:1] in ('=', '+', '-', '@') else s


def csv_oc(numero, empresa, c, itens):
    b = io.StringIO()
    w = csv.writer(b, delimiter=';')
    w.writerow([f'Ordem de Compra: {numero} (RASCUNHO)'])
    w.writerow([f'Empresa: {empresa}'])
    w.writerow([celula(f'Card {c["id"]}: {c["titulo"]}')])
    w.writerow([f'Data: {date.today():%d/%m/%Y}'])
    w.writerow([])
    w.writerow(['Item', 'Descrição', 'Material', 'Quantidade', 'Unidade', 'Peso total (kg)', 'Observação'])
    for n, i in enumerate(itens, 1):
        w.writerow([n] + [celula(i[k]) for k in ('descricao', 'material', 'quantidade', 'unidade', 'peso_kg', 'observacao')])
    return ('\ufeff' + b.getvalue()).encode('utf-8')


def pdf_os(numero, empresa, c, an, separar):
    from xml.sax.saxutils import escape
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    d = an['dados']
    n = ParagraphStyle('n', fontName='Helvetica', fontSize=10, leading=13)
    h = ParagraphStyle('h', parent=n, fontName='Helvetica-Bold', fontSize=11.5, leading=15, spaceBefore=10, spaceAfter=4)
    tit = ParagraphStyle('t', parent=n, fontName='Helvetica-Bold', fontSize=17, leading=22)
    neg = ParagraphStyle('b', parent=n, fontName='Helvetica-Bold')

    def P(t, s=n):
        t = str(t if t not in (None, '') else '-')
        for x, y in (('≤', 'até '), ('≥', 'mín. '), ('→', '->'), ('μ', 'µ'), ('⌀', 'Ø'), ('–', '-'), ('—', '-')):
            t = t.replace(x, y)
        return Paragraph(escape(t), s)

    def tabela(linhas, larguras, cab=True):
        t = Table([[P(x, neg if cab and i == 0 else n) for x in l] for i, l in enumerate(linhas)],
                  colWidths=[x * mm for x in larguras], repeatRows=1 if cab else 0)
        est = [('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#9aa3ad')), ('VALIGN', (0, 0), (-1, -1), 'TOP')]
        if cab:
            est.append(('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e6eaee')))
        t.setStyle(TableStyle(est))
        return t

    hist = [P(f'ORDEM DE SERVIÇO {numero}', tit), Spacer(1, 4), tabela([
        ['Empresa', empresa, 'Data', f'{date.today():%d/%m/%Y}'],
        ['Peça', c['titulo'], 'Quantidade', f'{c["quantidade"]} pç'],
        ['Desenho', f'{c["codigo_desenho"] or "-"}  rev. {c["revisao"] or "-"}', 'Prazo', f'{c["prazo"]:%d/%m/%Y}' if c['prazo'] else '-'],
        ['Material', d['material'].get('texto') or 'NÃO ESPECIFICADO', 'Card', f'#{c["id"]}, análise v{an["versao"]}'],
        ['Cliente', c['cliente'], 'Aprovado por', an['aprovado_por']],
    ], [22, 78, 28, 46], cab=False)]
    hist += [P('Matéria-prima', h)] + [P(s) for s in separar]
    ops = [['Nº', 'Operação', 'Máquina', 'O que fazer', 'Visto']]
    for i, o in enumerate(d['operacoes'], 1):
        ops.append([i * 10, o.get('nome'), 'SERVIÇO EXTERNO' if o.get('externo') else o.get('maquina'), o.get('descricao'), ' '])
    hist += [P('Roteiro de fabricação', h), tabela(ops, [11, 33, 38, 76, 16])]
    if d.get('inspecao'):
        hist += [P('Inspeção', h), tabela([['Característica', 'Instrumento', 'Medido']]
                 + [[i.get('caracteristica'), i.get('instrumento'), ' '] for i in d['inspecao']], [80, 64, 30])]
    atencao = list(d.get('observacoes') or []) + list(an['avisos']) + ['PENDÊNCIA ACEITA: ' + b for b in an['bloqueios']]
    if an['bloqueios'] and an['ciente']:
        atencao.append(f'DECISÃO DE {an["aprovado_por"]}: {an["ciente"]}')
    if atencao:
        hist += [P('Pontos de atenção', h)] + [P('- ' + str(x)) for x in atencao]
    hist += [Spacer(1, 22), P('Responsável: ______________________________     Data: ____/____/________')]
    b = io.BytesIO()
    SimpleDocTemplate(b, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                      title=f'Ordem de Serviço {numero}').build(hist)
    return b.getvalue()


# ---------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(prog='mm', description='Comandos do MecMind 2.0')
    sp = ap.add_subparsers(dest='cmd', required=True, metavar='comando')

    def c(nome, fn, ajuda, *args):
        s = sp.add_parser(nome, help=ajuda, description=ajuda)
        for nomes, kw in args:
            s.add_argument(*nomes.split(), **kw)
        s.set_defaults(fn=fn)

    data = lambda s: date.fromisoformat(s)
    lista = lambda s: [float(x) for x in s.split(',')]
    card = ('card', dict(type=int))
    autor = ('--autor', dict(default='mecmind'))
    c('iniciar', cmd_iniciar, 'cria as tabelas e as listas do board (pode repetir)')
    c('board', cmd_board, 'mostra o board')
    c('novo-card', cmd_novo_card, 'cria o card e anexa o desenho',
      ('desenho', {}), ('--titulo', dict(required=True)), ('--quantidade', dict(type=int, required=True)),
      ('--cliente', {}), ('--codigo', {}), ('--revisao', {}), ('--prazo', dict(type=data, help='AAAA-MM-DD')),
      ('--repetir', dict(action='store_true', help='mesmo desenho, pedido novo')))
    c('card', cmd_card, 'mostra tudo de um card', card)
    c('mover', cmd_mover, 'move o card de lista', card, ('lista', {}), autor)
    c('comentar', cmd_comentar, 'comenta no card', card, ('texto', {}), autor)
    c('baixar', cmd_baixar, 'baixa um anexo para saida/', ('anexo', dict(type=int)))
    c('conferir', cmd_conferir, 'confere a análise sem gravar', ('arquivo', {}))
    c('salvar-analise', cmd_salvar, 'confere e grava a análise no card', card, ('arquivo', {}))
    c('aprovar', cmd_aprovar, 'registra a aprovação de uma PESSOA', card, ('--por', dict(required=True)), ('--ciente', {}))
    c('gerar-ordens', cmd_ordens, 'emite OC (se precisar comprar) e OS da análise aprovada', card)
    c('importar-estoque', cmd_estoque_importar, 'importa ou atualiza o estoque por CSV', ('arquivo', {}))
    c('dobra', cmd_dobra, 'calcula o desenvolvimento plano de chapa dobrada',
      ('--abas', dict(type=lista, required=True, help='ex.: 50,100,50')), ('--angulos', dict(type=lista, required=True)),
      ('--raio', dict(type=float, required=True)), ('--espessura', dict(type=float, required=True)),
      ('--k', dict(type=float, default=0.33)), ('--medidas', dict(choices=['externas', 'retas'], required=True)))
    a = ap.parse_args()
    try:
        a.fn(a)
    except Erro as e:
        print(f'ERRO: {e}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
