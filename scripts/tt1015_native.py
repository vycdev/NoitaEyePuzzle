"""Task-local serial native counter packets and exact historical windows."""
from tt1015_common import *
from tt1015_oracle import SHAPE,solve,exact,layout
import types

def exact_module():
 # Use the certified1010 literal e0 specialization without its historical runtime.
 m=types.ModuleType('nr1010_common');m.__dict__.update(globals());m.SHAPE=SHAPE;m.OUT=R;m.GEN=G;sys.modules['nr1010_common']=m
 import nr1010_tree
 return nr1010_tree

def cells():
 out=[]
 for row in read(ROOT/'results/marathon72_1002_20261104/COUNTS1002.json')['cells']:
  p=LANE3/'results/marathon72_1002_20261104/generated'/f'windows_{row["cell"]}.json'
  out.append(dict(row,origin=1002,path=str(p)))
 for row in read(ROOT/'results/finnish_wordstart_1009_20261104/WORDSTART_COUNTS1009.json')['cells']:
  p=LANE3/'results/finnish_wordstart_1009_20261104/generated'/f'wordstarts_{row["source"]}_{row["representation"]}_{row["A"]}.json'
  out.append(dict(row,role='real',origin=1009,path=str(p),cell='WS_'+row['cell']))
 return out

def loadcell(c):
 p=Path(c['path']);assert sha(p)==c.get('window_sha256',c.get('windows_sha256'));return read(p)

def run(rows,A,name,e=1,orth=True,cap=300,flag='',retain=True):
 name=os.environ.get('TT1015_CALL_PREFIX','')+name
 ip=G/'counter_inputs'/(name+'.in');op=G/'counter_outputs'/name
 ip.parent.mkdir(exist_ok=True);op.parent.mkdir(exist_ok=True)
 assert not ip.exists(),name
 with ip.open('w')as f:
  f.write(f'{len(rows)} {A} {e} {int(orth)}\n')
  for r in rows:f.write(f'{r["line"]} {r["runo"]} '+''.join(chr(97+ABC[A].index(c))for c in r['text'])+'\n')
 t=time.monotonic()
 try:
  p=subprocess.run([str(G/'counter'),str(ip),str(op),str(cap)]+([flag]if flag else[]),capture_output=True,text=True,timeout=cap+20)
  code,stderr=p.returncode,p.stderr
 except subprocess.TimeoutExpired:
  code,stderr=-1,'Own serial counter exceeded its cap plus shutdown allowance; child stopped by subprocess.run.'
 if not Path(str(op)+'.json').exists():write(str(op)+'.json',dict(status='INCOMPLETE',reason='NATIVE_EXIT_'+str(code)))
 out=read(str(op)+'.json');out.update(name=name,binary_sha256=sha(G/'counter'),input_sha256=sha(ip),output_sha256=sha(str(op)+'.json'),wall_seconds=time.monotonic()-t,returncode=code,stderr=stderr[-500:])
 if out['status']=='COMPLETE':
  out.update({k:int(out[k])for k in ['A','B','C','total','distinct']})
 ep=Path(str(op)+'.entries.jsonl');out['entries_path']=str(ep.relative_to(ROOT));out['entries_sha256']=sha(ep)if ep.exists()else None
 append(G/'counter_calls.jsonl',out);return out

def entries(result,rows,cell):
 result_entries=[]
 for raw in Path(ROOT/result['entries_path']).read_text().splitlines():
  x=json.loads(raw);rs=[rows[i]for i in x['rows']];strings=[r['text'][:n]for r,n in zip(rs,SHAPE)];corrected=solve(strings,cell['A'])
  assert corrected is not None and exact(corrected)
  result_entries.append(dict(id=cell['cell']+':'+x['tier']+':'+':'.join(str(r['line'])for r in rs),source=cell['source'],representation=cell['representation'],origin=cell['origin'],cell=cell['cell'],A=cell['A'],tier=x['tier'],lines=[r['line']for r in rs],runos=[r['runo']for r in rs],prefixes=strings,corrected=corrected,correction_certificate='independent shared-span oracle; literal corrected tree; <=1 paid/body'))
 return result_entries
