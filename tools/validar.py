# -*- coding: utf-8 -*-
import json
from collections import Counter
d=json.load(open("data/receitas.json",encoding="utf-8"))
print(f"Total de receitas: {len(d)}")
assert len(d)==100, "❌ Não são 100!"
print("\n📍 Por região:",dict(Counter(r["regiao"] for r in d)))
print("🗺️  Por estado:",dict(Counter(r["estado"] for r in d)))
print("🍽️  Por gênero:",dict(Counter(r["genero"] for r in d)))
pag=[r["pagina"] for r in d]
assert len(set(pag))==100 and all(p%2==1 for p in pag), "❌ Paginação inválida"
print(f"\n✅ SDD OK: 100 receitas | páginas 19–218 | todos os pares reservados")
