from screen import inputs,OUT,time,json,random,hashlib,KEY,ABC,MENU
from subprocess import check_output
import string
start=time.monotonic()
marks=".,\"'-:;!?"
palettes=[[i for i,x in enumerate(ABC) if i<30 or (wide and x.islower()) or x in chars]
          for wide in [False,True] for chars in [marks,string.punctuation,string.punctuation+string.digits]]
assert list(map(len,palettes))==[39,58,68,54,73,83]
rows=inputs()[1]
rng=random.Random(int.from_bytes(hashlib.sha256(b'W650|punctuation|1').digest(),'big'))
shifts=[[rng.randrange(83) for _ in range(14)] for j in range(10)]
stream=[x for r in palettes for x in [len(r),*r]]
stream.extend(sorted(range(10),key=lambda j:KEY[j][2]))
stream.extend(x for r in rows for x in [len(r),*r])
order=rng.sample(range(10),10)
for r in rows:
    plant=[]
    for j in order:
        plant.extend((rng.choice(palettes[0])+shifts[j][d])%83 for d,_ in enumerate(r[j::10]))
    stream.extend([len(r),*plant])
lines=check_output(['generated/work_W650/punctuation'],input=' '.join(map(str,stream)),text=True).splitlines()
res=[list(map(int,l.split())) for l in lines]
orig=json.loads((OUT/'screen.json').read_text())['actual']
direct=[[sum(ABC.index(x) not in p for x in ''.join(orig[k])) for p in palettes] for k in MENU]
obj=dict(rows=res,direct=direct,palettes=palettes,seconds=time.monotonic()-start)
print(res[:8],direct,len(res),obj['seconds'])
(OUT/'punctuation.json').write_text(json.dumps(obj)+'\n')
