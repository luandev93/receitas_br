# -*- coding: utf-8 -*-
"""Gera imagens SVG editoriais usando somente Python puro (sem Pillow)."""
import json, os

d = json.load(open("data/receitas.json", encoding="utf-8"))
CORES = {"Norte":"#1b5e20","Nordeste":"#e65100","Centro-Oeste":"#b71c1c",
         "Sudeste":"#0d47a1","Sul":"#4a148c"}

def esc(s): return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

def mais_cor(hexc, delta):
    n = int(hexc[1:], 16)
    r = min(255, (n >> 16) + delta)
    g = min(255, ((n >> 8) & 255) + delta)
    b = min(255, (n & 255) + delta)
    return f"#{(r << 16 | g << 8 | b):06x}"

os.makedirs("img", exist_ok=True)
TPL = """<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1600" viewBox="0 0 1200 1600">
<rect width="1200" height="1600" fill="{cor}"/>
<circle cx="600" cy="660" r="540" fill="{clara}"/>
<circle cx="600" cy="660" r="420" fill="#fafafa"/>
<circle cx="600" cy="660" r="350" fill="{suave}"/>
<circle cx="600" cy="660" r="300" fill="#ffffff"/>
<text x="600" y="720" font-family="Arial" font-size="180" font-weight="bold" fill="{cor}" text-anchor="middle">{ini}</text>
<text x="600" y="1300" font-family="Georgia" font-size="64" font-weight="bold" fill="#ffffff" text-anchor="middle">{nome}</text>
<text x="600" y="1390" font-family="Arial" font-size="36" fill="#eeeeee" text-anchor="middle">{regiao}  •  {estado}</text>
<text x="600" y="1460" font-family="Arial" font-size="28" fill="#dddddd" text-anchor="middle">{genero}  •  Receita nº {id}</text>
</svg>"""

for r in d:
    cor = CORES[r["regiao"]]
    clara = mais_cor(cor, 35); suave = mais_cor(cor, 70)
    ini = "".join(w[0] for w in r["nome"].split()[:3]).upper()
    with open(f"img/receita_{r['id']:03d}.svg", "w", encoding="utf-8") as f:
        f.write(TPL.format(cor=cor, clara=clara, suave=suave, ini=esc(ini),
                           nome=esc(r["nome"]), regiao=r["regiao"], estado=r["estado"],
                           genero=esc(r["genero"]), id=r["id"]))
print(f"✅ {len(d)} imagens SVG geradas em img/")
