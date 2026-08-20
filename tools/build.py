#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sabores do Brasil - pipeline de publicacao.

Um comando gera tres saidas a partir da mesma fonte:
  build/web/          site responsivo (venda direta, preview, Hotmart/Gumroad)
  build/livro.epub    EPUB 3 refluivel (KDP, Apple Books, Kobo, Google Play)
  build/impresso.html HTML paginado -> imprimir como PDF no navegador

Somente biblioteca padrao. Roda em Termux/Android.

Uso:
    python3 tools/build.py
    python3 tools/build.py --so epub
"""
import argparse
import html
import json
import os
import re
import shutil
import sys
import unicodedata
import uuid
import zipfile
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tema import CSS, CSS_IMPRESSAO, CSS_EPUB_EXTRA, REGIOES, cor_regiao  # noqa: E402
from substituicoes import indice_para_receitas  # noqa: E402
# gerar_capa_completa exige Pillow; importado sob demanda em main() para que
# --sem-capa continue funcionando em ambientes sem essa dependencia.

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(RAIZ, "data")
IMG = os.path.join(RAIZ, "img")
BUILD = os.path.join(RAIZ, "build")

TITULO = "Sabores do Brasil"
SUBTITULO = "100 Receitas Regionais"
AUTOR = "luandev93"
IDIOMA = "pt-BR"

# Aliases toleram o schema antigo do projeto sem exigir migracao manual.
ALIAS = {
    "nome": ("nome", "titulo", "receita", "nome_receita"),
    "regiao": ("regiao", "região", "region"),
    "estado": ("estado", "uf", "sigla"),
    "genero": ("genero", "gênero", "categoria", "tipo"),
    "tempo": ("tempo", "tempo_preparo", "tempo_total", "duracao"),
    "porcoes": ("porcoes", "porções", "rendimento", "servings", "rende"),
    "dificuldade": ("dificuldade", "nivel", "nível"),
    "ingredientes": ("ingredientes", "ingredients"),
    "preparo": ("preparo", "modo_preparo", "modo_de_preparo", "passos", "instrucoes", "steps"),
    "dica": ("dica", "dica_chef", "dica_do_chef", "nota", "chef_tip"),
    "harmonizacao": ("harmonizacao", "harmonização", "harmonizar", "bebida"),
    "imagem": ("imagem", "image", "foto", "img"),
}


# ------------------------------------------------------------------ utilidades

def e(txt):
    """Escapa para XHTML. Mantem os acentos como UTF-8 de verdade."""
    return html.escape(str(txt if txt is not None else ""), quote=True)


def slug(txt):
    txt = unicodedata.normalize("NFKD", str(txt))
    txt = "".join(c for c in txt if not unicodedata.combining(c))
    txt = re.sub(r"[^a-zA-Z0-9]+", "-", txt).strip("-").lower()
    return txt or "sem-nome"


def pega(d, campo, padrao=""):
    for chave in ALIAS[campo]:
        if chave in d and d[chave] not in (None, "", []):
            return d[chave]
    return padrao


def lista(valor):
    if isinstance(valor, list):
        return [str(x).strip() for x in valor if str(x).strip()]
    if isinstance(valor, str) and valor.strip():
        partes = re.split(r"\n+|(?<=[.;])\s{2,}", valor)
        return [p.strip() for p in partes if p.strip()]
    return []


# ------------------------------------------------------------------ carregamento

def carregar_receitas(caminho=None, prefixo_id="receita", campo_extra=None):
    """campo_extra: nome de um campo adicional (ex.: 'ocasiao') a copiar
    ao dict de saida sem passar pelo sistema de ALIAS, usado pelo bonus."""
    caminho = caminho or os.path.join(DATA, "receitas.json")
    nome_arquivo = os.path.relpath(caminho, RAIZ)
    if not os.path.exists(caminho):
        sys.exit("ERRO: %s nao encontrado." % nome_arquivo)
    with open(caminho, encoding="utf-8") as f:
        bruto = json.load(f)
    if isinstance(bruto, dict):
        bruto = bruto.get("receitas") or bruto.get("items") or list(bruto.values())

    receitas = []
    for i, r in enumerate(bruto, 1):
        nome = str(pega(r, "nome", "Receita %d" % i)).strip()
        regiao = str(pega(r, "regiao", "")).strip()
        rec = {
            "n": i,
            "id": "%s-%03d-%s" % (prefixo_id, i, slug(nome)),
            "nome": nome,
            "regiao": regiao,
            "estado": str(pega(r, "estado", "")).strip(),
            "genero": str(pega(r, "genero", "")).strip(),
            "tempo": str(pega(r, "tempo", "")).strip(),
            "porcoes": str(pega(r, "porcoes", "")).strip(),
            "dificuldade": str(pega(r, "dificuldade", "")).strip(),
            "ingredientes": lista(pega(r, "ingredientes", [])),
            "preparo": lista(pega(r, "preparo", [])),
            "dica": str(pega(r, "dica", "")).strip(),
            "harmonizacao": str(pega(r, "harmonizacao", "")).strip(),
            "imagem": str(pega(r, "imagem", "")).strip(),
        }
        if campo_extra:
            rec[campo_extra] = str(r.get(campo_extra, "")).strip()
        receitas.append(rec)
    return receitas


def carregar_bonus():
    caminho = os.path.join(DATA, "receitas_bonus.json")
    if not os.path.exists(caminho):
        return []
    return carregar_receitas(caminho, prefixo_id="bonus", campo_extra="ocasiao")


def carregar_imagens():
    caminho = os.path.join(DATA, "imagens.json")
    if not os.path.exists(caminho):
        return {}
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def resolver_imagem(rec, manifesto):
    """Devolve (arquivo, alt, credito) ou None se a foto ainda nao existe."""
    entrada = manifesto.get(rec["id"]) or manifesto.get(str(rec["n"])) or {}
    arquivo = entrada.get("arquivo") or rec["imagem"]
    if not arquivo:
        return None
    caminho = os.path.join(IMG, arquivo)
    if not os.path.exists(caminho):
        return None
    if os.path.splitext(arquivo)[1].lower() == ".svg":
        return None  # SVG programatico nao e foto. Trata como ausente.
    alt = entrada.get("alt") or "Prato %s servido." % rec["nome"]
    partes = [entrada.get("credito"), entrada.get("licenca")]
    credito = " · ".join(p for p in partes if p)
    return {"arquivo": arquivo, "alt": alt, "credito": credito}


# ------------------------------------------------------------------ renderizacao

def bloco_prato(rec, foto, prefixo_img="img/"):
    cor = cor_regiao(rec["regiao"])
    if foto:
        corpo = '<div class="prato"><img src="%s%s" alt="%s"/></div>' % (
            prefixo_img, e(foto["arquivo"]), e(foto["alt"]))
        if foto["credito"]:
            corpo += '<p class="credito">%s</p>' % e(foto["credito"])
        return corpo
    marca = " / ".join(x for x in (rec["regiao"], rec["estado"]) if x)
    return (
        '<div class="prato"><div class="prato-vazio">'
        '<p class="marca">%s</p>'
        '<p class="nome">%s</p>'
        '</div></div>'
        '<p class="credito">Fotografia em producao. Este espaco recebe a imagem final '
        'em 2480x1860 px, 300 dpi.</p>'
    ) % (e(marca) or "Brasil", e(rec["nome"]))


def bloco_receita(rec, foto, prefixo_img="img/"):
    p = ['<section class="receita" data-regiao="%s" id="%s">' % (e(rec["regiao"]), e(rec["id"]))]
    p.append(bloco_prato(rec, foto, prefixo_img))

    local = ", ".join(x for x in (rec["estado"], rec["regiao"]) if x)
    p.append('<p class="eyebrow">%03d &#183; %s</p>' % (rec["n"], e(local)))
    p.append('<h1 class="titulo">%s</h1>' % e(rec["nome"]))
    if rec["genero"]:
        p.append('<p class="subtitulo">%s</p>' % e(rec["genero"]))

    ficha = [("Tempo", rec["tempo"]), ("Rende", rec["porcoes"]),
             ("Dificuldade", rec["dificuldade"])]
    itens = "".join(
        '<li><span class="rotulo">%s</span><span class="valor">%s</span></li>' % (e(k), e(v))
        for k, v in ficha if v)
    if itens:
        p.append('<ul class="ficha">%s</ul>' % itens)

    if rec["ingredientes"]:
        p.append('<h2 class="secao">Ingredientes</h2><ul class="ingredientes">')
        p.extend("<li>%s</li>" % e(i) for i in rec["ingredientes"])
        p.append("</ul>")

    if rec["preparo"]:
        p.append('<h2 class="secao">Modo de preparo</h2><ol class="preparo">')
        p.extend("<li>%s</li>" % e(i) for i in rec["preparo"])
        p.append("</ol>")

    if rec["dica"]:
        p.append('<div class="nota"><span class="rotulo">Dica do chef</span><p>%s</p></div>'
                 % e(rec["dica"]))
    if rec["harmonizacao"]:
        p.append('<div class="nota"><span class="rotulo">Harmoniza com</span><p>%s</p></div>'
                 % e(rec["harmonizacao"]))

    p.append("</section>")
    return "\n".join(p)


def pagina(titulo, corpo, css_href, regiao="", extra_head=""):
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<!DOCTYPE html>\n'
        '<html xmlns="http://www.w3.org/1999/xhtml" '
        'xmlns:epub="http://www.idpf.org/2007/ops" lang="%s" xml:lang="%s">\n'
        '<head>\n<meta charset="utf-8"/>\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1"/>\n'
        '<title>%s</title>\n'
        '<link rel="stylesheet" href="%s"/>\n%s</head>\n'
        '<body data-regiao="%s">\n%s\n</body>\n</html>\n'
    ) % (IDIOMA, IDIOMA, e(titulo), css_href, extra_head, e(regiao), corpo)


def sumario_html(receitas, link, cabecalho=True):
    grupos = {}
    for r in receitas:
        grupos.setdefault(r["regiao"] or "Outras", []).append(r)
    ordem = sorted(grupos, key=lambda k: REGIOES.get(k, {}).get("ordem", 9))

    p = []
    if cabecalho:
        p.append('<header class="capa"><h1>%s</h1><p>%s</p></header>' % (e(TITULO), e(SUBTITULO)))
    p.append('<nav class="sumario" epub:type="toc" id="toc">')
    for reg in ordem:
        p.append('<div class="grupo-regiao" data-regiao="%s">' % e(reg))
        p.append("<h2>%s <span>(%d)</span></h2><ol>" % (e(reg), len(grupos[reg])))
        for r in grupos[reg]:
            p.append('<li><a href="%s"><span>%s</span><span class="uf">%s</span></a></li>'
                     % (link(r), e(r["nome"]), e(r["estado"])))
        p.append("</ol></div>")
    p.append("</nav>")
    return "\n".join(p)


ORDEM_OCASIOES = {
    "R\u00e9veillon": 1, "Carnaval": 2, "P\u00e1scoa": 3, "Dia das M\u00e3es": 4,
    "Dia dos Namorados": 5, "Festa Junina": 6, "Dia das Crian\u00e7as": 7, "Natal": 8,
}


def sumario_bonus_html(bonus, link, cabecalho=True):
    grupos = {}
    for r in bonus:
        grupos.setdefault(r.get("ocasiao") or "Outras", []).append(r)
    for g in grupos.values():
        g.sort(key=lambda r: r.get("ordem", 0) if isinstance(r.get("ordem"), int) else 0)
    ordem = sorted(grupos, key=lambda k: ORDEM_OCASIOES.get(k, 99))

    p = []
    if cabecalho:
        p.append('<header class="capa"><h1>B\u00f4nus</h1>'
                 '<p>Receitas para Datas Comemorativas</p></header>')
    p.append('<nav class="sumario" epub:type="toc" id="toc-bonus">')
    for oc in ordem:
        p.append('<div class="grupo-regiao" data-regiao="">')
        p.append("<h2>%s <span>(%d)</span></h2><ol>" % (e(oc), len(grupos[oc])))
        for r in grupos[oc]:
            p.append('<li><a href="%s"><span>%s</span></a></li>' % (link(r), e(r["nome"])))
        p.append("</ol></div>")
    p.append("</nav>")
    return "\n".join(p)


def bloco_indice_ingredientes(todas_as_receitas):
    itens = indice_para_receitas(todas_as_receitas)
    p = ['<section class="receita indice-ingredientes" id="indice-ingredientes">']
    p.append('<p class="eyebrow">Refer\u00eancia</p>')
    p.append('<h1 class="titulo">\u00cdndice de Ingredientes e Substitutos</h1>')
    p.append('<p class="subtitulo">Ordem alfab\u00e9tica \u00b7 propor\u00e7\u00e3o calculada quando aplic\u00e1vel</p>')
    p.append('<p class="credito">\u00c1gua n\u00e3o entra neste \u00edndice \u2014 \u00e9 o \u00fanico ingrediente do '
             'livro sem substituto ou variante relevante.</p>')
    letra_atual = None
    for item in itens:
        letra = unicodedata.normalize("NFKD", item["nome"][0]).encode("ascii", "ignore").decode().upper()
        if letra != letra_atual:
            p.append('<h2 class="secao">%s</h2>' % e(letra))
            letra_atual = letra
        p.append('<div class="ing-item">')
        p.append('<p class="ing-nome">%s</p>' % e(item["nome"]))
        for op in item["opcoes"]:
            p.append(
                '<div class="ing-sub"><span class="ing-sub-nome">%s</span>'
                '<span class="ing-sub-prop">%s</span><p class="ing-sub-nota">%s</p></div>'
                % (e(op["substituto"]), e(op["proporcao"]), e(op["nota"]))
            )
        p.append("</div>")
    p.append("</section>")
    return "\n".join(p)


# ------------------------------------------------------------------ saidas

def _pagina_receita_com_nav(rec, foto, anterior, proximo, link_sumario, prefixo_img="../img/"):
    corpo = bloco_receita(rec, foto, prefixo_img=prefixo_img)
    nav = ['<nav class="navrodape" data-regiao="%s">' % e(rec.get("regiao", ""))]
    nav.append('<a href="%s.html">&#8592; %s</a>' % (anterior["id"], e(anterior["nome"])) if anterior else "<span></span>")
    nav.append('<a href="%s">Sum\u00e1rio</a>' % link_sumario)
    nav.append('<a href="%s.html">%s &#8594;</a>' % (proximo["id"], e(proximo["nome"])) if proximo else "<span></span>")
    nav.append("</nav>")
    return pagina("%s | %s" % (rec["nome"], TITULO), corpo + "\n" + "\n".join(nav),
                  "../estilo.css", rec.get("regiao", ""))


def gerar_web(receitas, manifesto, capa_jpg=None, bonus=None):
    bonus = bonus or []
    dest = os.path.join(BUILD, "web")
    shutil.rmtree(dest, ignore_errors=True)
    os.makedirs(os.path.join(dest, "receitas"), exist_ok=True)
    os.makedirs(os.path.join(dest, "bonus"), exist_ok=True)

    with open(os.path.join(dest, "estilo.css"), "w", encoding="utf-8") as f:
        f.write(CSS)

    if os.path.isdir(IMG):
        shutil.copytree(IMG, os.path.join(dest, "img"),
                        ignore=shutil.ignore_patterns("*.svg"), dirs_exist_ok=True)

    for i, rec in enumerate(receitas):
        foto = resolver_imagem(rec, manifesto)
        anterior = receitas[i - 1] if i > 0 else None
        proximo = receitas[i + 1] if i < len(receitas) - 1 else None
        pg = _pagina_receita_com_nav(rec, foto, anterior, proximo, "../index.html")
        with open(os.path.join(dest, "receitas", rec["id"] + ".html"), "w", encoding="utf-8") as f:
            f.write(pg)

    for i, rec in enumerate(bonus):
        foto = resolver_imagem(rec, manifesto)
        anterior = bonus[i - 1] if i > 0 else None
        proximo = bonus[i + 1] if i < len(bonus) - 1 else None
        pg = _pagina_receita_com_nav(rec, foto, anterior, proximo, "../bonus.html")
        with open(os.path.join(dest, "bonus", rec["id"] + ".html"), "w", encoding="utf-8") as f:
            f.write(pg)

    if bonus:
        idx_bonus = sumario_bonus_html(bonus, lambda r: "%s.html" % r["id"])
        with open(os.path.join(dest, "bonus.html"), "w", encoding="utf-8") as f:
            f.write(pagina("B\u00f4nus: Datas Comemorativas | %s" % TITULO, idx_bonus, "estilo.css"))

    todas = receitas + bonus
    ing = bloco_indice_ingredientes(todas)
    with open(os.path.join(dest, "ingredientes.html"), "w", encoding="utf-8") as f:
        f.write(pagina("\u00cdndice de Ingredientes e Substitutos | %s" % TITULO, ing, "estilo.css"))

    capa_bloco = ""
    if capa_jpg and os.path.exists(capa_jpg):
        shutil.copy(capa_jpg, os.path.join(dest, "capa.jpg"))
        capa_bloco = (
            '<figure class="capa-hero"><img src="capa.jpg" '
            'alt="Capa: %s \u2014 %s"/></figure>'
            '<h1 class="sr-only">%s \u2014 %s</h1>'
        ) % (e(TITULO), e(SUBTITULO), e(TITULO), e(SUBTITULO))

    extras = ['<div class="grupo-regiao" data-regiao="">']
    extras.append('<h2>Extras</h2><ol>')
    if bonus:
        extras.append('<li><a href="bonus.html"><span>B\u00f4nus: Datas Comemorativas</span>'
                      '<span class="uf">%d</span></a></li>' % len(bonus))
    extras.append('<li><a href="ingredientes.html"><span>\u00cdndice de Ingredientes e Substitutos</span></a></li>')
    extras.append('</ol></div>')

    idx = (capa_bloco
          + sumario_html(receitas, lambda r: "receitas/%s.html" % r["id"], cabecalho=not capa_bloco)
          + "\n".join(extras))
    with open(os.path.join(dest, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina(TITULO, idx, "estilo.css"))
    return dest


def gerar_impresso(receitas, manifesto, capa_jpg=None, contracapa_jpg=None, bonus=None):
    bonus = bonus or []
    corpo = []
    if capa_jpg and os.path.exists(capa_jpg):
        rel = os.path.relpath(capa_jpg, BUILD)
        corpo.append('<div class="pagina-capa"><img src="%s" alt="Capa: %s \u2014 %s"/></div>'
                     % (e(rel), e(TITULO), e(SUBTITULO)))
    corpo.append(sumario_html(receitas, lambda r: "#" + r["id"], cabecalho=not capa_jpg))
    for rec in receitas:
        corpo.append(bloco_receita(rec, resolver_imagem(rec, manifesto), prefixo_img="../img/"))
    if bonus:
        corpo.append(sumario_bonus_html(bonus, lambda r: "#" + r["id"], cabecalho=True))
        for rec in bonus:
            corpo.append(bloco_receita(rec, resolver_imagem(rec, manifesto), prefixo_img="../img/"))
    corpo.append(bloco_indice_ingredientes(receitas + bonus))
    if contracapa_jpg and os.path.exists(contracapa_jpg):
        rel = os.path.relpath(contracapa_jpg, BUILD)
        corpo.append('<div class="pagina-capa"><img src="%s" alt="Contracapa: %s"/></div>'
                     % (e(rel), e(TITULO)))
    css = os.path.join(BUILD, "impresso.css")
    with open(css, "w", encoding="utf-8") as f:
        f.write(CSS + "\n" + CSS_IMPRESSAO)
    destino = os.path.join(BUILD, "impresso.html")
    with open(destino, "w", encoding="utf-8") as f:
        f.write(pagina(TITULO, "\n".join(corpo), "impresso.css"))
    return destino


def gerar_epub(receitas, manifesto, capa_jpg=None, bonus=None):
    bonus = bonus or []
    destino = os.path.join(BUILD, "livro.epub")
    livro_id = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "sabores-do-brasil"))
    agora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    docs, imagens = [], []
    for rec in receitas:
        foto = resolver_imagem(rec, manifesto)
        if foto and foto["arquivo"] not in imagens:
            imagens.append(foto["arquivo"])
        docs.append((rec, pagina(rec["nome"],
                                 bloco_receita(rec, foto, prefixo_img="img/"),
                                 "estilo.css", rec["regiao"])))

    docs_bonus = []
    for rec in bonus:
        foto = resolver_imagem(rec, manifesto)
        if foto and foto["arquivo"] not in imagens:
            imagens.append(foto["arquivo"])
        docs_bonus.append((rec, pagina(rec["nome"],
                                       bloco_receita(rec, foto, prefixo_img="img/"),
                                       "estilo.css", rec.get("regiao", ""))))

    tem_capa = bool(capa_jpg and os.path.exists(capa_jpg))
    nav = pagina("Sumario", sumario_html(receitas, lambda r: "%s.xhtml" % r["id"],
                                         cabecalho=not tem_capa), "estilo.css")

    capa_xhtml = None
    if tem_capa:
        capa_xhtml = pagina(
            "Capa",
            '<div class="pagina-capa"><img src="capa.jpg" alt="Capa: %s \u2014 %s"/></div>'
            % (e(TITULO), e(SUBTITULO)),
            "estilo.css",
        )

    bonus_nav_xhtml = None
    if docs_bonus:
        bonus_nav_xhtml = pagina(
            "B\u00f4nus: Datas Comemorativas",
            sumario_bonus_html(bonus, lambda r: "%s.xhtml" % r["id"], cabecalho=True),
            "estilo.css",
        )

    ing_xhtml = pagina("\u00cdndice de Ingredientes e Substitutos",
                       bloco_indice_ingredientes(receitas + bonus), "estilo.css")

    itens = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
             '<item id="css" href="estilo.css" media-type="text/css"/>',
             '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>']
    espinha = []
    pontos_navmap = []  # (titulo, href) na ordem de leitura, para o toc.ncx
    meta_capa = ""

    if tem_capa:
        itens.append('<item id="capa-img" href="capa.jpg" media-type="image/jpeg" '
                     'properties="cover-image"/>')
        itens.append('<item id="capa-pg" href="capa.xhtml" media-type="application/xhtml+xml"/>')
        espinha.append('<itemref idref="capa-pg"/>')
        meta_capa = '<meta name="cover" content="capa-img"/>\n'
    espinha.append('<itemref idref="nav"/>')
    pontos_navmap.append(("Sum\u00e1rio", "nav.xhtml"))

    for rec, _ in docs:
        iid = "x-" + rec["id"]
        itens.append('<item id="%s" href="%s.xhtml" media-type="application/xhtml+xml"/>'
                     % (iid, rec["id"]))
        espinha.append('<itemref idref="%s"/>' % iid)
        pontos_navmap.append((rec["nome"], "%s.xhtml" % rec["id"]))

    if docs_bonus:
        itens.append('<item id="bonus-nav" href="bonus-nav.xhtml" media-type="application/xhtml+xml"/>')
        espinha.append('<itemref idref="bonus-nav"/>')
        pontos_navmap.append(("B\u00f4nus: Datas Comemorativas", "bonus-nav.xhtml"))
        for rec, _ in docs_bonus:
            iid = "x-" + rec["id"]
            itens.append('<item id="%s" href="%s.xhtml" media-type="application/xhtml+xml"/>'
                         % (iid, rec["id"]))
            espinha.append('<itemref idref="%s"/>' % iid)
            pontos_navmap.append(("%s \u2014 %s" % (rec.get("ocasiao", ""), rec["nome"]),
                                  "%s.xhtml" % rec["id"]))

    itens.append('<item id="indice-ingredientes" href="ingredientes.xhtml" '
                 'media-type="application/xhtml+xml"/>')
    espinha.append('<itemref idref="indice-ingredientes"/>')
    pontos_navmap.append(("\u00cdndice de Ingredientes e Substitutos", "ingredientes.xhtml"))

    tipos = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
             ".webp": "image/webp", ".gif": "image/gif"}
    for k, arq in enumerate(imagens):
        mt = tipos.get(os.path.splitext(arq)[1].lower(), "image/jpeg")
        itens.append('<item id="i%d" href="img/%s" media-type="%s"/>' % (k, e(arq), mt))

    opf = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="pub-id">\n'
        '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
        '<dc:identifier id="pub-id">%s</dc:identifier>\n'
        '<dc:title>%s &#8212; %s</dc:title>\n'
        '<dc:creator>%s</dc:creator>\n'
        '<dc:language>%s</dc:language>\n'
        '<dc:publisher>%s</dc:publisher>\n'
        '<meta property="dcterms:modified">%s</meta>\n%s'
        '</metadata>\n<manifest>\n%s\n</manifest>\n'
        '<spine toc="ncx">\n%s\n</spine>\n</package>\n'
    ) % (livro_id, e(TITULO), e(SUBTITULO), e(AUTOR), IDIOMA, e(AUTOR), agora, meta_capa,
         "\n".join(itens), "\n".join(espinha))

    pontos = "\n".join(
        '<navPoint id="np%d" playOrder="%d"><navLabel><text>%s</text></navLabel>'
        '<content src="%s"/></navPoint>' % (k, k + 1, e(titulo), href)
        for k, (titulo, href) in enumerate(pontos_navmap))
    ncx = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">\n'
        '<head><meta name="dtb:uid" content="%s"/></head>\n'
        '<docTitle><text>%s</text></docTitle>\n<navMap>\n%s\n</navMap>\n</ncx>\n'
    ) % (livro_id, e(TITULO), pontos)

    container = ('<?xml version="1.0" encoding="utf-8"?>\n'
                 '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
                 '<rootfiles><rootfile full-path="OEBPS/content.opf" '
                 'media-type="application/oebps-package+xml"/></rootfiles></container>')

    os.makedirs(BUILD, exist_ok=True)
    with zipfile.ZipFile(destino, "w") as z:
        # mimetype precisa ser o primeiro arquivo e sem compressao.
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip",
                   compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", container, zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/content.opf", opf, zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/toc.ncx", ncx, zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", nav, zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/estilo.css", CSS + "\n" + CSS_EPUB_EXTRA, zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/ingredientes.xhtml", ing_xhtml, zipfile.ZIP_DEFLATED)
        if tem_capa:
            z.writestr("OEBPS/capa.xhtml", capa_xhtml, zipfile.ZIP_DEFLATED)
            z.write(capa_jpg, "OEBPS/capa.jpg")
        if bonus_nav_xhtml:
            z.writestr("OEBPS/bonus-nav.xhtml", bonus_nav_xhtml, zipfile.ZIP_DEFLATED)
        for rec, doc in docs:
            z.writestr("OEBPS/%s.xhtml" % rec["id"], doc, zipfile.ZIP_DEFLATED)
        for rec, doc in docs_bonus:
            z.writestr("OEBPS/%s.xhtml" % rec["id"], doc, zipfile.ZIP_DEFLATED)
        for arq in imagens:
            z.write(os.path.join(IMG, arq), "OEBPS/img/%s" % arq)
    return destino


# ------------------------------------------------------------------ main

def main():
    ap = argparse.ArgumentParser(description="Gera o livro em todos os formatos.")
    ap.add_argument("--so", choices=["web", "epub", "impresso"], help="gerar apenas um formato")
    ap.add_argument("--sem-capa", action="store_true", help="pula a geracao da capa")
    args = ap.parse_args()

    receitas = carregar_receitas()
    bonus = carregar_bonus()
    manifesto = carregar_imagens()
    com_foto = sum(1 for r in receitas if resolver_imagem(r, manifesto))
    bonus_com_foto = sum(1 for r in bonus if resolver_imagem(r, manifesto))

    os.makedirs(BUILD, exist_ok=True)

    capa_jpg = None
    contracapa_jpg = None
    if not args.sem_capa:
        try:
            from capa import gerar_capa_completa
        except ImportError:
            print("AVISO: Pillow nao instalado, pulando a capa.")
            print("       pip install Pillow --break-system-packages")
            print("       ou rode com --sem-capa para nao ver este aviso.\n")
        else:
            contagem = {}
            for r in receitas:
                if r["regiao"] in REGIOES:
                    contagem[r["regiao"]] = contagem.get(r["regiao"], 0) + 1
            distribuicao = sorted(contagem.items(), key=lambda kv: REGIOES[kv[0]]["ordem"])
            if distribuicao:
                capas = gerar_capa_completa(distribuicao=distribuicao)
                capa_jpg = capas["jpg"]
                contracapa_jpg = capas["verso_jpg"]

    feitos = []
    if args.so in (None, "web"):
        feitos.append(gerar_web(receitas, manifesto, capa_jpg, bonus))
    if args.so in (None, "epub"):
        feitos.append(gerar_epub(receitas, manifesto, capa_jpg, bonus))
    if args.so in (None, "impresso"):
        feitos.append(gerar_impresso(receitas, manifesto, capa_jpg, contracapa_jpg, bonus))

    print("Receitas principais: %d" % len(receitas))
    print("Com foto real: %d de %d (%d%%)"
          % (com_foto, len(receitas), round(100 * com_foto / max(len(receitas), 1))))
    if bonus:
        print("Receitas de b\u00f4nus (datas comemorativas): %d" % len(bonus))
        print("Com foto real (b\u00f4nus): %d de %d" % (bonus_com_foto, len(bonus)))
    idx_count = len(indice_para_receitas(receitas + bonus))
    print("\u00cdndice de ingredientes e substitutos: %d itens" % idx_count)
    if capa_jpg:
        print("Capa: build/capa.jpg")
    for f in feitos:
        print("  ->", os.path.relpath(f, RAIZ))
    total_receitas = len(receitas) + len(bonus)
    total_com_foto = com_foto + bonus_com_foto
    if total_com_foto < total_receitas:
        print("\nAVISO: %d receita(s) ainda sem fotografia. O livro nao esta pronto "
              "para venda enquanto esse numero nao for zero." % (total_receitas - total_com_foto))


if __name__ == "__main__":
    main()
