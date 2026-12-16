#!/usr/bin/env python3
"""Abre uma cópia de segurança: python3 restaurar.py ARQUIVO.enc SENHA  -> cria ARQUIVO.zip
Precisa de: pip install cryptography"""
import sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
f,pw=sys.argv[1],sys.argv[2];d=open(f,'rb').read()
assert d[:7]==b'ACERVO1','arquivo inválido'
it=int.from_bytes(d[7:11],'big');salt=d[11:27];iv=d[27:39];ct=d[39:]
key=PBKDF2HMAC(algorithm=hashes.SHA256(),length=32,salt=salt,iterations=it).derive(pw.strip().encode())
open(f.rsplit('.',1)[0]+'.zip','wb').write(AESGCM(key).decrypt(iv,ct,None));print('ok')
