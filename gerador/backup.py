#!/usr/bin/env python3
"""Cópia de segurança criptografada: planilha completa + fotos originais.
uso: backup.py APP_HTML DB_DIR COVERS_DIR OUT_FILE SENHA"""
import sys,os,re,json,glob,io,zipfile,csv,base64,hashlib,datetime
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
app,dbdir,cvdir,out,pw=sys.argv[1:6]
s=open(app,encoding='utf-8').read()
base=json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>',s,re.S).group(1))
COLS=list(base[0].keys());COD=COLS[0]
recs={b[COD]:dict(b) for b in base}
for f in glob.glob(os.path.join(dbdir,'*.json')):
  d=json.load(open(f,encoding='utf-8'));c=os.path.basename(f)[:-5];recs[c]={**recs.get(c,{}),**d}
bio=io.BytesIO();z=zipfile.ZipFile(bio,'w',zipfile.ZIP_DEFLATED)
sio=io.StringIO();w=csv.writer(sio)
extra=['Capa (arquivo)','Contracapa (arquivo)','Excluído','Dados internos (JSON)']
w.writerow(COLS+extra)
cv={os.path.splitext(x)[0]:x for x in os.listdir(cvdir)}
for c in sorted(recs):
  r=recs[c];row=[r.get(k,'') for k in COLS]
  files=[]
  NM={'_capa':'capa','_contra':'contracapa','_lomb':'lombada'}
  for fld in ('_capa','_contra'):
    i=r.get(fld)
    if i and i in cv:
      name=f'fotos/{c}-{NM[fld]}{os.path.splitext(cv[i])[1]}';z.write(os.path.join(cvdir,cv[i]),name);files.append(name)
    else: files.append('')
  ext=[('lombada',r.get('_lomb'))]+[(f.get('role') or 'outra',f.get('id')) for f in (r.get('_fotos') or []) if isinstance(f,dict)]
  for n,(role,i) in enumerate(ext):
    if i and i in cv:z.write(os.path.join(cvdir,cv[i]),f'fotos/{c}-{role}-{n}{os.path.splitext(cv[i])[1]}')
  internal={k:v for k,v in r.items() if k.startswith('_')}
  w.writerow(row+files+['sim' if r.get('_del') else '',json.dumps(internal,ensure_ascii=False)])
z.writestr('acervo.csv','\ufeff'+sio.getvalue())
z.writestr('LEIA-ME.txt',f'Cópia de segurança do Acervo de José Avancini, gerada em {datetime.datetime.now():%d/%m/%Y %H:%M}.\nacervo.csv: todos os livros e campos (abre no Excel ou Google Planilhas).\nfotos/: fotos originais das capas e contracapas, pelo código do livro.\n')
z.close()
salt=os.urandom(16);iv=os.urandom(12);it=310000
key=PBKDF2HMAC(algorithm=hashes.SHA256(),length=32,salt=salt,iterations=it).derive(pw.strip().encode())
ct=AESGCM(key).encrypt(iv,bio.getvalue(),None)
open(out,'wb').write(b'ACERVO1'+it.to_bytes(4,'big')+salt+iv+ct)
print(json.dumps({'livros':len(recs),'bytes':len(ct)}))
