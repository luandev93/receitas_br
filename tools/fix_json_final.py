import json

with open('data/receitas.json', 'r', encoding='utf-8') as f:
    receitas = json.load(f)

print(f"Receitas carregadas: {len(receitas)}")

# Remover duplicatas por nome, mantendo a primeira ocorrência
seen = set()
unique = []
for r in receitas:
    if r['nome'] not in seen:
        seen.add(r['nome'])
        unique.append(r)
    else:
        print(f"Removendo duplicata: {r['nome']}")

if len(unique) > 100:
    print(f"Aviso: {len(unique)} receitas únicas. Truncando para 100.")
    unique = unique[:100]
elif len(unique) < 100:
    print(f"ERRO: Apenas {len(unique)} receitas únicas. Verifique o seed_master.py.")
    exit(1)

# Recalcular IDs e Páginas sequencialmente (19, 21, 23...)
for i, r in enumerate(unique):
    r['id'] = i + 1
    r['pagina'] = 19 + (i * 2)

with open('data/receitas.json', 'w', encoding='utf-8') as f:
    json.dump(unique, f, ensure_ascii=False, indent=2)

print(f"✅ data/receitas.json corrigido com {len(unique)} receitas.")
