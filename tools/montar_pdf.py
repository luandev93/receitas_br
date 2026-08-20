# -*- coding: utf-8 -*-
"""Monta o PDF do livro usando SOMENTE a biblioteca padrão do Python (zlib).
Nenhuma dependência externa (sem ReportLab, sem Pillow)."""
import json, zlib

d = json.load(open("data/receitas.json", encoding="utf-8"))

MM = 72/25.4
PW, PH = 595.28, 841.89
CORES = {"Norte":(0.106,0.369,0.125), "Nordeste":(0.902,0.318,0.0),
         "Centro-Oeste":(0.718,0.110,0.110), "Sudeste":(0.051,0.278,0.631),
         "Sul":(0.290,0.078,0.549)}

class MiniPDF:
    def __init__(self):
        self.pages = []; self.cur = None
    def new_page(self):
        self.cur = []; self.pages.append(self.cur)
    def _emit(self, s): self.cur.append(s)
    def rect(self, x, y, w, h, rgb):
        r,g,b = rgb
        self._emit(f"{r:.3f} {g:.3f} {b:.3f} rg\n{x:.2f} {y:.2f} {w:.2f} {h:.2f} re\nf")
    def circle(self, cx, cy, rad, rgb):
        r,g,b = rgb; k = 0.5522847498*rad
        self._emit(f"{r:.3f} {g:.3f} {b:.3f} rg")
        self._emit(f"{cx+rad:.2f} {cy:.2f} m")
        self._emit(f"{cx+rad:.2f} {cy+k:.2f} {cx+k:.2f} {cy+rad:.2f} {cx:.2f} {cy+rad:.2f} c")
        self._emit(f"{cx-k:.2f} {cy+rad:.2f} {cx-rad:.2f} {cy+k:.2f} {cx-rad:.2f} {cy:.2f} c")
        self._emit(f"{cx-rad:.2f} {cy-k:.2f} {cx-k:.2f} {cy-rad:.2f} {cx:.2f} {cy-rad:.2f} c")
        self._emit(f"{cx+k:.2f} {cy-rad:.2f} {cx+rad:.2f} {cy-k:.2f} {cx+rad:.2f} {cy:.2f} c")
        self._emit("f")
    def text(self, x, y, s, size, font="F1", rgb=(0,0,0)):
        r,g,b = rgb
        data = s.encode("latin-1", "replace")
        data = data.replace(b"\\", b"\\\\").replace(b"(", b"\$").replace(b")", b"\$")
        self._emit(f"BT /{font} {size} Tf {r:.3f} {g:.3f} {b:.3f} rg {x:.2f} {y:.2f} Td ({data.decode('latin-1')}) Tj ET")

def tw(s, size, bold=False):
    f = 0.58 if bold else 0.55
    return sum(size*0.28 if ch == " " else size*f for ch in s)

def wrap(s, size, maxw, bold=False):
    lines = []; cur = ""
    for wd in s.split():
        t = (cur + " " + wd).strip()
        if tw(t, size, bold) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = wd
    if cur: lines.append(cur)
    return lines

pdf = MiniPDF()
usable = PW - 40*MM

