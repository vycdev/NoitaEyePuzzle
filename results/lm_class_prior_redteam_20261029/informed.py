import collections,json,math,random,time
from study import ROOT,source
from audit import train,score,anonymous
from census import coords

def build(books):
 maps={}; streams={a:[] for a in range(2,9)}; models={}
 for lang,ids in [('en',[1400,5186]),('fi',[11940,13691,13920,7000,45046])]:
  alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if lang=='fi' else '')
  freq={c:sum(books[i].count(c)/len(books[i])/len(ids) for i in ids) for c in alphabet}
  rank=sorted(alphabet,key=lambda c:(-freq[c],c));quota=500000//len(ids)
  for A in range(2,9):
   maps[lang,A]={c:i%A for i,c in enumerate(rank)}
   streams[A].extend([[maps[lang,A][c] for c in books[i][:quota]] for i in ids])
 for A in range(2,9): models[A]=train(streams[A],A,3)
 return maps,models

def main():
 t=time.monotonic();books=source();maps,models=build(books);held=[];rows=[]
 for lang,book in [('en',1342),('fi',36190)]:
  for A in range(2,9):
   x=[maps[lang,A][c] for c in books[book]]; row={'lang':lang,'A':A,'n':len(x)}
   for o in (2,3):row[str(o)]=-score(models[A],[x],o)/len(x)/math.log(2)
   held.append(row)
 for A in range(2,9):
  for row in coords(A if A in (4,6) else 4):
   lang=row['language'];x=[maps[lang,A][c] for c in books[row['book']][row['start']:row['start']+137]]; y=x.copy();random.Random(219000000+row['index']).shuffle(y)
   out={**row,'A':A}
   for o in (2,3):out['named'+str(o)]=score(models[A],[x],o)-score(models[A],[y],o);out['anon'+str(o)]=anonymous(models[A],[x],o)-anonymous(models[A],[y],o)
   rows.append(out)
 out={'heldout':held,'rows':rows,'maps':{f'{l}{a}':m for (l,a),m in maps.items()},'seconds':time.monotonic()-t,'note':'informed correction after historical language.py inspection; independent implementation, new shuffle'}
 (ROOT/'generated'/'informed.json').write_text(json.dumps(out,indent=2)+'\n');print('complete',out['seconds'])
if __name__=='__main__':main()
