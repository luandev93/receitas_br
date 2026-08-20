# -*- coding: utf-8 -*-
"""Tema visual do livro. Uma unica fonte de verdade para web, EPUB e impressao."""

# Cor por regiao. A cor codifica informacao (qual regiao), nao decora.
REGIOES = {
    "Norte":        {"cor": "#14594A", "clara": "#DCE9E4", "ordem": 1},
    "Nordeste":     {"cor": "#B8332A", "clara": "#F2DEDB", "ordem": 2},
    "Centro-Oeste": {"cor": "#A66A12", "clara": "#F0E5D2", "ordem": 3},
    "Sudeste":      {"cor": "#2E4485", "clara": "#DCE1EF", "ordem": 4},
    "Sul":          {"cor": "#6E2846", "clara": "#EEDDE5", "ordem": 5},
}
COR_PADRAO = {"cor": "#2A2A24", "clara": "#E8E8E2", "ordem": 9}


def cor_regiao(nome):
    return REGIOES.get(nome, COR_PADRAO)


def _vars_regiao():
    linhas = []
    for nome, d in REGIOES.items():
        slug = nome.lower().replace("-", "").replace(" ", "")
        linhas.append(
            '[data-regiao="%s"]{--regiao:%s;--regiao-clara:%s;}' % (nome, d["cor"], d["clara"])
        )
    return "\n".join(linhas)


