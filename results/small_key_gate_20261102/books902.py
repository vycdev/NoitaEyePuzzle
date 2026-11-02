from common902 import *
import urllib.request
SETS={27:{'T':[11,84],'C':[98,2701,345],'H':[174,768],'P':[1661,219]},30:{'T':[13662,13691],'C':[13593,13580,12612],'H':[11295,13140],'P':[10492,13173]}}
def run():
 checkpoint('stage1_books_before');rows=[];seen=set();t=time.monotonic()
 for A,sets in SETS.items():
  for role,ids in sets.items():
   for bid in ids:
    assert bid not in seen and bid not in [1400,1342,11940,13920];seen.add(bid)
    path=G/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
    if not path.exists():
     req=urllib.request.Request(url,headers={'User-Agent':'Research public domain book evaluation'})
     path.write_bytes(urllib.request.urlopen(req,timeout=45).read())
    raw=path.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
    assert start and end,(bid,'headers');text=normalize(raw[start.end():end.start()],A);assert len(text)>8000,(bid,'too short')
    (G/f'text{bid}.txt').write_text(text);seq=sequence(text,A);np.save(G/f'seq{bid}.npy',seq)
    title=re.search(r'^Title:\s*(.*)',raw,re.M);language=re.search(r'^Language:\s*(.*)',raw,re.M)
    assert language and language[1].strip()==('English' if A==27 else 'Finnish'),(bid,language)
    rows.append(dict(A=A,role=role,book=bid,title=title[1].strip() if title else '',language=language[1].strip(),url=url,raw_sha256=sha(path),normalized_sha256=sha(G/f'text{bid}.txt'),characters=len(text)))
    print(A,role,bid,len(text),flush=True)
 write(R/'BOOKS.json',dict(sets={str(A):s for A,s in SETS.items()},excluded_759_source_books=[1400,1342,11940,13920],all_ids_disjoint=True,selection='Preselected IDs before text scoring; no outcome-based substitution; English novels and Finnish Aho/Canth prose and plays.',rows=rows))
 for A in [27,30]:
  train=[np.load(G/f'seq{b}.npy') for b in SETS[A]['T']];p=lm(train,A);np.save(G/f'lm{A}.npy',p)
  lex=sorted(set(w for b in SETS[A]['T'] for w in (G/f'text{b}.txt').read_text().split()))
  write(G/f'lex{A}.json',lex)
 # Conservative wall-time charge includes networking, model building and text normalization.
 charge('stage1_books_models',time.monotonic()-t)
 checkpoint('stage1_books_complete',books=len(rows),seconds=time.monotonic()-t)
if __name__=='__main__':run()
