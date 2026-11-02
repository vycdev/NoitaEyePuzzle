from common918 import *
import urllib.request,shutil
checkpoint('stage1_build_before');t=time.monotonic()
# Task-owned copies only. The callback observes all full, legal 904 survivors.
s=(D917/'generated/pins/904/search904.cpp').read_text();s=s.replace('static double limit898=1e100;', '''typedef void (*receiver918_t)(const int*,int,int,const int*,double);
static receiver918_t receiver918=nullptr;
extern "C" void receiver_set918(receiver918_t f){receiver918=f;}
static double limit898=1e100;''');s=s.replace('valid++;found++;','valid++;found++;if(receiver918)receiver918(w,m,off,plain,score);')
(R/'search918.cpp').write_text(s)
s=(D917/'replay_native917.py').read_text().replace('from source917 import *','from common918 import *\nfrom source917 import P\nENC=load("encoder918",D917/"generated/pins/898/independent898.py")').replace("str(G/('search904.dylib' if pruned else 'search898.dylib'))","str(G/'search918.dylib')").replace("D904/'CALIBRATION.json'","D917/'generated/pins/904/CALIBRATION.json'")
(R/'native918.py').write_text(s)
subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(R/'search918.cpp'),'-o',str(G/'search918.dylib')],check=True)
# Four distinct books, selected before encryption or readability scoring.
books=[]
for bid,title in [(1661,'The Adventures of Sherlock Holmes'),(219,'Heart of Darkness'),(74,'The Adventures of Tom Sawyer'),(120,'Treasure Island')]:
 if bid in [1661,219]:
  raw=D917/f'generated/pins/books/pg{bid}.txt';text=(D917/f'generated/pins/books/text{bid}.txt').read_text()
 else:
  raw=G/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  if not raw.exists():raw.write_bytes(urllib.request.urlopen(url,timeout=45).read())
  rr=raw.read_text(encoding='utf-8-sig');assert re.search(r'^Language: English',rr,re.M)
  start=re.search(r'\*\*\* START OF .*?\*\*\*',rr);end=re.search(r'\*\*\* END OF .*?\*\*\*',rr);assert start and end
  text=' '.join(''.join(c if c in alphabet(27) else ' ' for c in rr[start.end():end.start()].lower()).split())
 (G/f'text{bid}.txt').write_text(text);np.save(G/f'seq{bid}.npy',sequence(text,27))
 books.append(dict(book=bid,title=title,raw_sha256=sha(raw),text_sha256=sha(G/f'text{bid}.txt'),url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',characters=len(text)))
# Independent I_ARC implementation copied with task-local paths and seed law.
s=(ROOT/'results/marathon53_20261102/codec878.py').read_text().replace('from common878 import *',"from common918 import *\ndef seed(*tags):return int.from_bytes(hashlib.sha256(canon([918,*tags]).encode()).digest()[:8],'little')")
(R/'iarc918.py').write_text(s)
write(R/'BOOKS_A27.json',books);charge('stage1_build',time.monotonic()-t);checkpoint('stage1_build_scaffold_complete',books=len(books))