CSS = """
/* ============================================================
   Sabores do Brasil - sistema visual
   Direcao: modernismo grafico brasileiro. Planos de cor chapada,
   grotesca condensada em caixa alta para estrutura, serifa para
   leitura longa. Sem textura, sem ornamento.
   ============================================================ */

:root{
  --papel:#FCFBF8;
  --tinta:#16150F;
  --tinta-fraca:#5D5B51;
  --linha:#D8D5CB;
  --regiao:#2A2A24;
  --regiao-clara:#E8E8E2;

  --display:"Archivo","Helvetica Neue",Helvetica,"Liberation Sans",Arial,sans-serif;
  --corpo:"Source Serif Pro",Georgia,"Liberation Serif","Times New Roman",serif;
  --dado:"Archivo","Helvetica Neue",Helvetica,Arial,sans-serif;

  --medida:34rem;
  --gap:1.5rem;
}

__VARS_REGIAO__

*{box-sizing:border-box;}

html{font-size:100%;-webkit-text-size-adjust:100%;}

body{
  margin:0;
  background:var(--papel);
  color:var(--tinta);
  font-family:var(--corpo);
  font-size:1.0625rem;
  line-height:1.62;
  text-rendering:optimizeLegibility;
}

/* ---------- estrutura de pagina ---------- */

.receita{
  max-width:var(--medida);
  margin:0 auto;
  padding:0 1.25rem 4rem;
}

/* ---------- prato: o slot de imagem ---------- */
/* Quando existe foto, ela preenche. Quando nao existe, o bloco de cor
   da regiao ocupa o lugar com dignidade e declara o estado. */

.prato{
  position:relative;
  margin:0 -1.25rem 1.75rem;
  background:var(--regiao);
  overflow:hidden;
}

.prato img{
  display:block;
  width:100%;
  height:auto;
  margin:0;
}

.prato-vazio{
  aspect-ratio:4/3;
  display:flex;
  flex-direction:column;
  justify-content:flex-end;
  padding:1.5rem 1.25rem;
  color:#fff;
  min-height:200px;
}

.prato-vazio .marca{
  font-family:var(--dado);
  font-size:.6875rem;
  font-weight:700;
  letter-spacing:.16em;
  text-transform:uppercase;
  opacity:.72;
  margin-bottom:.4rem;
}

.prato-vazio .nome{
  font-family:var(--display);
  font-weight:700;
  font-size:clamp(1.5rem,7vw,2.25rem);
  line-height:1.05;
  letter-spacing:-.015em;
  margin:0;
}

.credito{
  font-family:var(--dado);
  font-size:.6875rem;
  color:var(--tinta-fraca);
  line-height:1.4;
  margin:-1.25rem -1.25rem 1.75rem;
  padding:.5rem 1.25rem;
  border-bottom:1px solid var(--linha);
}

/* ---------- cabecalho da receita ---------- */

.eyebrow{
  font-family:var(--dado);
  font-size:.6875rem;
  font-weight:700;
  letter-spacing:.16em;
  text-transform:uppercase;
  color:var(--regiao);
  margin:0 0 .5rem;
}

h1.titulo{
  font-family:var(--display);
  font-weight:700;
  font-size:clamp(1.75rem,8vw,2.5rem);
  line-height:1.06;
  letter-spacing:-.02em;
  margin:0 0 .75rem;
}

.subtitulo{
  font-size:1.0625rem;
  color:var(--tinta-fraca);
  margin:0 0 1.5rem;
  font-style:italic;
}

/* ---------- ficha tecnica ---------- */

.ficha{
  display:flex;
  flex-wrap:wrap;
  gap:0;
  border-top:2px solid var(--regiao);
  border-bottom:1px solid var(--linha);
  margin:0 0 2rem;
  padding:.75rem 0;
  list-style:none;
}

.ficha li{
  flex:1 1 33%;
  min-width:6.5rem;
  padding:.35rem .5rem .35rem 0;
}

.ficha .rotulo{
  display:block;
  font-family:var(--dado);
  font-size:.625rem;
  font-weight:700;
  letter-spacing:.14em;
  text-transform:uppercase;
  color:var(--tinta-fraca);
}

.ficha .valor{
  display:block;
  font-family:var(--dado);
  font-size:.9375rem;
  font-weight:600;
}

/* ---------- secoes ---------- */

h2.secao{
  font-family:var(--dado);
  font-size:.75rem;
  font-weight:700;
  letter-spacing:.18em;
  text-transform:uppercase;
  color:var(--regiao);
  margin:2.25rem 0 .875rem;
  padding-bottom:.4rem;
  border-bottom:1px solid var(--linha);
}

ul.ingredientes{
  list-style:none;
  padding:0;
  margin:0;
}

ul.ingredientes li{
  padding:.4rem 0 .4rem 1.1rem;
  border-bottom:1px solid var(--linha);
  position:relative;
}

ul.ingredientes li:before{
  content:"";
  position:absolute;
  left:0;
  top:1.05em;
  width:.4rem;
  height:.4rem;
  background:var(--regiao);
}

ol.preparo{
  counter-reset:passo;
  list-style:none;
  padding:0;
  margin:0;
}

ol.preparo li{
  counter-increment:passo;
  position:relative;
  padding:0 0 1rem 2.4rem;
  min-height:1.75rem;
}

ol.preparo li:before{
  content:counter(passo);
  position:absolute;
  left:0;
  top:.12em;
  width:1.65rem;
  height:1.65rem;
  background:var(--regiao);
  color:#fff;
  font-family:var(--dado);
  font-size:.8125rem;
  font-weight:700;
  display:flex;
  align-items:center;
  justify-content:center;
}

.nota{
  background:var(--regiao-clara);
  border-left:4px solid var(--regiao);
  padding:1rem 1.1rem;
  margin:2rem 0 0;
}

.nota .rotulo{
  display:block;
  font-family:var(--dado);
  font-size:.625rem;
  font-weight:700;
  letter-spacing:.14em;
  text-transform:uppercase;
  color:var(--regiao);
  margin-bottom:.35rem;
}

.nota p{margin:0;}

/* ---------- indice ---------- */

.capa{
  background:var(--tinta);
  color:var(--papel);
  padding:3.5rem 1.25rem 3rem;
  margin-bottom:2rem;
}

.capa h1{
  font-family:var(--display);
  font-weight:700;
  font-size:clamp(2.25rem,11vw,4rem);
  line-height:.98;
  letter-spacing:-.03em;
  margin:0 0 .75rem;
}

.capa p{
  font-family:var(--dado);
  font-size:.8125rem;
  letter-spacing:.14em;
  text-transform:uppercase;
  opacity:.7;
  margin:0;
}

.sumario{max-width:var(--medida);margin:0 auto;padding:0 1.25rem 4rem;}

.grupo-regiao{margin-bottom:2.5rem;}

.grupo-regiao h2{
  font-family:var(--dado);
  font-size:.75rem;
  font-weight:700;
  letter-spacing:.18em;
  text-transform:uppercase;
  color:var(--regiao);
  border-bottom:2px solid var(--regiao);
  padding-bottom:.4rem;
  margin:0 0 .5rem;
}

.grupo-regiao ol{list-style:none;padding:0;margin:0;}

.grupo-regiao li{border-bottom:1px solid var(--linha);}

.grupo-regiao a{
  display:flex;
  justify-content:space-between;
  gap:1rem;
  padding:.65rem 0;
  color:var(--tinta);
  text-decoration:none;
}

.grupo-regiao a:hover,.grupo-regiao a:focus{color:var(--regiao);}

.grupo-regiao .uf{
  font-family:var(--dado);
  font-size:.6875rem;
  font-weight:700;
  letter-spacing:.1em;
  color:var(--tinta-fraca);
  flex:0 0 auto;
  padding-top:.25em;
}

.navrodape{
  max-width:var(--medida);
  margin:0 auto;
  padding:1.5rem 1.25rem 3rem;
  border-top:1px solid var(--linha);
  display:flex;
  justify-content:space-between;
  font-family:var(--dado);
  font-size:.8125rem;
}

.navrodape a{color:var(--regiao);text-decoration:none;font-weight:600;}

a:focus-visible{outline:3px solid var(--regiao);outline-offset:2px;}

.sr-only{
  position:absolute;width:1px;height:1px;padding:0;margin:-1px;
  overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0;
}

.capa-hero{margin:0 0 0;background:#16150F;}
.capa-hero img{display:block;width:100%;height:auto;}

/* ---------- indice de ingredientes e substitutos ---------- */

.indice-ingredientes h2.secao{
  margin-top:2rem;
  color:var(--tinta-fraca);
  border-bottom-color:var(--linha);
}

.ing-item{
  padding:1.1rem 0;
  border-bottom:1px solid var(--linha);
}

.ing-nome{
  font-family:var(--display);
  font-weight:700;
  font-size:1.125rem;
  margin:0 0 .6rem;
}

.ing-sub{
  padding:.5rem 0 .5rem .9rem;
  border-left:3px solid var(--regiao-clara);
  margin-bottom:.5rem;
}

.ing-sub-nome{
  font-family:var(--dado);
  font-weight:700;
  font-size:.9375rem;
  margin-right:.5rem;
}

.ing-sub-prop{
  font-family:var(--dado);
  font-size:.75rem;
  font-weight:600;
  color:var(--regiao);
  background:var(--regiao-clara);
  padding:.1rem .5rem;
  border-radius:1rem;
  white-space:nowrap;
}

.ing-sub-nota{
  margin:.3rem 0 0;
  font-size:.9375rem;
  color:var(--tinta-fraca);
  font-style:italic;
}

@media (min-width:44rem){
  body{font-size:1.125rem;}
  .receita,.sumario,.navrodape{padding-left:2rem;padding-right:2rem;}
  .prato{margin-left:-2rem;margin-right:-2rem;}
  .credito{margin-left:-2rem;margin-right:-2rem;padding-left:2rem;padding-right:2rem;}
}

@media (prefers-color-scheme:dark){
  :root{--papel:#141410;--tinta:#EDEBE3;--tinta-fraca:#9A978C;--linha:#302E27;}
  .capa{background:#000;}
}

@media (prefers-reduced-motion:reduce){
  *{animation:none !important;transition:none !important;}
}
""".replace("__VARS_REGIAO__", _vars_regiao())


