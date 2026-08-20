#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera a capa oficial de "Sabores do Brasil" a partir dos mesmos tokens
de cor usados no miolo (tools/tema.py). Nao e mapa literal: e uma
paisagem de horizontes, cada faixa na proporcao real de receitas
daquela regiao.

Saida: build/capa.png  (1600x2400, proporcao 2:3, padrao de ebook/KDP)

Uso:
    python3 tools/capa.py
"""
import os
import sys
import math
import random

from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tema import REGIOES  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTES = os.path.join(RAIZ, "fontes", "ttf")
BUILD = os.path.join(RAIZ, "build")

W, H = 1600, 2400
TINTA = "#16150F"
PAPEL = "#FCFBF8"

# --- paleta "capa premium": madeira escura + dourado editorial ---
MADEIRA_BASE = (43, 27, 18)
OURO = (201, 162, 75)
OURO_CLARO = (222, 190, 120)
CREME = (238, 229, 209)


def textura_madeira(w, h, seed=7):
    """Tabua de madeira escura gerada por procedimento: veios, tabuas e
    vinheta. Nao e foto -- e ilustracao, e assumida como tal."""
    rnd = random.Random(seed)
    img = Image.new("RGB", (w, h), MADEIRA_BASE)
    draw = ImageDraw.Draw(img, "RGBA")

    for i in range(280):
        y = rnd.uniform(-20, h + 20)
        amp = rnd.uniform(2, 18)
        freq = rnd.uniform(0.0018, 0.0055)
        fase = rnd.uniform(0, 6.28)
        sombra = rnd.randint(-38, 48)
        cor = tuple(max(0, min(255, c + sombra)) for c in MADEIRA_BASE)
        alfa = rnd.randint(28, 95)
        pts = []
        for x in range(0, w + 20, 16):
            yy = y + math.sin(x * freq + fase) * amp
            pts.append((x, yy))
        draw.line(pts, fill=cor + (alfa,), width=rnd.choice([1, 1, 2, 2]))

    n_tabuas = rnd.randint(3, 4)
    for p in range(1, n_tabuas):
        x = w * p / n_tabuas + rnd.uniform(-16, 16)
        draw.line([(x, 0), (x, h)], fill=(16, 9, 6, 130), width=4)
        draw.line([(x + 3, 0), (x + 3, h)], fill=(90, 60, 34, 40), width=1)

    vin = Image.new("L", (w, h), 0)
    vdraw = ImageDraw.Draw(vin)
    vdraw.ellipse([-w * 0.3, -h * 0.25, w * 1.3, h * 1.2], fill=255)
    vin = vin.filter(ImageFilter.GaussianBlur(int(w * 0.14)))
    escuro = Image.new("RGB", (w, h), (10, 6, 4))
    img = Image.composite(img, escuro, vin)
    return img


def _traco_organico(draw, pontos_raio, cor):
    for i in range(len(pontos_raio) - 1):
        x0, y0, r0 = pontos_raio[i]
        x1, y1, r1 = pontos_raio[i + 1]
        draw.line([(x0, y0), (x1, y1)], fill=cor, width=int(max(r0, r1)))
    for x, y, r in pontos_raio:
        draw.ellipse([x - r, y - r, x + r, y + r], fill=cor)


def pimenta(draw, cx, cy, comprimento, angulo, cor, largura=30, curva=0.32):
    """Pimenta estilizada: forma organica curva, nao fotografia."""
    ang = math.radians(angulo)
    n = 12
    pts = []
    for i in range(n + 1):
        t = i / n
        off = math.sin(t * math.pi * 0.9) * comprimento * curva
        x = cx + math.cos(ang) * comprimento * t - math.sin(ang) * off
        y = cy + math.sin(ang) * comprimento * t + math.cos(ang) * off
        r = max(largura / 2 * (1 - t ** 1.4), 2.5)
        pts.append((x, y, r))
    _traco_organico(draw, pts, cor)
    bx, by, br = pts[0]
    draw.ellipse([bx - br * 1.5, by - br * 1.5, bx + br * 1.5, by + br * 1.5],
                fill=(84, 66, 34))
    return pts


def folha(draw, cx, cy, comprimento, angulo, cor, largura=34):
    """Folha estilizada (coentro/salsa), forma geometrica simples."""
    ang = math.radians(angulo)
    perp = ang + math.pi / 2
    ponta = (cx + math.cos(ang) * comprimento, cy + math.sin(ang) * comprimento)
    meio = (cx + math.cos(ang) * comprimento * 0.55, cy + math.sin(ang) * comprimento * 0.55)
    p2 = (meio[0] + math.cos(perp) * largura / 2, meio[1] + math.sin(perp) * largura / 2)
    p4 = (meio[0] - math.cos(perp) * largura / 2, meio[1] - math.sin(perp) * largura / 2)
    draw.polygon([(cx, cy), p2, ponta, p4], fill=cor)


def ornamento_botanico(draw, cx, cy, escala=1.0):
    """O 'crest' botanico: pequeno arranjo de pimentas e folhas nas cores
    das 5 regioes. E o unico gesto ilustrado da capa -- tudo o resto e
    tipografia e textura, para nao competir com ele."""
    cores = {n: REGIOES[n]["cor"] for n in REGIOES}

    def hx(h):
        h = h.lstrip("#")
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

    folha(draw, cx - 90 * escala, cy + 10 * escala, 130 * escala, -100, hx(cores["Norte"]), 30 * escala)
    folha(draw, cx - 55 * escala, cy + 22 * escala, 118 * escala, -78, hx(cores["Norte"]), 26 * escala)
    folha(draw, cx + 70 * escala, cy + 14 * escala, 120 * escala, -18, hx(cores["Norte"]), 28 * escala)

    pimenta(draw, cx - 10 * escala, cy + 30 * escala, 150 * escala, -84, hx(cores["Nordeste"]), 34 * escala)
    pimenta(draw, cx + 40 * escala, cy + 34 * escala, 128 * escala, -48, hx(cores["Centro-Oeste"]), 30 * escala)
    pimenta(draw, cx - 60 * escala, cy + 36 * escala, 110 * escala, -132, hx(cores["Sul"]), 28 * escala)

# Distribuicao documentada no README do projeto. Se data/receitas.json
# tiver contagem real diferente, o build.py deve chamar gerar_capa()
# passando a contagem real.
DISTRIBUICAO_PADRAO = [
    ("Norte", 20), ("Nordeste", 25), ("Centro-Oeste", 15),
    ("Sudeste", 22), ("Sul", 18),
]

# Texto da contracapa. Editavel aqui -- nao invente promessa que o
# produto ainda nao cumpre (ex.: "fotografias" enquanto nao houver
# fotografia real). Ver MOSTRAR_BULLET_FOTOS abaixo.
BLURB = (
    "Cem receitas tradicionais das cinco regi\u00f5es do Brasil, "
    "organizadas com ficha t\u00e9cnica completa: tempo de preparo, "
    "rendimento e modo de fazer passo a passo. Do tacac\u00e1 paraense "
    "ao barreado paranaense, uma travessia pelo pa\u00eds em cem pratos."
)
BULLETS_BASE = [
    "Mais de 100 receitas tradicionais e regionais",
    "Ficha t\u00e9cnica completa em cada receita: tempo, rendimento e dificuldade",
    "Sistema editorial por regi\u00e3o, com identidade visual pr\u00f3pria",
    "Dispon\u00edvel em EPUB, PDF e vers\u00e3o web responsiva",
]
BULLET_FOTOS = "Fotografia profissional de cada prato pronto"
MOSTRAR_BULLET_FOTOS = False  # mude para True somente quando as 100 fotos reais existirem

IMPRINT = "EDI\u00c7\u00c3O INDEPENDENTE"
ISBN_PLACEHOLDER = "ISBN a solicitar \u00b7 c\u00f3digo ilustrativo, n\u00e3o funcional"
PRECO_PLACEHOLDER = "R$ --,--"


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def fonte(nome, tam):
    return ImageFont.truetype(os.path.join(FONTES, nome), tam)


def texto_rastreado(draw, xy, txt, font, fill, tracking=0, ancora_centro=None):
    """Desenha texto com letter-spacing manual (Pillow nao suporta nativo)."""
    larguras = [draw.textlength(c, font=font) for c in txt]
    largura_total = sum(larguras) + tracking * (len(txt) - 1)
    x, y = xy
    if ancora_centro is not None:
        x = ancora_centro - largura_total / 2
    for c, w in zip(txt, larguras):
        draw.text((x, y), c, font=font, fill=fill)
        x += w + tracking
    return largura_total


def quebrar_linhas(draw, texto, font, largura_max):
    palavras = texto.split()
    linhas, atual = [], ""
    for p in palavras:
        teste = (atual + " " + p).strip()
        if draw.textlength(teste, font=font) <= largura_max or not atual:
            atual = teste
        else:
            linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas


def _legenda_regioes(draw, cy, limites, cor_texto):
    fy = fonte("Archivo-SemiBold.ttf", 26)
    sigla = {"Norte": "N", "Nordeste": "NE", "Centro-Oeste": "CO",
             "Sudeste": "SE", "Sul": "S"}
    tot = 0
    for nome, _ in limites:
        tot += 14 + 10 + draw.textlength(sigla[nome], font=fy) + 34
    tot -= 34
    ex = (W - tot) / 2
    for nome, cor in limites:
        draw.ellipse([ex, cy + 6, ex + 14, cy + 20], fill=cor)
        ex += 24
        w = draw.textlength(sigla[nome], font=fy)
        draw.text((ex, cy), sigla[nome], font=fy, fill=cor_texto)
        ex += w + 34


def gerar_capa(distribuicao=None, destino=None):
    """Capa frontal: madeira escura, dourado editorial, um pequeno
    ornamento botanico ilustrado como unico gesto grafico. Nao tenta
    imitar fotografia -- e assumidamente ilustracao."""
    distribuicao = distribuicao or DISTRIBUICAO_PADRAO
    destino = destino or os.path.join(BUILD, "capa.png")
    limites = [(nome, hex_rgb(REGIOES[nome]["cor"])) for nome, _ in distribuicao]

    img = textura_madeira(W, H, seed=7)
    draw = ImageDraw.Draw(img)
    mx = 120

    # eyebrow + friso dourado
    f_selo = fonte("Archivo-SemiBold.ttf", 28)
    texto_rastreado(draw, (0, 72), "COLE\u00c7\u00c3O SABORES REGIONAIS", f_selo,
                    OURO, tracking=6, ancora_centro=W / 2)
    draw.line([(mx, 128), (W - mx, 128)], fill=OURO + (140,), width=2)

    # ornamento botanico
    ornamento_botanico(draw, W / 2, 560, escala=1.35)

    # titulo
    f_titulo = fonte("Archivo-ExtraBold.ttf", 148)
    cy = 900
    for linha in ["SABORES", "DO BRASIL"]:
        texto_rastreado(draw, (0, cy), linha, f_titulo, OURO_CLARO,
                        tracking=-2, ancora_centro=W / 2)
        cy += 158
    cy += 30

    draw.line([(mx, cy), (W - mx, cy)], fill=OURO + (160,), width=2)
    cy += 44

    f_sub = fonte("SourceSerif4-Italic.ttf", 60)
    sub = "100 Receitas Regionais"
    w = draw.textlength(sub, font=f_sub)
    draw.text(((W - w) / 2, cy), sub, font=f_sub, fill=CREME)
    cy += 108

    _legenda_regioes(draw, cy, limites, tuple(min(255, c + 30) for c in CREME))

    # ornamentos menores flanqueando
    y_orn2 = int(H * 0.635)
    ornamento_botanico(draw, W * 0.20, y_orn2, escala=0.62)
    ornamento_botanico(draw, W * 0.80, y_orn2, escala=0.62)

    # citacao central -- ocupa o meio da capa, que antes ficava vazio
    f_tag = fonte("SourceSerif4-Italic.ttf", 46)
    tag_linhas = ["Da Amaz\u00f4nia ao Pampa,", "um prato por vez."]
    cy2 = int(H * 0.735)
    draw.line([(W / 2 - 44, cy2 - 34), (W / 2 + 44, cy2 - 34)], fill=OURO + (170,), width=2)
    for linha in tag_linhas:
        w = draw.textlength(linha, font=f_tag)
        draw.text(((W - w) / 2, cy2), linha, font=f_tag, fill=CREME)
        cy2 += 62
    draw.line([(W / 2 - 44, cy2 + 20), (W / 2 + 44, cy2 + 20)], fill=OURO + (170,), width=2)

    # byline, assinatura de fechamento perto da base
    f_byline = fonte("Archivo-SemiBold.ttf", 32)
    texto_rastreado(draw, (0, H - 150), "UMA COLET\u00c2NEA EDITORIAL", f_byline,
                    OURO, tracking=5, ancora_centro=W / 2)

    os.makedirs(BUILD, exist_ok=True)
    img.save(destino, "PNG")
    return destino


def gerar_contracapa(distribuicao=None, destino=None,
                     mostrar_bullet_fotos=None):
    """Contracapa: mesma familia visual da frente, com o esqueleto
    editorial padrao (sinopse, lista, selo, ISBN). O conteudo e honesto
    com o estado real do produto -- ver MOSTRAR_BULLET_FOTOS no topo
    do arquivo."""
    distribuicao = distribuicao or DISTRIBUICAO_PADRAO
    destino = destino or os.path.join(BUILD, "contracapa.png")
    total = sum(n for _, n in distribuicao)
    if mostrar_bullet_fotos is None:
        mostrar_bullet_fotos = MOSTRAR_BULLET_FOTOS

    img = textura_madeira(W, H, seed=7)
    draw = ImageDraw.Draw(img)
    mx = 130
    largura_util = W - 2 * mx

    f_titulo = fonte("Archivo-ExtraBold.ttf", 66)
    f_corpo = fonte("SourceSerif4-Regular.ttf", 34)
    f_corpo_it = fonte("SourceSerif4-Italic.ttf", 34)
    f_heading = fonte("Archivo-SemiBold.ttf", 32)
    f_bullet = fonte("SourceSerif4-Regular.ttf", 32)
    f_rodape = fonte("Archivo-SemiBold.ttf", 24)
    f_rodape_it = fonte("SourceSerif4-Italic.ttf", 24)

    cy = 130
    for linha in ["SABORES", "DO BRASIL"]:
        texto_rastreado(draw, (0, cy), linha, f_titulo, OURO_CLARO,
                        tracking=1, ancora_centro=W / 2)
        cy += 76
    cy += 20
    draw.line([(mx, cy), (W - mx, cy)], fill=OURO + (140,), width=2)
    cy += 56

    # sinopse, centralizada, quebrada para caber na largura util
    for linha in quebrar_linhas(draw, BLURB, f_corpo, largura_util * 0.92):
        w = draw.textlength(linha, font=f_corpo)
        draw.text(((W - w) / 2, cy), linha, font=f_corpo, fill=CREME)
        cy += 50
    cy += 46

    # cabecalho "dentro deste livro"
    texto_rastreado(draw, (mx, cy), "DENTRO DESTE LIVRO", f_heading, OURO, tracking=3)
    cy += 58
    draw.line([(mx, cy), (mx + 90, cy)], fill=OURO + (200,), width=3)
    cy += 34

    bullets = list(BULLETS_BASE)
    if mostrar_bullet_fotos:
        bullets.insert(1, BULLET_FOTOS)
    for b in bullets:
        linhas = quebrar_linhas(draw, b, f_bullet, largura_util - 46)
        draw.ellipse([mx, cy + 12, mx + 10, cy + 22], fill=OURO)
        for j, linha in enumerate(linhas):
            draw.text((mx + 32, cy), linha, font=f_bullet, fill=CREME)
            cy += 42
        cy += 12

    # preenche o meio: ornamento + receitas por regiao (info real, nao decoracao)
    cy += 50
    ornamento_botanico(draw, W / 2, cy, escala=0.55)
    cy += 150

    texto_rastreado(draw, (mx, cy), "RECEITAS POR REGI\u00c3O", f_heading, OURO, tracking=3)
    cy += 50
    draw.line([(mx, cy), (mx + 90, cy)], fill=OURO + (200,), width=3)
    cy += 40

    f_regiao_nome = fonte("SourceSerif4-Regular.ttf", 32)
    f_regiao_num = fonte("Archivo-SemiBold.ttf", 32)
    total_receitas = sum(n for _, n in distribuicao)
    largura_barra_max = largura_util - 260
    for nome, n in distribuicao:
        cor = hex_rgb(REGIOES[nome]["cor"])
        draw.ellipse([mx, cy + 6, mx + 20, cy + 26], fill=cor)
        draw.text((mx + 34, cy), nome, font=f_regiao_nome, fill=CREME)
        barra_w = max(6, largura_barra_max * n / total_receitas)
        bx = mx + 260
        draw.rectangle([bx, cy + 10, bx + largura_barra_max, cy + 20], fill=(70, 52, 34))
        draw.rectangle([bx, cy + 10, bx + barra_w, cy + 20], fill=cor)
        num = "%d" % n
        w = draw.textlength(num, font=f_regiao_num)
        draw.text((W - mx - w, cy), num, font=f_regiao_num, fill=OURO_CLARO)
        cy += 54

    # rodape: selo editorial + isbn ilustrativo + preco
    base_y = H - 190
    draw.line([(mx, base_y), (W - mx, base_y)], fill=OURO + (120,), width=1)

    texto_rastreado(draw, (mx, base_y + 26), IMPRINT, f_rodape, OURO, tracking=3)
    texto_rastreado(draw, (mx, base_y + 58),
                    "%d RECEITAS \u00b7 5 REGI\u00d5ES DO BRASIL" % total,
                    f_rodape_it, (200, 188, 164), tracking=1)

    # codigo de barras ilustrativo -- explicitamente marcado como nao funcional
    rnd = random.Random(3)
    bx0, by0, bw, bh = W - mx - 240, base_y + 6, 240, 66
    draw.rectangle([bx0 - 14, by0 - 10, bx0 + bw + 14, by0 + bh + 48], fill=CREME)
    x = bx0
    while x < bx0 + bw:
        largura_barra = rnd.choice([2, 2, 3, 4, 6])
        if rnd.random() < 0.55:
            draw.rectangle([x, by0, x + largura_barra, by0 + bh], fill=(20, 16, 12))
        x += largura_barra + rnd.choice([1, 2])
    f_isbn = fonte("Archivo-SemiBold.ttf", 17)
    draw.text((bx0, by0 + bh + 6), "ISBN a solicitar", font=f_isbn, fill=(40, 32, 24))
    draw.text((bx0, by0 + bh + 24), "c\u00f3digo ilustrativo", font=f_isbn, fill=(40, 32, 24))
    w = draw.textlength(PRECO_PLACEHOLDER, font=f_rodape)
    draw.text((bx0 - 40 - w, by0 + bh / 2 - 14), PRECO_PLACEHOLDER, font=f_rodape, fill=OURO_CLARO)

    os.makedirs(BUILD, exist_ok=True)
    img.save(destino, "PNG")
    return destino


def gerar_capa_completa(distribuicao=None):
    """Gera capa.png/.jpg (frente) e contracapa.png/.jpg (verso).
    distribuicao: lista [(regiao, contagem), ...] com os dados REAIS do
    livro. Se omitido, usa a distribuicao documentada no README."""
    png = gerar_capa(distribuicao=distribuicao)
    jpg = os.path.join(BUILD, "capa.jpg")
    Image.open(png).convert("RGB").save(jpg, "JPEG", quality=92)

    verso_png = gerar_contracapa(distribuicao=distribuicao)
    verso_jpg = os.path.join(BUILD, "contracapa.jpg")
    Image.open(verso_png).convert("RGB").save(verso_jpg, "JPEG", quality=92)

    return {"png": png, "jpg": jpg, "verso_png": verso_png, "verso_jpg": verso_jpg}


if __name__ == "__main__":
    caminhos = gerar_capa_completa()
    print("Capa (frente):", os.path.relpath(caminhos["jpg"], RAIZ))
    print("Contracapa   :", os.path.relpath(caminhos["verso_jpg"], RAIZ))
