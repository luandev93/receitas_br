#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera a lista das fotos que faltam, pronta para mandar para um fotografo
ou para buscar em banco de imagens.

    python3 tools/fotos.py                 # resumo no terminal
    python3 tools/fotos.py --csv           # build/shotlist.csv
    python3 tools/fotos.py --esqueleto     # preenche data/imagens.json com as chaves
"""
import argparse
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import carregar_receitas, carregar_imagens, resolver_imagem, DATA, BUILD  # noqa: E402

SPEC = "2480x1860 px, 300 dpi, sRGB, JPEG q85, horizontal"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", action="store_true")
    ap.add_argument("--esqueleto", action="store_true")
    args = ap.parse_args()

    receitas = carregar_receitas()
    manifesto = carregar_imagens()
    faltam = [r for r in receitas if not resolver_imagem(r, manifesto)]

    if args.esqueleto:
        novo = {k: v for k, v in manifesto.items() if k.startswith("_")}
        for r in receitas:
            atual = manifesto.get(r["id"], {})
            novo[r["id"]] = {
                "arquivo": atual.get("arquivo", ""),
                "licenca": atual.get("licenca", ""),
                "credito": atual.get("credito", ""),
                "alt": atual.get("alt", "") or "Prato %s servido e pronto para comer." % r["nome"],
            }
        with open(os.path.join(DATA, "imagens.json"), "w", encoding="utf-8") as f:
            json.dump(novo, f, ensure_ascii=False, indent=2)
        print("data/imagens.json atualizado com %d entradas." % len(receitas))
        return

    if args.csv:
        os.makedirs(BUILD, exist_ok=True)
        caminho = os.path.join(BUILD, "shotlist.csv")
        with open(caminho, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id", "n", "prato", "estado", "regiao", "genero",
                        "termo_de_busca", "especificacao", "status"])
            for r in faltam:
                w.writerow([r["id"], r["n"], r["nome"], r["estado"], r["regiao"],
                            r["genero"], "%s prato tradicional %s Brasil"
                            % (r["nome"], r["estado"]), SPEC, "pendente"])
        print("build/shotlist.csv com %d fotos pendentes." % len(faltam))
        return

    print("Fotos pendentes: %d de %d\n" % (len(faltam), len(receitas)))
    for r in faltam[:25]:
        print("  %03d  %-32s %s/%s" % (r["n"], r["nome"][:32], r["estado"], r["regiao"]))
    if len(faltam) > 25:
        print("  ... e mais %d." % (len(faltam) - 25))
    print("\nEspecificacao de entrega: %s" % SPEC)
    print("Rode com --csv para gerar a planilha do fotografo.")


if __name__ == "__main__":
    main()