# Sobrescritas apenas para o PDF impresso.
CSS_IMPRESSAO = """
@page{size:A4;margin:18mm 16mm 20mm;}
@page:left{margin-left:16mm;margin-right:22mm;}
@page:right{margin-left:22mm;margin-right:16mm;}
body{font-size:10.5pt;background:#fff;}
.receita{max-width:none;padding:0;break-before:page;}
.receita:first-of-type{break-before:avoid;}
.prato{margin:0 0 8mm;}
.credito{margin:-6mm 0 6mm;padding:2mm 0;}
h2.secao,ol.preparo li,ul.ingredientes li,.nota{break-inside:avoid;}
h2.secao{break-after:avoid;}
.navrodape{display:none;}
@media print{.navrodape{display:none;}}
.pagina-capa{margin:0;break-after:page;}
.pagina-capa img{display:block;width:100%;height:auto;}
"""

# O EPUB nao aceita aspect-ratio nem flex em todos os leitores antigos.
CSS_EPUB_EXTRA = """
.prato-vazio{display:block;padding-top:5rem;}
.ficha{display:block;}
.ficha li{display:inline-block;width:32%;vertical-align:top;}
ol.preparo li:before{display:block;line-height:1.65rem;text-align:center;}
.grupo-regiao a{display:block;}
.grupo-regiao .uf{display:inline;margin-right:.5rem;}
"""