for r in d:
    cor = CORES[r["regiao"]]
    suave = tuple(min(1, c+0.28) for c in cor)

    # ---- PÁGINA ESQUERDA (texto) ----
    pdf.new_page()
    y = PH - 18*MM
    pdf.text(20*MM, y, f"{r['regiao']}  |  {r['estado']}  |  {r['genero']}", 10, "F2", cor)
    tsize = 24
    while tw(r["nome"], tsize, True) > usable and tsize > 14: tsize -= 1
    y -= 14*MM
    pdf.text(20*MM, y, r["nome"], tsize, "F2", (0.13,0.13,0.13))
    y -= 10*MM
    pdf.text(20*MM, y, f"Tempo: {r['tempo_minutos']} min   |   Porcoes: {r['porcoes']}   |   Dificuldade: {r['dificuldade']}/3", 11, "F1", (0.25,0.25,0.25))
    y -= 8*MM
    pdf.text(20*MM, y, "INGREDIENTES", 13, "F2", cor); y -= 6*MM
    for ing in r["ingredientes"]:
        for ln in wrap("- " + ing, 11, usable):
            pdf.text(22*MM, y, ln, 11); y -= 5.5*MM
    y -= 3*MM
    pdf.text(20*MM, y, "MODO DE PREPARO", 13, "F2", cor); y -= 6*MM
    for i, p in enumerate(r["modo_preparo"], 1):
        for ln in wrap(f"{i}. {p}", 11, usable):
            pdf.text(22*MM, y, ln, 11); y -= 5.5*MM
    y -= 3*MM
    for ln in wrap("Dica do chef: " + r["dica_chef"], 10, usable):
        pdf.text(20*MM, y, ln, 10, "F3", (0.3,0.3,0.3)); y -= 5*MM
    pdf.text(20*MM, 12*MM, f"Sabores do Brasil - Receita {r['id']} - pag. {r['pagina']}", 7, "F1", (0.5,0.5,0.5))

    # ---- PÁGINA DIREITA (arte vetorial) ----
    pdf.new_page()
    px, py, pw, phh = 20*MM, 70*MM, 170*MM, 180*MM
    pdf.rect(px, py, pw, phh, cor)
    cx = px + pw/2; cy = py + phh*0.52
    R = min(pw, phh)*0.36
    pdf.circle(cx, cy, R, (1,1,1))
    pdf.circle(cx, cy, R*0.78, suave)
    pdf.circle(cx, cy, R*0.66, (1,1,1))
    ini = "".join(w[0] for w in r["nome"].split()[:3]).upper()
    isize = R*0.6
    while tw(ini, isize, True) > R*1.1 and isize > 20: isize -= 2
    pdf.text(cx - tw(ini, isize, True)/2, cy - isize*0.35, ini, isize, "F2", cor)
    ny = py - 12*MM
    nsize = 14
    while tw(r["nome"], nsize, True) > usable and nsize > 10: nsize -= 1
    pdf.text((PW - tw(r["nome"], nsize, True))/2, ny, r["nome"], nsize, "F2", (0.13,0.13,0.13))
    ny -= 7*MM
    hs = "Harmonizacao: " + r["harmonizacao"]
    hsize = 10
    while tw(hs, hsize) > usable and hsize > 7: hsize -= 1
    pdf.text((PW - tw(hs, hsize))/2, ny, hs, hsize, "F1", (0.3,0.3,0.3))
    pdf.text(PW - 20*MM, 12*MM, f"pag. {r['pagina']+1}", 7, "F1", (0.5,0.5,0.5))

# ---- montagem final do PDF ----
objs = [None, None]
def add(body): objs.append(body); return len(objs)
add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")
add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique /Encoding /WinAnsiEncoding >>")
page_ids = []
for ops in pdf.pages:
    raw = "\n".join(ops).encode("latin-1", "replace")
    comp = zlib.compress(raw)
    cid = add(b"<< /Length " + str(len(comp)).encode() + b" /Filter /FlateDecode >>\nstream\n" + comp + b"\nendstream")
    pid = add(b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Resources << /Font << /F1 3 0 R /F2 4 0 R /F3 5 0 R >> >> /Contents " + str(cid).encode() + b" 0 R >>")
    page_ids.append(pid)
kids = b" ".join(str(p).encode() + b" 0 R" for p in page_ids)
objs[1] = b"<< /Type /Pages /Kids [" + kids + b"] /Count " + str(len(page_ids)).encode() + b" >>"
objs[0] = b"<< /Type /Catalog /Pages 2 0 R >>"

out = bytearray(b"%PDF-1.4\n")
offs = []
for i, body in enumerate(objs, 1):
    offs.append(len(out))
    out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
xref = len(out)
out += f"xref\n0 {len(objs)+1}\n".encode()
out += b"0000000000 65535 f \n"
for o in offs: out += f"{o:010d} 00000 n \n".encode()
out += b"trailer\n<< /Size " + str(len(objs)+1).encode() + b" /Root 1 0 R >>\nstartxref\n" + str(xref).encode() + b"\n%%EOF"

import os
os.makedirs("docs", exist_ok=True)
with open("docs/sabores_do_brasil.pdf", "wb") as f: f.write(out)
print(f"✅ PDF gerado: docs/sabores_do_brasil.pdf ({len(d)} receitas, {len(d)*2} páginas)")
