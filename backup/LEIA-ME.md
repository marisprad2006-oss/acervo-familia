# Cópias de segurança do acervo

Cada arquivo `acervo-AAAA-MM-DD.enc` guarda a planilha completa (todos os livros e campos) e as fotos originais das capas,
protegidos pela senha da família. Sem a senha, o arquivo é ilegível.

Para abrir: `python3 gerador/restaurar.py backup/acervo-AAAA-MM-DD.enc SENHA` (precisa de `pip install cryptography`).
Isso cria um `.zip` com `acervo.csv` (abre no Excel ou Google Planilhas) e a pasta `fotos/`.
Ou peça ao Claude para abrir.
