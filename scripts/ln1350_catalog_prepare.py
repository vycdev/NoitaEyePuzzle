from pathlib import Path
import json,re,urllib.request,xml.etree.ElementTree as ET,hashlib,time
G=Path('generated/ln1350');R=Path('results/lnsrepair_1350_20261117')
rows=[json.loads(x) for x in (R/'FETCH.jsonl').read_text().splitlines()]
ids=[int(m[1]) for r in rows if (m:=re.search(r'/cache/epub/(\d+)/',r.get('requested',''))) and 76500<=int(m[1])<76800]
start=max(ids)+8;out=[]
ns={'d':'http://purl.org/dc/terms/','r':'http://www.w3.org/1999/02/22-rdf-syntax-ns#','p':'http://www.gutenberg.org/2009/pgterms/'}
def get(u):
 with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=12) as r:return r.read()
def atomic(p,b):
 t=G/'tmp'/('catalog_'+p.name);t.write_bytes(b);t.replace(p)
for bid in range(start,min(76800,start+40)):
 try:
  ru=f'https://gutenberg.pglaf.org/cache/epub/{bid}/pg{bid}.rdf';rb=get(ru);tree=ET.fromstring(rb);book=tree.find('p:ebook',ns);title=book.findtext('d:title',namespaces=ns);lang=book.findtext('d:language//r:value',namespaces=ns);subjects=[x.text or '' for x in tree.findall('.//d:subject//r:value',ns)]
  if lang!='en' or not any(re.search('fiction|stories',x,re.I) for x in subjects) or re.search('poem|magazine|journal|history|manual|science|guide|dictionary|report|essays|biograph|papers|how to|craft|vol\\.',title,re.I):continue
  ident=str(bid);bu='https://gutenberg.pglaf.org/'+'/'.join(ident[:-1])+'/'+ident+'/'+ident+'-0.txt';bodyraw=get(bu);raw=bodyraw.decode('utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert lo and hi
  reconstructed=('Title: '+title.replace('\n',' ')+'\nLanguage: English\n\n'+raw).encode();assert raw[lo.end():hi.start()] in reconstructed.decode()
  atomic(G/'books'/f'PG{bid}_mirror_original.txt',bodyraw);atomic(G/'books'/f'PG{bid}_meta.html',rb);atomic(G/'books'/f'PG{bid}.txt',reconstructed)
  out.append(dict(id=bid,title=title,language=lang,subjects=subjects,body_url=bu,metadata_url=ru,original_sha256=hashlib.sha256(bodyraw).hexdigest(),reconstructed_sha256=hashlib.sha256(reconstructed).hexdigest(),change='Catalog Title/Language prepended outside START/END body; original body unchanged'))
  print(json.dumps(out[-1]),flush=True)
  if len(out)==2:break
 except Exception as e:print(bid,type(e).__name__,str(e),flush=True)
(R/'CATALOG_RECONSTRUCTION.json').write_text(json.dumps(dict(start_after_active_index=start,works=out,source_script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),puzzle_keys_or_answers_generated=False),indent=2)+'\n')
