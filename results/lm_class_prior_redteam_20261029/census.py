import json,math,random,re,time,hashlib,pathlib
from study import source,build,heldout,OLD,ROOT
from audit import score,anonymous

def coords(A):
 s=(OLD/f'pilot_A{A}_L137.json').read_text()
 records=re.findall(r'\{[^{}]*\}',s); out=[]
 for obj in records:
  def field(k):
   m=re.search(r'"'+k+r'"\s*:\s*("[^"]*"|\d+)',obj)
   if not m:raise ValueError(k)
   return json.loads(m.group(1))
  out.append({k:field(k) for k in ('index','start','book','language','length')})
 assert len(out)==64
 return out

def main():
 start=time.monotonic(); books=source(); maps,models=build(books); rows=[]
 for A in range(2,9):
  for row in coords(A if A in (4,6) else 4):
   lang=row['language']; startpos=row['start']; text=books[row['book']][startpos:startpos+137]; assert len(text)==137
   x=[maps[lang,A][c] for c in text]; y=x.copy();random.Random(219000000+row['index']).shuffle(y)
   result={**row,'A':A,'shuffle':'219000000+index, Python random.Random.shuffle','coordinate_origin':f'A{A if A in (4,6) else 4}'}
   for order in (2,3):
    m=models[lang,A]; result['named'+str(order)]=score(m,[x],order)-score(m,[y],order)
    result['anon'+str(order)]=anonymous(m,[x],order)-anonymous(m,[y],order)
   rows.append(result)
 out={'heldout':heldout(books,maps,models),'rows':rows,'maps':{f'{l}{a}':v for (l,a),v in maps.items()},'seconds':time.monotonic()-start}
 (ROOT/'generated'/'census.json').write_text(json.dumps(out,indent=2)+'\n')
 print('complete seconds',out['seconds'])
if __name__=='__main__':main()
