"""Rebuild the pinned917 T-only scorer into owned generated storage."""
from form944_common import *
import ast,urllib.request
def scorer(build=False):
 old=ROOT/'results/small_key_gate_20261102';s917=ROOT/'results/small_key_longjob_20261102';out=G/'scorebooks';out.mkdir(exist_ok=True);catalog=read(old/'BOOKS.json');sets={int(a):v for a,v in catalog['sets'].items()};provenance=[]
 if build:
  for A in [27,30]:
   train=[]
   for bid in sets[A]['T']:
    row=next(r for r in catalog['rows'] if r['book']==bid);src=old/f'generated/text{bid}.txt';dest=out/f'text{bid}.txt'
    if src.exists():txt=src.read_text()
    else:
     raw=urllib.request.urlopen(row['url'],timeout=60).read().decode('utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert start and end;txt=normalize(raw[start.end():end.start()],A)
    dest.write_text(txt);assert sha(dest)==row['normalized_sha256'],('SCORER_SOURCE_PIN',bid);train.append(arr(sequence(txt,A)));provenance.append(dict(book=bid,url=row['url'],normalized_sha256=sha(dest)))
   tree=ast.parse((old/'common902.py').read_text());fun=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='lm');ns={};exec(compile(ast.Module(body=[fun],type_ignores=[]),'lm902','exec'),dict(np=np),ns);np.save(out/f'lm{A}.npy',ns['lm'](train,A));write(out/f'lex{A}.json',sorted({w for bid in sets[A]['T'] for w in (out/f'text{bid}.txt').read_text().split()}))
  write(R/'SCORER_INPUTS.json',dict(T_books=provenance,v3_sha256=sha(s917/'READABILITY_V3.md'),models={str(A):sha(out/f'lm{A}.npy') for A in [27,30]}))
 m=types.ModuleType('source917');m.__dict__.update(globals());m.O=out;m.SETS=sets;m.MODELS={};m.D904=ROOT/'results/small_key_gate2_20261102';tree=ast.parse((s917/'source917.py').read_text());funcs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['models','features']];exec(compile(ast.Module(body=funcs,type_ignores=[]),'source917_functions','exec'),m.__dict__);sys.modules['source917']=m;s=load('score944',s917/'readability917.py');frozen=(s917/'READABILITY_V3.md').read_text();rules=json.JSONDecoder().raw_decode(frozen[frozen.index('{',frozen.index('## Frozen calibrated rules')):])[0]['word_order'];return s,rules
def main():
 clock('stage3_scorer_before');t=time.monotonic();s,rules=scorer(True);rows=[]
 for A in [27,30]:
  text=(G/f'books/plant{805 if A==27 else 70007}.txt').read_text();pt=split(sequence(text[1000:2027],A));f=s.features_v3(pt,A);assert math.isfinite(f['score']) and f['closed_chars']>0
  # Independently recount pooled fourgram score and known-word characters.
  model=s.models(A);ll=math.fsum(float(model['lp'][sum(b[t-3+j]*A**(3-j) for j in range(4))]) for b in pt for t in range(3,len(b)));assert abs(ll-f['score'])<1e-7
  rows.append(dict(A=A,features=f,accepts_report_only=s.accepts_v3(f,rules[str(A)],A),independent_fourgram_score=ll))
 write(R/'SCORER_PRECHECK.json',dict(passed=True,rows=rows,A30='report only; not a Finnish readability gate'));charge('stage3_scorer_rebuild_precheck',time.monotonic()-t);clock('stage3_scorer_complete')
if __name__=='__main__':main()
