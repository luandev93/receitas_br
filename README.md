# Sabores do Brasil — 100 Receitas Regionais

Pipeline de publicação em Python puro. Uma fonte de dados, três saídas
prontas para venda.

## O que mudou em relação à versão anterior

| Antes | Agora | Por quê |
|---|---|---|
| SVG desenhado por script | Slot para fotografia real, com manifesto de licença | SVG programático não é foto. O requisito era foto. |
| PDF A4 de página dupla fixa | EPUB 3 refluível + site responsivo + PDF | Nenhuma loja de ebook aceita layout fixo espelhado. |
| Texto sem acentos | UTF-8 do começo ao fim, com teste automático | "pao de queijo" reprova um livro brasileiro. |
| Validação do script | Validação do livro | O antigo dizia ✅ com o produto errado. |
| Fontes declaradas, não embutidas | Stack de fontes com fallback real | Fonte não embutida vira Helvetica silenciosamente. |

## Instalar e rodar

O miolo do livro (web, EPUB, PDF) continua 100% biblioteca padrão. A
**capa** é a única exceção: ela é uma imagem raster de verdade, gerada
com [Pillow](https://pypi.org/project/pillow/). Isso é uma dependência
real e declarada — a alternativa seria fingir de novo, e foi exatamente
isso que quebrou a versão anterior deste projeto.

```bash
pkg install python -y                        # Termux, se ainda não tiver
pip install Pillow --break-system-packages

git clone https://github.com/luandev93/receitas_br.git
cd receitas_br
cp data/receitas.exemplo.json data/receitas.json   # ou use o seu JSON
python3 tools/build.py
```

Sem Pillow instalado, `tools/build.py --sem-capa` gera os três formatos
sem capa — útil para testar o miolo rapidamente.

Saídas em `build/`:

- `web/index.html` — site responsivo. Abra no navegador do celular.
- `livro.epub` — EPUB 3 refluível.
- `impresso.html` — abra no navegador e use Imprimir → Salvar como PDF.

## Comandos

```bash
python3 tools/build.py              # tudo
python3 tools/build.py --so epub    # só o EPUB
python3 tools/validar.py            # relatório de qualidade completo
python3 tools/validar.py --loja     # só o que impede publicar
python3 tools/fotos.py --csv        # planilha das fotos que faltam
python3 tools/fotos.py --esqueleto  # cria as chaves em data/imagens.json
```

`validar.py` sai com código 1 se houver qualquer defeito bloqueante.
Use isso no CI: build que reprova não vira release.

## Fotografia

O livro não fica pronto para venda enquanto `fotos.py` não reportar zero
pendências. Cada foto precisa de quatro coisas em `data/imagens.json`:

```json
"receita-001-tacaca": {
  "arquivo": "tacaca.jpg",
  "licenca": "Produção própria (c) 2026",
  "credito": "Nome do fotógrafo",
  "alt": "Cuia de tacacá com caldo de tucupi, jambu e camarões secos."
}
```

Especificação de entrega: **2480×1860 px, 300 dpi, sRGB, JPEG q85, horizontal.**

Sem `licenca` preenchida você não pode vender o livro. Sem `alt` ele
reprova na revisão de acessibilidade da Apple e do Google.

Enquanto a foto não existe, a página renderiza um painel na cor da região
com o nome do prato e a declaração de que a imagem está em produção. É um
estado honesto e desenhado, não um erro escondido.

## Onde publicar

| Plataforma | Arquivo | Observação |
|---|---|---|
| Amazon KDP | `livro.epub` | Aceita EPUB 3 direto desde 2021. |
| Apple Books | `livro.epub` | Exige `alt` em todas as imagens. |
| Kobo, Google Play | `livro.epub` | — |
| Hotmart, Gumroad | `impresso.html` → PDF | Venda direta, margem maior. |
| Site próprio | `build/web/` | Estático. Sobe em qualquer hospedagem. |

Antes de enviar para qualquer loja, rode o
[EPUBCheck](https://www.w3.org/publishing/epubcheck/) no `livro.epub`.

## Estrutura

```
data/receitas.json          fonte única de verdade
data/receitas.exemplo.json  5 receitas de referência, uma por região
data/imagens.json           manifesto de fotos: arquivo, licença, crédito, alt
img/                        fotografias
tools/tema.py               sistema visual (cores, tipografia, CSS)
tools/build.py              gera web, EPUB e HTML de impressão
tools/validar.py            portão de qualidade
tools/fotos.py              shot list das fotos pendentes
```

## Sistema visual

Modernismo gráfico brasileiro: planos de cor chapada, grotesca em caixa
alta para estrutura, serifa para leitura longa. A cor codifica a região,
não decora — Norte verde-igapó, Nordeste vermelho-urucum, Centro-Oeste
ocre-cerrado, Sudeste azul, Sul vinho. Suporta modo escuro e
`prefers-reduced-motion`.

## Licença

Código sob MIT. As receitas e as fotografias têm licenças próprias —
declare cada uma antes de comercializar.
