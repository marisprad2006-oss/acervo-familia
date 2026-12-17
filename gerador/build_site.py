#!/usr/bin/env python3
"""Gera o site de consulta da família (estático, com dados criptografados por senha).
uso: build_site.py APP_HTML DB_DIR COVERS_DIR OUT_DIR SENHA
 - DB_DIR: pasta com <codigo>.json (documentos da coleção livros)
 - COVERS_DIR: pasta com <asset_id>.<ext> (capas)"""
import sys,os,re,json,glob,base64,io,datetime,hashlib
from PIL import Image,ImageOps
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
app,dbdir,cvdir,out,pw=sys.argv[1:6]
ITER=310000
s=open(app,encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="data">)(.*?)(</script>)',s,re.S)
base=json.loads(m.group(2))
COD=list(base[0].keys())[0]
recs={b[COD]:dict(b) for b in base}
for f in glob.glob(os.path.join(dbdir,'*.json')):
  d=json.load(open(f,encoding='utf-8'));c=os.path.basename(f)[:-5]
  recs[c]={**recs.get(c,{}),**d}
cv={os.path.splitext(x)[0]:os.path.join(cvdir,x) for x in os.listdir(cvdir)}
outl=[];miss=[]
for c in sorted(recs):
  r=recs[c]
  if r.get('_del'):continue
  r.pop('_delAt',None);r.pop('_capaBusca',None)
  fo=[]
  for f in (r.get('_fotos') or []):
    i=isinstance(f,dict) and f.get('id')
    if i and i in cv:
      im=ImageOps.exif_transpose(Image.open(cv[i])).convert('RGB');im.thumbnail((1000,1000));bio=io.BytesIO();im.save(bio,'JPEG',quality=70,optimize=True)
      fo.append({'id':'data:image/jpeg;base64,'+base64.b64encode(bio.getvalue()).decode(),'role':f.get('role','outra')})
    elif i: miss.append(i)
  if fo: r['_fotos']=fo
  else: r.pop('_fotos',None)
  for fld in ('_capa','_contra','_lomb'):
    i=r.get(fld)
    if i:
      if i in cv:
        im=ImageOps.exif_transpose(Image.open(cv[i])).convert('RGB');im.thumbnail((360,540));bio=io.BytesIO();im.save(bio,'JPEG',quality=72,optimize=True)
        r[fld]='data:image/jpeg;base64,'+base64.b64encode(bio.getvalue()).decode()
      else: r[fld]='';miss.append(i)
  outl.append(r)
js=json.dumps(outl,ensure_ascii=False).replace('<','\\u003c')
s=s[:m.start(2)]+js+s[m.end(2):]
def R(a,b,n=None):
  global s
  k=s.count(a)
  if n is not None: assert k==n,(k,a[:70])
  else: assert k>=1,a[:70]
  s=s.replace(a,b)
R('src="/_blob/${esc(id)}"','src="${String(id).startsWith(\'data:\')?id:\'/_blob/\'+esc(id)}"',1)
R('Você está vendo o acervo só para consulta. Para cadastrar ou editar, peça acesso de edição a quem compartilhou.','')
R('<li><b>Cadastrar:</b> toque no + para cadastrar um livro ou uma prateleira inteira pela foto.</li>','<li><b>Valores:</b> o valor de cada livro aparece na ficha; o total fica na aba Financeiro.</li>',1)
hoje=datetime.datetime.now().strftime('%d/%m/%Y')
R('<div class="set"><p>Ajuda</p>',f'<div class="set"><p>Site da família</p><p class="fszh">Versão de consulta, atualizada em {hoje}. Para cadastrar ou editar livros, use o app no Claude.</p><button type="button" class="btn" id="forget">Esquecer a senha neste aparelho</button></div>\n<div class="set"><p>Ajuda</p>',1)
shim='''<script>window.claude={use:async n=>n==='downloads'?{save:async({filename,data})=>{const b=data instanceof Blob?data:new Blob([data],{type:/\\.csv$/i.test(filename)?'text/csv;charset=utf-8':'text/html;charset=utf-8'});const u=URL.createObjectURL(b);const a=document.createElement('a');a.href=u;a.download=filename;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),4000)}}:null};</script>'''
R('<script type="application/json" id="data">',shim+'<script type="application/json" id="data">',1)
R('\n</style>\n</head>','\n#new,#smic,.delb,.pendb .btn,#scta{display:none!important}\n</style>\n</head>',1)
_i=s.rindex('</body>');s=s[:_i]+'<script>document.getElementById("forget").onclick=()=>{try{localStorage.removeItem("acv_k")}catch(e){}document.cookie="acv_k=;max-age=0;path=/";location.replace(location.pathname)}</script>'+s[_i:]
s=s.replace('<head>','<head><meta name="robots" content="noindex,nofollow">',1)
# encrypt
salt=hashlib.sha256(b'acervo-familia-avancini-v1').digest()[:16];iv=os.urandom(12)
key=PBKDF2HMAC(algorithm=hashes.SHA256(),length=32,salt=salt,iterations=ITER).derive(pw.strip().encode())
ct=AESGCM(key).encrypt(iv,s.encode('utf-8'),None)
os.makedirs(out,exist_ok=True)
json.dump({'v':1,'it':ITER,'s':base64.b64encode(salt).decode(),'iv':base64.b64encode(iv).decode(),'ct':base64.b64encode(ct).decode()},open(os.path.join(out,'acervo.dat'),'w'))
ver=hashlib.sha256(ct).hexdigest()[:10]
lock=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lock.html'),encoding='utf-8').read().replace('__VER__',ver)
open(os.path.join(out,'index.html'),'w',encoding='utf-8').write(lock)
open(os.path.join(out,'.nojekyll'),'w').write('')
print(json.dumps({'livros':len(outl),'capas_sem_arquivo':miss,'bytes':len(ct),'ver':ver}))
