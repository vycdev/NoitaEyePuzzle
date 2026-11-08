from hv1201_common import *
import urllib.request,unicodedata
def fetch():
 out=[]
 for x in read(R/'RESERVATIONS1201.json')['books']:
  b=x['book'];p=G/f'books/PG{b}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt'
  if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=45).read())
  raw=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
  header=raw[:a.start()];assert ('English'if x['language']=='EN'else'Finnish')in re.search(r'^Language:\s*(.+)',header,re.M)[1]
  bp=G/f'books/PG{b}.body.txt';bp.write_text(raw[a.end():z.start()]);out.append(x|dict(title=re.search(r'^Title:\s*(.+)',header,re.M)[1],raw=pin(p),body=pin(bp),url=url))
 write(R/'SOURCES1201.json',dict(books=out,source_law='1183 segmented word-boundary suffixes with copied cores; not nine continuous prose windows.'))
# Load only pure source-law functions, with isolated globals and owned paths.
def load_defs(path,names):
 ns=globals();nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5
TREE=[(i,j,fork(i,j))for i,j in itertools.combinations(range(9),2)]
# References source metadata under this task's R, not historical generated paths.
source=(ROOT/'scripts/rg1199_sources.py').read_text().replace("R/'SOURCES1199.json'","R/'SOURCES1201.json'")
nodes=[n for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in {'Corpus','source_packet'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),'isolated1183_source_law','exec'),globals())
if __name__=='__main__':fetch()
