# Gerador do site da família

O site é uma cópia de consulta do app "Acervo de José Avancini" no Claude, com os dados criptografados pela senha da família.

Para atualizar:
1. Exportar a coleção `livros` do banco do app (um JSON por livro) e baixar as capas novas (asset id → arquivo).
2. `python3 build_site.py <acervo.html do app> <pasta livros> <pasta capas> <saída> <senha>`
3. Copiar `static/*` para a saída e publicar a saída na raiz deste repositório.
