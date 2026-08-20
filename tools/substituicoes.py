#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Indice de ingredientes e substitutos.

Design: em vez de tentar "extrair" o nome do ingrediente de uma string
livre (fragil -- "2 cebolas grandes picadas" vira o que?), cada entrada
aqui carrega seus proprios padroes de reconhecimento (regex). Para
montar o indice de um livro, varremos todas as linhas de ingrediente
de todas as receitas e marcamos quais entradas tem pelo menos um
padrao encontrado. So entra no indice o que o livro realmente usa.

Cada opcao de substituto tem uma proporcao CALCULADA sempre que a
convers\u00e3o admite numero (ex.: manteiga -> \u00f3leo \u00e9 3/4 da quantidade,
nao "um pouco menos"). Quando a proporcao realmente depende do
paladar (uma pimenta por outra, por exemplo), isso fica explicito na
nota em vez de fingir uma casa decimal que nao existe.
"""
import re

# cada item: (nome_exibicao, [padroes_regex], [opcoes])
# opcoes: {"substituto": str, "proporcao": str, "nota": str}
_BASE = [
    ("A\u00e7afr\u00e3o-da-terra (c\u00farcuma)", [r"a\u00e7afr[aã]o"], [
        {"substituto": "Colorau (urucum em p\u00f3)", "proporcao": "1:1",
         "nota": "d\u00e1 a cor amarela/alaranjada; sabor mais neutro que o a\u00e7afr\u00e3o"},
        {"substituto": "P\u00f3 de curry suave", "proporcao": "metade da quantidade",
         "nota": "colore e aromatiza; use menos porque o curry \u00e9 mais intenso"},
    ]),
    ("A\u00e7\u00facar", [r"a\u00e7\u00facar"], [
        {"substituto": "A\u00e7\u00facar dem\u00e9rara", "proporcao": "1:1",
         "nota": "deixa sabor mais rústico e cor mais escura"},
        {"substituto": "Mel", "proporcao": "3/4 da quantidade de a\u00e7\u00facar, reduzindo 20 ml de l\u00edquido da receita por 100 g de mel usado",
         "nota": "o mel j\u00e1 traz \u00e1gua; compense reduzindo outro l\u00edquido"},
    ]),
    ("Alfavaca", [r"alfavaca"], [
        {"substituto": "Manjeric\u00e3o", "proporcao": "1:1",
         "nota": "aroma bem pr\u00f3ximo; \u00e9 a substitui\u00e7\u00e3o mais aceita no Par\u00e1 quando falta alfavaca"},
    ]),
    ("Alho", [r"\balho\b"], [
        {"substituto": "Alho em p\u00f3", "proporcao": "1 dente fresco = 1/8 colher de ch\u00e1",
         "nota": "sabor mais suave; adicione no fim do refogado"},
        {"substituto": "Alho amassado congelado em cubos", "proporcao": "1:1",
         "nota": "mant\u00e9m pot\u00eancia pr\u00f3xima do fresco"},
    ]),
    ("Arroz agulhinha", [r"arroz agulhinha"], [
        {"substituto": "Arroz branco tipo 1 comum", "proporcao": "1:1",
         "nota": "sem diferen\u00e7a pr\u00e1tica de cozimento"},
        {"substituto": "Arroz parboilizado", "proporcao": "1:1, aumentando 10% da \u00e1gua",
         "nota": "gr\u00e3o fica mais solto; aumente 2\u20133 minutos no cozimento"},
    ]),
    ("Azeite de oliva", [r"azeite(?!\s+de\s+dend)"], [
        {"substituto": "\u00d3leo de girassol ou canola", "proporcao": "1:1",
         "nota": "perde o sabor frut\u00e1vel do azeite, mas cumpre a fun\u00e7\u00e3o de gordura"},
    ]),
    ("Azeite de dend\u00ea", [r"azeite de dend\u00ea|dend\u00ea"], [
        {"substituto": "\u00d3leo de dend\u00ea claro + colorau", "proporcao": "1:1 + 1 colher de ch\u00e1 de colorau por 100 ml",
         "nota": "aproxima a cor; o sabor defumado do dend\u00ea n\u00e3o tem substituto real"},
        {"substituto": "\u00d3leo de girassol + colorau", "proporcao": "1:1 + 1 colher de ch\u00e1 de colorau por 100 ml",
         "nota": "vers\u00e3o sem o sabor caracter\u00edstico -- muda o prato, mas funciona em quem n\u00e3o pode consumir dend\u00ea"},
    ]),
    ("Azeitona verde", [r"azeitona"], [
        {"substituto": "Azeitona preta picada", "proporcao": "1:1", "nota": "sabor mais adocicado"},
    ]),
    ("Bacon", [r"\bbacon\b"], [
        {"substituto": "Panceta em cubos", "proporcao": "1:1", "nota": "menos defumada, mais suave"},
        {"substituto": "Lombo defumado em cubos", "proporcao": "1:1", "nota": "menos gordura; doure com um fio de \u00f3leo"},
    ]),
    ("Banana comum", [r"\bbananas? madura"], [
        {"substituto": "Banana-prata madura", "proporcao": "1:1", "nota": "a mais usada em receitas doces brasileiras"},
    ]),
    ("Banana-da-terra", [r"bananas?-da-terra"], [
        {"substituto": "Banana-nanica bem madura", "proporcao": "1:1 em peso",
         "nota": "fica mais mole ao fritar; reduza o tempo de fritura em cerca de 2 minutos"},
    ]),
    ("Bisteca su\u00edna", [r"bisteca"], [
        {"substituto": "Lombo su\u00edno fatiado (2 cm)", "proporcao": "1:1 em peso",
         "nota": "mais magro; reduza o tempo de fritura para n\u00e3o ressecar"},
    ]),
    ("Camar\u00e3o", [r"camar[aã]o"], [
        {"substituto": "Camar\u00e3o congelado (fresco) / camar\u00e3o seco importado (seco)", "proporcao": "1:1",
         "nota": "para a vers\u00e3o seca, sempre dessalgue de molho antes de usar"},
    ]),
    ("Canela em p\u00f3", [r"canela"], [
        {"substituto": "Canela em pau moída na hora", "proporcao": "1 colher de ch\u00e1 = 1 pau pequeno moído",
         "nota": "sabor mais fresco e intenso"},
    ]),
    ("Carne-seca / Charque / Carne de sol", [r"carne[- ]seca|carne de sol|charque"], [
        {"substituto": "Uma pela outra (carne-seca \u2194 charque \u2194 carne de sol)", "proporcao": "1:1 em peso",
         "nota": "s\u00e3o produtos irm\u00e3os; a carne de sol \u00e9 menos salgada e pede menos tempo de dessalga"},
        {"substituto": "Peito bovino fresco + 1 colher de sopa de sal por 500 g, curado 24 h na geladeira", "proporcao": "1:1 em peso",
         "nota": "vers\u00e3o caseira de emerg\u00eancia; n\u00e3o reproduz a textura fibrosa do produto curado por semanas"},
    ]),
    ("Castanha de caju", [r"castanha de caju"], [
        {"substituto": "Amendoim torrado sem pele", "proporcao": "1:1", "nota": "sabor mais rústico e adocicado"},
    ]),
    ("Cebola", [r"\bcebola"], [
        {"substituto": "Cebola roxa", "proporcao": "1:1", "nota": "sabor mais ac\u00fablico e adocicado ao refogar"},
        {"substituto": "Alho-por\u00f3 (parte branca)", "proporcao": "1:1 em peso", "nota": "sabor mais suave"},
    ]),
    ("Cebolinha", [r"cebolinha"], [
        {"substituto": "Parte verde da cebola comum, fatiada fina", "proporcao": "1:1", "nota": "sabor bem pr\u00f3ximo"},
    ]),
    ("Charque", [r"(?!x)"], []),  # placeholder nunca usado sozinho -- ver Carne-seca acima
    ("Cheiro-verde", [r"cheiro-verde"], [
        {"substituto": "Salsinha + cebolinha em partes iguais", "proporcao": "1:1 no total",
         "nota": "cheiro-verde \u00e9 exatamente essa combina\u00e7\u00e3o"},
    ]),
    ("Chic\u00f3ria-do-par\u00e1", [r"chic\u00f3ria"], [
        {"substituto": "Agri\u00e3o", "proporcao": "1:1 em volume",
         "nota": "sabor mais picante que a chic\u00f3ria; \u00e9 a substitui\u00e7\u00e3o mais comum fora do Par\u00e1"},
    ]),
    ("Coentro", [r"coentro"], [
        {"substituto": "Salsinha", "proporcao": "1:1",
         "nota": "perde a nota c\u00edtrica do coentro, mas resolve para quem n\u00e3o gosta do sabor"},
    ]),
    ("Cominho em p\u00f3", [r"cominho"], [
        {"substituto": "Cominho em gr\u00e3o torrado e mo\u00eddo na hora", "proporcao": "1:1",
         "nota": "aroma mais intenso; torre em fogo baixo por 1 minuto antes de moer"},
    ]),
    ("Costelinha de porco salgada", [r"costelinha"], [
        {"substituto": "Costelinha su\u00edna fresca + 1 colher de sopa de sal grosso por 500 g, curada 12 h", "proporcao": "1:1 em peso",
         "nota": "vers\u00e3o r\u00e1pida; sabor mais suave que a costelinha curada tradicional"},
    ]),
    ("Couve", [r"\bcouve\b"], [
        {"substituto": "Repolho fatiado fino", "proporcao": "1:1 em peso",
         "nota": "textura mais crocante; refogue por menos tempo"},
    ]),
    ("Farinha de mandioca", [r"farinha de mandioca"], [
        {"substituto": "Farofa pronta (sem tempero)", "proporcao": "1:1", "nota": "verifique se n\u00e3o tem sal ou tempero adicionado"},
    ]),
    ("Farinha de milho (biju)", [r"farinha de milho|farinha biju"], [
        {"substituto": "Fub\u00e1 mimoso", "proporcao": "1:1",
         "nota": "gr\u00e3o mais fino; o resultado fica menos crocante"},
    ]),
    ("Farinha de trigo", [r"farinha de trigo"], [
        {"substituto": "Farinha de trigo integral", "proporcao": "1:1",
         "nota": "resultado mais denso e com sabor mais rústico"},
    ]),
    ("Feij\u00e3o carioca", [r"feij\u00e3o carioca"], [
        {"substituto": "Feij\u00e3o rosinha", "proporcao": "1:1", "nota": "sabor e textura quase id\u00eanticos"},
    ]),
    ("Feij\u00e3o-de-corda", [r"feij\u00e3o-de-corda"], [
        {"substituto": "Feij\u00e3o-fradinho", "proporcao": "1:1",
         "nota": "s\u00e3o da mesma fam\u00edlia; o fradinho \u00e9 s\u00f3 uma variedade do feij\u00e3o-de-corda"},
    ]),
    ("Feij\u00e3o-fradinho", [r"feij\u00e3o-fradinho"], [
        {"substituto": "Feij\u00e3o-de-corda", "proporcao": "1:1", "nota": "mesma fam\u00edlia botânica"},
    ]),
    ("Fermento em p\u00f3", [r"fermento"], [
        {"substituto": "Bicarbonato de s\u00f3dio + cr\u00e9mor t\u00e1rtaro", "proporcao": "1 colher de ch\u00e1 de fermento = 1/4 colher de ch\u00e1 de bicarbonato + 1/2 colher de ch\u00e1 de cr\u00e9mor t\u00e1rtaro",
         "nota": "use imediatamente -- essa combina\u00e7\u00e3o perde o poder rápido"},
    ]),
    ("Folha de bananeira", [r"folha de bananeira|folhas grandes de bananeira"], [
        {"substituto": "Papel-manteiga + papel-alum\u00ednio por fora", "proporcao": "1:1 em \u00e1rea",
         "nota": "resolve a fun\u00e7\u00e3o de vedar o vapor; perde o aroma que a folha transfere ao peixe"},
    ]),
    ("Folha de louro", [r"louro"], [
        {"substituto": "Louro em p\u00f3", "proporcao": "1 folha = 1/4 colher de ch\u00e1",
         "nota": "adicione junto com os outros temperos secos"},
    ]),
    ("Folha de maniva", [r"maniva"], [
        {"substituto": "Sem substituto real", "proporcao": "\u2014",
         "nota": "a mani\u00e7oba depende da folha de mandioca especificamente processada e moída para consumo; n\u00e3o h\u00e1 equivalente fora dela"},
    ]),
    ("Frango", [r"\bfrango\b"], [
        {"substituto": "Frango comum de granja no lugar do caipira", "proporcao": "1:1 em peso",
         "nota": "cozinha mais r\u00e1pido -- reduza o tempo de cozimento em cerca de 20%"},
    ]),
    ("Fub\u00e1 mimoso", [r"fub\u00e1"], [
        {"substituto": "Farinha de milho flocada, processada rapidamente no liquidificador", "proporcao": "1:1",
         "nota": "textura final um pouco mais grossa"},
    ]),
    ("Goma de tapioca", [r"goma de tapioca"], [
        {"substituto": "Polvilho azedo hidratado em \u00e1gua na propor\u00e7\u00e3o 1:1 por peso, descansado 2 horas", "proporcao": "1:1",
         "nota": "\u00e9 basicamente a mesma prepara\u00e7\u00e3o caseira da goma pronta"},
    ]),
    ("Jambu", [r"jambu"], [
        {"substituto": "Agri\u00e3o (sem o efeito de formigamento)", "proporcao": "1:1 em volume",
         "nota": "resolve a textura e o sabor verde, mas n\u00e3o reproduz o formigamento caracter\u00edstico do jambu"},
    ]),
    ("Leite de coco", [r"leite de coco"], [
        {"substituto": "Creme de leite fresco + \u00e1gua", "proporcao": "200 ml de leite de coco = 100 ml de creme de leite + 100 ml de \u00e1gua",
         "nota": "perde o sabor de coco; funciona s\u00f3 como base cremosa"},
    ]),
    ("Leite integral", [r"leite integral"], [
        {"substituto": "Leite semidesnatado", "proporcao": "1:1", "nota": "resultado um pouco menos cremoso"},
    ]),
    ("Lim\u00e3o", [r"lim\u00e3o|lim\u00f5es|limoes|limao"], [
        {"substituto": "Vinagre branco", "proporcao": "suco de 1 lim\u00e3o = 1 colher de sopa de vinagre",
         "nota": "cumpre a fun\u00e7\u00e3o \u00e1cida; perde o aroma cítrico"},
    ]),
    ("Lingui\u00e7a calabresa", [r"lingui\u00e7a"], [
        {"substituto": "Lingui\u00e7a toscana", "proporcao": "1:1", "nota": "menos picante"},
    ]),
    ("Lombo de porco", [r"lombo"], [
        {"substituto": "Al\u00ea (pernil su\u00edno) em cubos", "proporcao": "1:1 em peso",
         "nota": "um pouco mais gordo; reduza o tempo de cozimento"},
    ]),
    ("Mandioca (raiz)", [r"\bmandioca descascada|\bmandioca\b(?! de| na)"], [
        {"substituto": "Batata-baroa (mandioquinha)", "proporcao": "1:1 em peso",
         "nota": "cozinha mais r\u00e1pido; sabor mais adocicado"},
    ]),
    ("Manteiga", [r"manteiga(?!\s+de\s+garrafa)"], [
        {"substituto": "\u00d3leo neutro", "proporcao": "3/4 da quantidade de manteiga",
         "nota": "perde o sabor amanteigado; funciona bem em receitas salgadas"},
        {"substituto": "Margarina", "proporcao": "1:1", "nota": "sabor mais neutro, menos aroma"},
    ]),
    ("Manteiga de garrafa", [r"manteiga de garrafa"], [
        {"substituto": "Manteiga clarificada (ghee)", "proporcao": "1:1",
         "nota": "processo muito parecido; a manteiga de garrafa \u00e9 a vers\u00e3o nordestina do ghee"},
    ]),
    ("Moranga", [r"moranga"], [
        {"substituto": "Ab\u00f3bora japonesa (kabotiá) grande", "proporcao": "1:1 em peso",
         "nota": "casca mais fina -- vigie o tempo de forno para n\u00e3o furar"},
    ]),
    ("Mussarela", [r"mussarela"], [
        {"substituto": "Queijo prato ralado", "proporcao": "1:1", "nota": "derrete de forma parecida"},
    ]),
    ("Ovo", [r"\bovos?\b|\bgemas?\b|\bclaras?\b"], [
        {"substituto": "Substituto comercial de ovo em p\u00f3", "proporcao": "conforme instru\u00e7\u00e3o do fabricante",
         "nota": "s\u00f3 recomendado em receitas assadas -- n\u00e3o funciona em fritura de ovo inteiro"},
    ]),
    ("Paio", [r"\bpaio\b"], [
        {"substituto": "Lingui\u00e7a portuguesa defumada", "proporcao": "1:1", "nota": "sabor bem pr\u00f3ximo"},
    ]),
    ("Patinho / cox\u00e3o mole", [r"patinho|cox\u00e3o mole"], [
        {"substituto": "Acém em cubos", "proporcao": "1:1 em peso",
         "nota": "tem mais gordura entremeada -- \u00f3timo para cozimento longo como o barreado"},
    ]),
    ("Pato", [r"\bpato\b"], [
        {"substituto": "Frango caipira inteiro", "proporcao": "1:1 em peso",
         "nota": "sabor mais suave; reduza o tempo de cozimento em cerca de 40 minutos"},
    ]),
    ("Peixe firme (garoupa/robalo)", [r"garoupa|robalo|peixe firme"], [
        {"substituto": "Cação em postas", "proporcao": "1:1 em peso", "nota": "textura firme parecida, sabor um pouco mais marcante"},
    ]),
    ("Pequi", [r"\bpequi"], [
        {"substituto": "Sem substituto real", "proporcao": "\u2014",
         "nota": "sabor e aroma únicos, sem equivalente -- se n\u00e3o encontrar, o prato muda de identidade"},
    ]),
    ("Pimenta-de-cheiro", [r"pimenta-de-cheiro"], [
        {"substituto": "Pimenta dedo-de-mo\u00e7a sem semente", "proporcao": "1:1",
         "nota": "mais picante -- retire bem as sementes para aproximar o n\u00edvel de ardor"},
    ]),
    ("Pimenta-do-reino", [r"pimenta-do-reino"], [
        {"substituto": "Pimenta-do-reino branca", "proporcao": "1:1",
         "nota": "sabor mais suave e sem os pontinhos pretos"},
    ]),
    ("Piment\u00e3o", [r"piment\u00e3o|piment\u00f5es|pimentoes"], [
        {"substituto": "Piment\u00e3o de outra cor (verde \u2194 amarelo \u2194 vermelho)", "proporcao": "1:1",
         "nota": "o verde \u00e9 mais amargo; o vermelho, mais adocicado"},
    ]),
    ("Polvilho azedo", [r"polvilho azedo"], [
        {"substituto": "Polvilho doce", "proporcao": "1:1",
         "nota": "resultado mais liso e macio, com menos casca crocante"},
    ]),
    ("Queijo coalho", [r"queijo coalho"], [
        {"substituto": "Queijo halloumi", "proporcao": "1:1", "nota": "mesma propriedade de n\u00e3o derreter ao grelhar"},
    ]),
    ("Queijo minas (curado/meia-cura)", [r"queijo minas"], [
        {"substituto": "Queijo parmes\u00e3o jovem ralado grosso", "proporcao": "1:1",
         "nota": "sabor mais salgado -- reduza o sal do restante da receita"},
    ]),
    ("Quiabo", [r"quiabo"], [
        {"substituto": "Vagem cortada em rodelas", "proporcao": "1:1 em peso",
         "nota": "sem a baba caracter\u00edstica do quiabo; textura mais crocante"},
    ]),
    ("Requeij\u00e3o cremoso", [r"requeij\u00e3o"], [
        {"substituto": "Cream cheese batido com 2 colheres de sopa de leite por 200 g", "proporcao": "1:1",
         "nota": "fica um pouco mais \u00e1cido que o requeij\u00e3o"},
    ]),
    ("Sal", [r"\bsal\b(?!sa)"], [
        {"substituto": "Sal light (metade sódio, metade potássio)", "proporcao": "1:1",
         "nota": "único caso real de substituição de sal -- para dieta com restrição de sódio; sabor levemente diferente"},
    ]),
    ("Tomate", [r"tomates?\b"], [
        {"substituto": "Tomate pelado em lata, escorrido", "proporcao": "1:1 em peso",
         "nota": "mais pr\u00e1tico fora da safra; escorra bem antes de usar"},
    ]),
    ("Tucupi", [r"tucupi"], [
        {"substituto": "Sem substituto real", "proporcao": "\u2014",
         "nota": "caldo extra\u00eddo e fervido da mandioca-brava, sabor e fun\u00e7\u00e3o \u00fanicos -- sem tucupi n\u00e3o h\u00e1 tacac\u00e1 nem pato no tucupi"},
    ]),
    ("Vinagre", [r"vinagre"], [
        {"substituto": "Suco de lim\u00e3o", "proporcao": "1:1", "nota": "leve nota c\u00edtrica a mais"},
    ]),

    # ---- lote 2: entradas que faltavam para o lote 2 e o bonus ----
    ("\u00d3leo (vegetal)", [r"\u00f3leo(?!\s+de\s+dend)"], [
        {"substituto": "\u00d3leo de canola ou girassol", "proporcao": "1:1",
         "nota": "praticamente intercambi\u00e1veis para refogar e fritar"},
    ]),
    ("Pimenta malagueta", [r"pimenta malagueta|pimentas malagueta"], [
        {"substituto": "Pimenta dedo-de-mo\u00e7a sem semente", "proporcao": "1:1",
         "nota": "bem menos ardida -- use o dobro se quiser aproximar o n\u00edvel de picância"},
    ]),
    ("Urucum (colorau)", [r"urucum|colorau"], [
        {"substituto": "P\u00e1prica doce + uma pitada de a\u00e7\u00fdcar", "proporcao": "1:1",
         "nota": "d\u00e1 cor parecida; o urucum tem sabor mais terroso que a p\u00e1prica"},
    ]),
    ("Ab\u00f3bora", [r"ab\u00f3bora"], [
        {"substituto": "Moranga ou ab\u00f3bora-japonesa (kabotiá)", "proporcao": "1:1 em peso",
         "nota": "todas cozinham e desmancham de forma parecida"},
    ]),
    ("Batata", [r"\bbatatas?\b"], [
        {"substituto": "Batata-doce", "proporcao": "1:1 em peso",
         "nota": "sabor mais adocicado; reduza o tempo de cozimento em cerca de 5 minutos"},
    ]),
    ("Mi\u00fadas de porco", [r"mi\u00fadas de porco|f\u00edgado, cora\u00e7\u00e3o"], [
        {"substituto": "Sem substituto direto", "proporcao": "\u2014",
         "nota": "o sarapatel \u00e9 definido pelas mi\u00fadas; trocar por carne comum descaracteriza o prato"},
    ]),
    ("Peixe de \u00e1gua doce (tambaqui, pacu, surubim, pirarucu)",
     [r"tambaqui|pacu\b|surubim|pirarucu"], [
        {"substituto": "Um pelo outro entre essas quatro esp\u00e9cies", "proporcao": "1:1 em peso",
         "nota": "todas t\u00eam carne firme; fora da Amaz\u00f4nia, cavala ou badejo tamb\u00e9m funcionam"},
    ]),
    ("Leite condensado", [r"leite condensado"], [
        {"substituto": "Leite condensado caseiro (leite + a\u00e7\u00facar reduzidos)", "proporcao": "1 lata (395 g) = 1 litro de leite fervido com 300 g de a\u00e7\u00facar at\u00e9 reduzir \u00e0 metade",
         "nota": "leva cerca de 40 minutos em fogo baixo, mexendo de vez em quando"},
    ]),
    ("Marreco", [r"\bmarreco\b"], [
        {"substituto": "Pato caipira ou peru pequeno", "proporcao": "1:1 em peso",
         "nota": "ajuste o tempo de forno pelo peso real da ave escolhida"},
    ]),
    ("Salsinha", [r"salsinha"], [
        {"substituto": "Coentro (se o sabor c\u00edtrico n\u00e3o incomodar)", "proporcao": "1:1",
         "nota": "troca o perfil de sabor -- use s\u00f3 se topar a diferen\u00e7a"},
    ]),
    ("P\u00e3o franc\u00eas", [r"p\u00e3o franc\u00eas|paes franceses"], [
        {"substituto": "Baguete fatiada", "proporcao": "1:1 em peso", "nota": "miolo um pouco mais denso"},
    ]),
    ("Tender su\u00edno", [r"\btender\b"], [
        {"substituto": "Pernil su\u00edno defumado", "proporcao": "1:1 em peso",
         "nota": "menos suculento que o tender; regue mais vezes com a calda durante o forno"},
    ]),
    ("Laranja", [r"laranjas?\b"], [
        {"substituto": "Tangerina", "proporcao": "1:1 em suco", "nota": "sabor mais doce e menos \u00e1cido"},
    ]),
    ("Bacalhau", [r"bacalhau"], [
        {"substituto": "Peixe branco salgado (saithe ou pescada salgada)", "proporcao": "1:1 em peso",
         "nota": "sabor mais suave; dessalgue do mesmo jeito"},
    ]),
    ("Cravo-da-\u00edndia", [r"cravo|cravos"], [
        {"substituto": "Canela em pau + uma pitada de noz-moscada", "proporcao": "2 cravos = 1 pitada de noz-moscada",
         "nota": "n\u00e3o reproduz o sabor exato, mas mant\u00e9m a nota quente e adocicada"},
    ]),
    ("Amendoim", [r"amendoim"], [
        {"substituto": "Castanha de caju picada", "proporcao": "1:1", "nota": "sabor mais suave e adocicado"},
    ]),
    ("Castanha-do-Par\u00e1", [r"castanha-do-par\u00e1"], [
        {"substituto": "Castanha de caju ou amêndoa", "proporcao": "1:1", "nota": "perde o sabor amanteigado caracter\u00edstico"},
    ]),
    ("Chocolate (p\u00f3 ou granulado)", [r"chocolate em p\u00f3|chocolate granulado"], [
        {"substituto": "Cacau em p\u00f3 100% + a\u00e7\u00facar", "proporcao": "1 colher de chocolate 50% = 1/2 colher de cacau 100% + 1/2 colher de a\u00e7\u00facar",
         "nota": "ajuste o a\u00e7\u00facar do restante da receita, o cacau puro \u00e9 mais amargo"},
    ]),
    ("Farinha de rosca", [r"farinha de rosca"], [
        {"substituto": "P\u00e3o amanhecido triturado", "proporcao": "1:1", "nota": "textura um pouco mais grossa"},
    ]),
    ("Queijo parmes\u00e3o", [r"parmes\u00e3o"], [
        {"substituto": "Queijo gr\u00e3o pad\u00e3o ralado", "proporcao": "1:1", "nota": "sabor mais suave e menos salgado"},
    ]),
    ("Rapadura", [r"rapadura"], [
        {"substituto": "A\u00e7\u00facar mascavo compactado", "proporcao": "1:1 em peso",
         "nota": "derrete mais r\u00e1pido que a rapadura em bloco"},
    ]),
    ("Caranguejo", [r"caranguejos?\b"], [
        {"substituto": "Siri", "proporcao": "1:1 em peso",
         "nota": "siri \u00e9 menor e mais f\u00e1cil de limpar; ajuste o tempo de cozimento para menos"},
    ]),
    ("Massa fresca para lasanha", [r"massa fresca para lasanha|discos de massa"], [
        {"substituto": "Massa de lasanha seca pr\u00e9-cozida", "proporcao": "1:1",
         "nota": "cozinhe 1 minuto a mais na \u00e1gua fervente antes de rechear"},
    ]),
    ("Coco ralado", [r"coco ralado"], [
        {"substituto": "Coco ralado desidratado hidratado em \u00e1gua morna", "proporcao": "100 g desidratado + 50 ml de \u00e1gua morna = 150 g fresco",
         "nota": "deixe hidratando por 10 minutos antes de usar"},
    ]),
    ("Damasco seco", [r"damasco"], [
        {"substituto": "Ameixa seca picada", "proporcao": "1:1", "nota": "sabor mais adocicado e menos ac\u00edtico"},
    ]),
    ("Uva-passa", [r"uva-passa"], [
        {"substituto": "Cranberry seco picado", "proporcao": "1:1", "nota": "mais \u00e1cido que a uva-passa"},
    ]),
    ("Vinho branco seco", [r"vinho branco"], [
        {"substituto": "Caldo de galinha + 1 colher de ch\u00e1 de vinagre por 100 ml", "proporcao": "1:1",
         "nota": "vers\u00e3o sem \u00e1lcool; perde a complexidade do vinho"},
    ]),
    ("Ma\u00e7\u00e3", [r"ma\u00e7[\u00e3a]s?\b"], [
        {"substituto": "Pera", "proporcao": "1:1 em peso", "nota": "textura parecida, sabor mais floral"},
    ]),
    ("Molho branco (bechamel)", [r"molho branco|bechamel"], [
        {"substituto": "Bechamel caseiro (manteiga + farinha + leite)", "proporcao": "30 g de manteiga + 30 g de farinha + 400 ml de leite substituem 200 ml de bechamel pronto",
         "nota": "derreta a manteiga, junte a farinha, cozinhe 1 minuto e adicione o leite aos poucos"},
    ]),
    ("Ostras", [r"ostras?\b"], [
        {"substituto": "Mexilh\u00f5es", "proporcao": "1:1 em peso", "nota": "sabor mais intenso; reduza o tempo de forno em 2 minutos"},
    ]),
    ("Banha", [r"\bbanha\b"], [
        {"substituto": "\u00d3leo neutro", "proporcao": "1:1", "nota": "perde o sabor suíno caracter\u00edstico"},
    ]),
    ("Mostarda", [r"mostarda"], [
        {"substituto": "Mel + uma pitada de vinagre", "proporcao": "1 colher de mostarda = 1 colher de mel + 1/2 colher de vinagre",
         "nota": "perde o picante da mostarda, mant\u00e9m o equil\u00edbrio doce-\u00e1cido"},
    ]),
    ("Presunto", [r"presunto"], [
        {"substituto": "Peito de peru fatiado", "proporcao": "1:1", "nota": "sabor mais suave e menos gorduroso"},
    ]),
    ("Siri", [r"\bsiri\b|siri desfiado"], [
        {"substituto": "Caranguejo desfiado", "proporcao": "1:1 em peso", "nota": "sabor um pouco mais forte"},
    ]),
    ("Sangue de porco", [r"sangue de porco"], [
        {"substituto": "Sem substituto real", "proporcao": "\u2014",
         "nota": "o sarapatel \u00e9 definido pelo sangue cozido; sem ele, o prato \u00e9 outra coisa (vira um guisado de mi\u00fadas comum)"},
    ]),
    ("Creme de leite fresco", [r"creme de leite fresco"], [
        {"substituto": "Creme de leite de caixinha (n\u00e3o o de lata)", "proporcao": "1:1",
         "nota": "bate com menos volume que o fresco; n\u00e3o use o de lata com soro, ele nao chantiliza"},
    ]),
    ("Milho (branco ou verde)", [r"milho branco|milho verde"], [
        {"substituto": "Milho verde congelado ou em lata, escorrido", "proporcao": "1:1 em peso",
         "nota": "pr\u00e1tico fora da safra; textura levemente mais macia"},
    ]),
    ("Pinh\u00e3o", [r"pinh\u00e3o"], [
        {"substituto": "Sem substituto real", "proporcao": "\u2014",
         "nota": "semente da araucária, sabor \u00fanico e sazonal (abril a julho) -- sem equivalente fora dessa \u00e9poca"},
    ]),
    ("Lentilha", [r"lentilha"], [
        {"substituto": "Gr\u00e3o-de-bico", "proporcao": "1:1 em peso",
         "nota": "textura mais firme; aumente o tempo de cozimento em cerca de 15 minutos"},
    ]),
    ("Feij\u00e3o preto", [r"feij\u00e3o preto"], [
        {"substituto": "Feij\u00e3o carioca", "proporcao": "1:1", "nota": "sabor mais suave, caldo menos escuro"},
    ]),
    ("Peru (ave)", [r"\bperu\b|peru de \d"], [
        {"substituto": "Frango caipira grande ou dois frangos m\u00e9dios", "proporcao": "1:1 em peso",
         "nota": "reduza o tempo de forno -- o frango cozinha bem mais r\u00e1pido que o peru"},
    ]),
    ("Mel", [r"\bmel\b"], [
        {"substituto": "A\u00e7\u00facar mascavo dissolvido em \u00e1gua quente", "proporcao": "150 g de mel = 150 g de a\u00e7\u00facar mascavo + 30 ml de \u00e1gua",
         "nota": "perde o aroma floral do mel, mant\u00e9m o poder de caramelizar"},
    ]),
    ("Maracuj\u00e1", [r"maracuj\u00e1"], [
        {"substituto": "Suco concentrado de maracuj\u00e1 industrializado", "proporcao": "1:1",
         "nota": "mais pr\u00e1tico fora da safra; coe do mesmo jeito se tiver sementes"},
    ]),
    ("Guariroba", [r"guariroba"], [
        {"substituto": "Palmito pupunha fatiado fino", "proporcao": "1:1 em peso",
         "nota": "perde o amargor caracter\u00edstico da guariroba -- prato fica mais suave"},
    ]),
    ("Carne bovina (cubos para guisado)", [r"carne bovina em cubos"], [
        {"substituto": "Acém ou m\u00fasculo em cubos", "proporcao": "1:1 em peso",
         "nota": "cortes de segunda com boa quantidade de colágeno, ideais para cozimento longo"},
    ]),
    ("P\u00e3o (para farofa/rechear)", [r"p\u00e3o amanhecido|farofa de p\u00e3o"], [
        {"substituto": "Torrada processada grosseiramente", "proporcao": "1:1 em peso",
         "nota": "funciona igual para dar liga a farofas e recheios"},
    ]),
]

# remove o placeholder tecnico "Charque" (a entrada real esta em Carne-seca)
SUBSTITUICOES = [x for x in _BASE if x[0] != "Charque / (?!x)" and x[1] != [r"(?!x)"]]


def indice_para_receitas(receitas):
    """Recebe a lista de receitas (dicts com 'ingredientes') e devolve
    apenas as entradas do indice que o livro de fato usa, em ordem
    alfabetica pelo nome de exibicao."""
    corpo = " \n ".join(
        ing for r in receitas for ing in r.get("ingredientes", [])
    ).lower()

    usados = []
    for nome, padroes, opcoes in SUBSTITUICOES:
        if any(re.search(p, corpo, re.IGNORECASE) for p in padroes):
            usados.append({"nome": nome, "opcoes": opcoes})
    usados.sort(key=lambda x: x["nome"])
    return usados


if __name__ == "__main__":
    import json
    import os
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(raiz, "data", "receitas.json"), encoding="utf-8") as f:
        receitas = json.load(f)
    idx = indice_para_receitas(receitas)
    print("Ingredientes no indice: %d de %d catalogados\n" % (len(idx), len(SUBSTITUICOES)))
    for item in idx:
        print("-", item["nome"], "(%d substituto(s))" % len(item["opcoes"]))
