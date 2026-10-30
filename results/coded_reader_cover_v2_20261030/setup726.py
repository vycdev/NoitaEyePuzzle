"""Named, hash-pinned copies only. Never modifies a historical directory."""
import pathlib, shutil, hashlib, json
D=pathlib.Path(__file__).resolve().parent
ROOT=D.parents[1]
O=ROOT/'results/coded_reader_cover_20261030'
P=ROOT/'results/coded_input_deck_20261030'
G=D/'generated'
def h(p):
    b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(n,x): (D/n).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
D.mkdir(exist_ok=True);G.mkdir(exist_ok=True)
for x in ('tmp','cache','public'): (G/x).mkdir(exist_ok=True)
pins=[]
for p in sorted((O/'reused705').rglob('*')):
    if p.is_file():
        q=D/'reused705'/p.relative_to(O/'reused705');q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q);pins.append(dict(source=h(p),copy=h(q)))
for n in ('machines717.cjs','MENU.json','PROTOCOL.json','EYE_GAPS.json','THEORY.md'):
    q=D/('original_'+n);shutil.copyfile(O/n,q);pins.append(dict(source=h(O/n),copy=h(q)))
for n in ('analysis705.py','common705.py','reducers644.py'):
    q=D/'reused705'/n;shutil.copyfile(P/n,q);pins.append(dict(source=h(P/n),copy=h(q)))
books=[]
for x in json.loads((P/'INPUTS.json').read_text())['books']:
    rel=pathlib.Path(x['copy']['path']).relative_to('results/coded_input_deck_20261030/generated/public')
    p=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/coded_input_deck_20261030/generated/public')/rel
    q=G/'public'/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
    assert h(q)['sha256']==x['copy']['sha256'];books.append(dict(source=h(p),copy=h(q)))
# Read guard is confined to this owned directory; all books now live here.
p=D/'reused705/base705.cjs';s=p.read_text();a=s.index('if((!x.startsWith');b=s.index("||x.includes('/scratch/'))",a)
s=s[:a]+"if((!x.startsWith(path.resolve(__dirname,'..')+'/'))"+s[b:];p.write_text(s)
save('INPUTS.json',dict(copies=pins,books=books,read_guard_change='Owned directory only; old705 public exception removed.',forbidden_steps=[714,715,716,718,719,720,725],raw_eye_reads=0))
