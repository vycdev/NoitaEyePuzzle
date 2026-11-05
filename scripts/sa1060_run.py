from sa1060_common import *
def encode(p):
 v=[p.get('n',83),p.get('a',27),len(p['ct']),RULES.index(p['rule']),p['cap'],p['seed'],p.get('mode',0),p.get('order',4),*p.get('domain',[27]*6),*p.get('q',[-1]*p.get('n',83))]
 for c,r in zip(p['ct'],p['cr']):v += [len(c),len(r),*c,*r]
 if 'initial_w'in p:v+=p['initial_w']
 if 'candidate_text'in p:
  for row in p['candidate_text']:v+=row
 return ' '.join(map(str,v))+'\n'
def call(name,p,model=True):
 assert not model or (G/'models/A27_order4.bin').is_file(), 'Pinned model must be prepared before calls'
 ip=G/f'inputs/{name}.txt';op=G/f'outputs/{name}.jsonl';ep=G/f'outputs/{name}.stderr';ip.write_text(encode(p));t=time.monotonic()
 with ip.open()as f,op.open('w')as out,ep.open('w')as err:rc=subprocess.run([str(G/'anneal'),str(G/'models/A27_order4.bin')if model else'-'],stdin=f,stdout=out,stderr=err,timeout=p['cap']+30).returncode
 assert rc==0,(name,rc,ep.read_text());rows=[json.loads(s)for s in op.read_text().splitlines()];summary=next(r for r in rows if r['type']=='summary');ww=[r for r in rows if r['type']=='witness'];best=next((r for r in rows if r['type']=='best'),None)
 return dict(name=name,input=pin(ip),output=pin(op),stderr=pin(ep),wall_seconds=time.monotonic()-t,summary=summary,emissions=len(ww)),ww,best

def build():
 clock('stage1_build_before');t=time.monotonic();subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/sa1060_engine.cpp'),'-o',str(G/'anneal')],check=True);charge('compile',time.monotonic()-t);clock('stage1_build_complete')
if __name__=='__main__':build()
