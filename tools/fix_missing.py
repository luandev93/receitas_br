# -*- coding: utf-8 -*-
"""Adiciona a receita faltante (Cuca de Uva - RS) ao seed_master.py"""

with open('tools/seed_master.py', 'r', encoding='utf-8') as f:
    content = f.read()

new_recipe = '''("Cuca de Uva","RS","SB",70,10,1,
 "massa de trigo;uvas sem semente;farofa doce de manteiga e açúcar;canela",
 "Prepare a massa;Distribua as uvas;Cubra com farofa;Asse por 35 min",
 "Tradicional da colonização alemã","Café colonial ou chá"),
'''

# Insere antes do ] que fecha a lista R
target = ']\n\ndef build():'
if target in content:
    content = content.replace(target, new_recipe + target)
    with open('tools/seed_master.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("✅ Receita 'Cuca de Uva' (RS) adicionada com sucesso!")
else:
    print("⚠️  Padrão não encontrado. Verifique manualmente.")
