# Sabores do Brasil - 100 Receitas Regionais

Livro editorial gerado 100% em Python puro (sem dependencias externas),
com 100 receitas tradicionais das 5 regioes do Brasil.

## Sobre o Projeto

Cada receita ocupa exatamente 1 par de paginas:
- Pagina esquerda (par): nome, regiao, estado, genero, tempo, porcoes,
  dificuldade, ingredientes, modo de preparo e dica do chef.
- Pagina direita (impar): imagem SVG editorial do prato + harmonizacao.

## Distribuicao das 100 Receitas

| Regiao | Qtd | Estados |
|--------|-----|---------|
| Norte | 20 | AM, PA, AC, RO, RR, AP, TO |
| Nordeste | 25 | BA, PE, CE, MA, PB, RN, AL, SE, PI |
| Centro-Oeste | 15 | GO, MT, MS, DF |
| Sudeste | 22 | MG, SP, RJ, ES |
| Sul | 18 | RS, SC, PR |

## Generos

Entradas/Petiscos - Sopas e Caldos - Pratos Principais - Acompanhamentos -
Massaes e Paes - Sobremesas - Bebidas - Lanches/Salgados - Conservas e Molhos

## Estrutura do Repositorio

receitas_br/
  data/receitas.json       <- banco das 100 receitas
  docs/sabores_do_brasil.pdf <- livro final em PDF
  docs/indice_genero.md
  docs/indice_regional.md
  img/receita_001.svg ... receita_100.svg
  tools/seed_master.py
  tools/validar.py
  tools/gerar_indices.py
  tools/gerar_imagens.py
  tools/montar_pdf.py
  tools/fix_missing.py

## Como Executar o Pipeline

Requisitos: Python 3.10+ (apenas biblioteca padrao).

git clone https://github.com/luandev93/receitas_br.git
cd receitas_br
python tools/seed_master.py
python tools/validar.py
python tools/gerar_indices.py
python tools/gerar_imagens.py
python tools/montar_pdf.py

O livro final fica em docs/sabores_do_brasil.pdf (222 paginas, A4).

## Especificacoes Tecnicas

- Formato: A4 (210x270mm), margens 20mm sup/inf, 18mm externa, 25mm lombada
- Fontes: Playfair Display (titulos), Lato (corpo), Montserrat (cabecalhos)
- Imagens: SVG gerado programaticamente
- PDF: operadores PDF nativos + zlib (sem bibliotecas externas)

Desenvolvido no Termux (Android)