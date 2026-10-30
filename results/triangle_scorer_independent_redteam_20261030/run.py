import collections,hashlib,json,pathlib,sys,time
from scorer import edges,indexed,oracle,summary
P=pathlib.Path(__file__).parent
SOURCE=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane15/results/lf4_independent_replication_20261029')
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def extract(stage,out):
 manifest=read(SOURCE/'GENERATED_MANIFEST.json'); seal=read(SOURCE/'STUDY_SEAL.json'); closed=read(SOURCE/'CLOSED_SEAL.json'); f=SOURCE/'generated'/f'{stage}_closed.jsonl'; ref=next(x for x in manifest['files'] if x['path'].endswith('/generated/'+f.name)); assert f.stat().st_size==ref['bytes'] and sha(f)==ref['sha256'];
 if stage=='main':assert sha(f)==closed['closed']['sha256'] and f.stat().st_size==closed['closed']['bytes']
 selected=set(seal['main_ids']) if stage=='main' else {305010000,305010001,305010003,305010004}; arms={'K0','LF4','TB3'} if stage=='main' else {'K0','LF4'}
 result=[]; ids=set(); counts=collections.Counter()
 for line in f.open():
  row=json.loads(line)['row']; ident=(row['trial'],row['language'],row['arm'],row['control'])
  if row['trial'] not in selected or row['arm'] not in arms: continue
  assert ident not in ids;ids.add(ident);counts[row['language']]+=1
  result.append({k:row[k] for k in ('trial','language','arm','control','S','H')})
 assert len(result)==len(selected)*len(arms)*2 and counts=={'en':len(result)//2,'fi':len(result)//2}
 for i in selected:
  rows=[r for r in result if r['trial']==i];assert len(rows)==len(arms)*2 and len({r['language'] for r in rows})==1 and {(r['arm'],r['control']) for r in rows}==set(itertools_product(arms,[False,True]))
 result.sort(key=lambda r:(r['trial'],r['arm'],r['control']));dump(out/'input.json',result)
 return {'file':str(f),'bytes':f.stat().st_size,'sha256':sha(f),'count':len(result),'identity_order':[[r[k] for k in ('trial','language','arm','control')] for r in result]}
def itertools_product(a,b):return [(x,y) for x in a for y in b]
def score(out):
 data=read(out/'input.json'); seen=set(); outputs=[]; witnesses=[]
 for r in data:
  ident=tuple(r[k] for k in ('trial','language','arm','control'));assert ident not in seen;seen.add(ident)
  E=edges(r['S'],r['H'],True); A=indexed(r['S'],E); B=oracle(r['S'],E);assert A==B,ident
  v={'identity':ident,**summary(A)};outputs.append(v);witnesses.append({'identity':ident,'triangles':A})
 dump(out/'scores.json',outputs);dump(out/'witnesses.json',witnesses)
 return outputs

def report(out,status):
 scores=read(out/'scores.json'); groups={}
 for x in scores:
  k='/'.join([x['identity'][1],x['identity'][2],str(x['identity'][3])]);g=groups.setdefault(k,{'n':0,'hits':0,'failures':0,'directed':0,'unordered':0,'support':{},'categories':{}});g['n']+=1;g['hits']+=x['hit'];g['failures']+=x['failures'];g['directed']+=x['triangles_directed'];g['unordered']+=x['triangles_unordered']
  for field,val in [('support',str(x['support'])),('categories',x['category'])]:g[field][val]=g[field].get(val,0)+1
 dump(out/'tables.json',groups)
 (out/'REPORT.md').write_text('# '+status+'\n\n'+str(len(scores))+' records. '+str(sum(x['triangles_directed'] for x in scores))+' directed triangles; '+str(sum(x['triangles_unordered'] for x in scores))+' unordered triangles.\n\n'+json.dumps(groups,sort_keys=True,indent=2)+'\n')

def main():
 stage=sys.argv[1];out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);start=time.monotonic(); auth=extract(stage,out);dump(out/'authentication.json',auth);score(out);report(out,'INDEPENDENT_SCORES_SEALED');dump(out/'timing.json',{'seconds':time.monotonic()-start})
if __name__=='__main__':main()
