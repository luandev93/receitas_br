#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Portao de qualidade. Reprova o build quando o LIVRO esta errado,
nao quando o script falha.

Regra que estava faltando no projeto antigo:
  uma receita sem fotografia real e um defeito BLOQUEANTE.

Uso:
    python3 tools/validar.py            # relatorio completo
    python3 tools/validar.py --loja     # so o que impede publicar
Saida: 0 aprovado, 1 reprovado.
"""
import argparse
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import carregar_receitas, carregar_bonus, carregar_imagens, resolver_imagem, IMG  # noqa: E402
from tema import REGIOES  # noqa: E402

BLOQUEANTE, GRAVE, AVISO = "BLOQUEANTE", "GRAVE", "AVISO"

# Palavras que precisam de acento. Se aparecerem sem, o pipeline comeu diacritico.
# Grafias SEM acento de palavras que obrigatoriamente levam acento.
# Se qualquer uma aparecer, o pipeline esta comendo diacritico.
SENTINELAS = ["acai", "pao", "paes", "feijao", "camarao", "limao", "coracao",
              "regiao", "regioes", "porcoes", "acucar", "oleo", "vatapa",
              "acaraje", "tacaca", "cafe", "pimentao", "pao de queijo",
              "sao", "nao", "voce", "agua", "cebola roxa e limao"]

MEDIDA = re.compile(
    r"\d|\ba\s?gosto\b|\bq\.?b\.?\b|\bpitada\b|\bfolhas?\b|\bramo\b|\bdente\b",
    re.IGNORECASE)


class Relatorio:
    def __init__(self):
        self.itens = []

    def add(self, sev, onde, msg):
        self.itens.append((sev, onde, msg))

    def contar(self, sev):
        return sum(1 for s, _, _ in self.itens if s == sev)


def sem_acento(txt):
    n = unicodedata.normalize("NFD", txt)
    return not any(unicodedata.combining(c) for c in n)


def validar():
    r = Relatorio()
    receitas = carregar_receitas()
    bonus = carregar_bonus()
    manifesto = carregar_imagens()

    if not receitas:
        r.add(BLOQUEANTE, "data", "Nenhuma receita carregada.")
        return r, receitas, receitas, bonus

    for b in bonus:
        b["_bonus"] = True
    todas = receitas + bonus

    vistos = {}
    texto_total = []

    for rec in todas:
        if rec.get("_bonus"):
            onde = "BONUS #%02d %s" % (rec["n"], rec["nome"] or "(sem nome)")
        else:
            onde = "#%03d %s" % (rec["n"], rec["nome"] or "(sem nome)")

        # --- requisito principal do cliente ---
        foto = resolver_imagem(rec, manifesto)
        if not foto:
            r.add(BLOQUEANTE, onde, "Sem fotografia real do prato pronto.")
        else:
            entrada = manifesto.get(rec["id"], {})
            if not entrada.get("licenca"):
                r.add(GRAVE, onde, "Imagem sem licenca declarada. Risco juridico na venda.")
            if not entrada.get("alt"):
                r.add(GRAVE, onde, "Imagem sem texto alternativo. Reprova em acessibilidade.")
            tam = os.path.getsize(os.path.join(IMG, foto["arquivo"]))
            if tam < 120_000:
                r.add(GRAVE, onde, "Imagem com %d KB. Provavel resolucao abaixo de 300 dpi."
                      % (tam // 1024))

        # --- integridade editorial ---
        if not rec["nome"]:
            r.add(BLOQUEANTE, onde, "Receita sem nome.")
        chave = rec["nome"].lower().strip()
        if chave in vistos:
            r.add(GRAVE, onde, "Nome duplicado com a receita #%03d." % vistos[chave])
        vistos[chave] = rec["n"]

        if rec["regiao"] not in REGIOES:
            r.add(GRAVE, onde, "Regiao '%s' fora das cinco oficiais." % rec["regiao"])
        if not re.fullmatch(r"[A-Z]{2}", rec["estado"] or ""):
            r.add(AVISO, onde, "Estado '%s' nao esta como sigla de duas letras." % rec["estado"])

        if len(rec["ingredientes"]) < 3:
            r.add(BLOQUEANTE, onde, "So %d ingrediente(s). Receita incompleta."
                  % len(rec["ingredientes"]))
        if len(rec["preparo"]) < 2:
            r.add(BLOQUEANTE, onde, "So %d passo(s) de preparo. Receita incompleta."
                  % len(rec["preparo"]))

        sem_medida = [i for i in rec["ingredientes"] if not MEDIDA.search(i)]
        if sem_medida:
            r.add(GRAVE, onde, "%d ingrediente(s) sem quantidade: %s"
                  % (len(sem_medida), "; ".join(sem_medida[:3])))

        if not rec["porcoes"]:
            r.add(GRAVE, onde, "Sem rendimento. Impossivel escalar a receita.")
        if not rec["tempo"]:
            r.add(AVISO, onde, "Sem tempo de preparo.")

        curtos = [p for p in rec["preparo"] if len(p) < 25]
        if curtos:
            r.add(AVISO, onde, "%d passo(s) curtos demais para serem executaveis." % len(curtos))

        texto_total.append(" ".join(
            [rec["nome"], rec["genero"], rec["dica"], rec["harmonizacao"]]
            + rec["ingredientes"] + rec["preparo"]))

    # --- encoding: o defeito que derrubou a versao antiga ---
    blob = " ".join(texto_total)
    achados = [p for p in SENTINELAS if re.search(r"\b%s\b" % re.escape(p), blob, re.IGNORECASE)]
    if achados:
        r.add(BLOQUEANTE, "encoding",
              "Palavras aparecem sem acento (%s). O pipeline esta removendo diacriticos."
              % ", ".join(achados[:6]))
    if sem_acento(blob) and len(blob) > 2000:
        r.add(BLOQUEANTE, "encoding", "Nenhum acento em todo o corpo de texto. UTF-8 quebrado.")

    # --- cobertura ---
    porreg = {}
    for rec in receitas:
        porreg[rec["regiao"]] = porreg.get(rec["regiao"], 0) + 1
    for reg in REGIOES:
        if porreg.get(reg, 0) == 0:
            r.add(GRAVE, "cobertura", "Regiao %s sem nenhuma receita." % reg)

    return r, todas, receitas, bonus


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--loja", action="store_true", help="mostrar apenas bloqueantes")
    ap.add_argument("--csv", action="store_true",
                    help="exporta TODOS os itens, sem corte, para build/relatorio_qualidade.csv")
    args = ap.parse_args()

    r, todas, receitas, bonus = validar()
    sevs = [BLOQUEANTE] if args.loja else [BLOQUEANTE, GRAVE, AVISO]

    if args.csv:
        import csv
        os.makedirs(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                  "build"), exist_ok=True)
        destino = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "build", "relatorio_qualidade.csv")
        with open(destino, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["severidade", "receita", "problema"])
            ordem = {BLOQUEANTE: 0, GRAVE: 1, AVISO: 2}
            for sev, onde, msg in sorted(r.itens, key=lambda x: (ordem[x[0]], x[1])):
                w.writerow([sev, onde, msg])
        print("build/relatorio_qualidade.csv gerado com %d linhas (sem corte)." % len(r.itens))

    for sev in sevs:
        itens = [i for i in r.itens if i[0] == sev]
        if not itens:
            continue
        print("\n%s  (%d)" % (sev, len(itens)))
        print("-" * 60)
        for _, onde, msg in itens[:60]:
            print("  %-34s %s" % (onde[:34], msg))
        if len(itens) > 60:
            print("  ... e mais %d." % (len(itens) - 60))

    b, g, a = r.contar(BLOQUEANTE), r.contar(GRAVE), r.contar(AVISO)
    print("\n" + "=" * 60)
    if bonus:
        print("%d receitas principais + %d de b\u00f4nus (%d total) | %d bloqueantes | %d graves | %d avisos"
              % (len(receitas), len(bonus), len(todas), b, g, a))
    else:
        print("%d receitas | %d bloqueantes | %d graves | %d avisos" % (len(receitas), b, g, a))
    if b:
        print("REPROVADO. O livro nao pode ser publicado nem vendido assim.")
        sys.exit(1)
    print("APROVADO para publicacao.")
    sys.exit(0)


if __name__ == "__main__":
    main()
