import json
from datetime import date

from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.utils.http import content_disposition_header
from django.views.decorators.http import require_GET, require_http_methods, require_POST

import mm

from . import dados

# Só estes abrem no navegador; o resto é baixado, para um anexo nunca rodar como página.
ABRE_NO_NAVEGADOR = {'application/pdf', 'image/png', 'image/jpeg'}


@require_http_methods(['GET', 'POST'])
def quadro(request):
    erro = None
    if request.method == 'POST':
        p = request.POST
        arquivo = request.FILES.get('desenho')
        titulo = p.get('titulo', '').strip()
        try:
            if not arquivo or not titulo:
                raise mm.Erro('informe o título e o desenho')
            if arquivo.size > 25 * 1024 * 1024:
                raise mm.Erro('o desenho passa de 25 MB')
            dados.novo_card(titulo=titulo, quantidade=int(p.get('quantidade') or 0), nome_arquivo=arquivo.name,
                            conteudo=arquivo.read(), cliente=p.get('cliente') or None,
                            prazo=date.fromisoformat(p['prazo']) if p.get('prazo') else None,
                            repetir=bool(p.get('repetir')))
            return redirect('quadro')
        except (mm.Erro, ValueError) as e:
            erro = str(e)
    return render(request, 'quadro.html', {'listas': dados.quadro(), 'erro': erro})


@require_http_methods(['GET', 'POST'])
def card(request, cid):
    d = dados.detalhe(cid)
    if not d:
        raise Http404
    if request.method == 'POST':
        acao = request.POST.get('acao')
        texto = request.POST.get('texto', '').strip()
        autor = request.POST.get('autor', '').strip()
        if acao == 'comentar' and texto and autor:
            dados.comentar(cid, texto, autor)
        elif acao == 'arquivar':
            dados.arquivar(cid)
            return redirect('quadro')
        return redirect('card', cid)
    return render(request, 'card.html', d)


@require_GET
def anexo(request, aid):
    x = dados.anexo(aid)
    if not x:
        raise Http404
    r = HttpResponse(bytes(x['conteudo']), content_type=x['mime'])
    r['Content-Disposition'] = content_disposition_header(x['mime'] not in ABRE_NO_NAVEGADOR, x['nome'])
    return r


@require_POST
def mover(request):
    try:
        p = json.loads(request.body)
        cid, lista_id, indice = int(p['card_id']), int(p['lista_id']), int(p['indice'])
    except (ValueError, KeyError, TypeError):
        return JsonResponse({'erro': 'pedido inválido'}, status=400)
    if not dados.mover(cid, lista_id, indice):
        return JsonResponse({'erro': 'o card ou a lista não existe mais'}, status=404)
    return JsonResponse({'ok': True})
