"""Literal finite puzzle oracles exercise the transformed copy entrances."""
from ic1219_engine import *
from ic1219_sources import source_packet
SK=read(ROOT/'results/skelr_1205_20261108/SKELETON1205.json')['levels']['S2']
def ties_hold(pt,ties):return all(len({pt[b][t] for b,t in cl if b<len(pt) and t<len(pt[b])})<=1 for cl in ties)

def literal(d,ct,keys,allowed,ties,crib):
 cells=[(b,t) for b,r in enumerate(ct) for t in range(len(r))];free=[(b,t) for b,t in cells if crib[b][t]<0];out=set()
 for k in keys:
  for aa in itertools.product(allowed,repeat=len(free)):
   pt=[list(r) for r in crib]
   for (b,t),a in zip(free,aa):pt[b][t]=a
   if not ties_hold(pt,ties):continue
   sites=encode(d,k,list(range(83)),pt);forward={};inverse={};ok=True
   for rr,gg in zip(sites,ct):
    for z,g in zip(rr,gg):
     if (z in forward and forward[z]!=g) or (g in inverse and inverse[g]!=z):ok=False;break
     forward[z]=g;inverse[g]=z
    if not ok:break
   if ok:out.add(str(k)+'|'+''.join(str(pt[b][t])+',' for b,t in cells))
 return out

def controls(d):
 clock('stage3_controls:'+d['name']);entries=[];expected={};red=[]
 for j in range(12):
  rng=random.Random(1219330000+1000*d['order']+j);pt=[[rng.randrange(2) for _ in range(ALIGN[b]+3)] for b in range(2)];pt[1][ALIGN[1]:]=pt[0][ALIGN[0]:];k=rng.randrange(3);sigma=rng.sample(range(83),83);ct=encode(d,k,sigma,pt);crib=[list(r) for r in pt]
  for b in range(2):
   for t in [ALIGN[b]-1,ALIGN[b],ALIGN[b]+1]:crib[b][t]=-1
  ties=[[[0,ALIGN[0]+off],[1,ALIGN[1]+off]] for off in range(3)] if j%2 else []
  if j%3==2:ct[1][ALIGN[1]+2]=(ct[1][ALIGN[1]+2]+1)%83
  tag=f'ctrl_{d["name"]}_tiny{j}';expected[tag]=literal(d,ct,list(range(3)),[0,1],ties,crib);entries.append((tag,dict(host=d,ct=ct,keys=list(range(3)),alphabet=[0,1],ties=ties,crib=crib,enumerate=True),30))
 oo=wave(entries,'reduced_'+d['name'])
 for tag,o in oo.items():
  got=set(o.get('projected_solutions',[]));assert o['status']=='UNSAT' and got==expected[tag],('LITERAL_MISMATCH',tag,o,expected[tag]);red.append(dict(tag=tag,solutions=len(got),seconds=o['seconds'],status='PASS',crosses_copy_entrances=True))
 book=next(x['book'] for x in read(R/'SOURCES1219.json')['books'] if x['language']=='EN' and x['role']=='contrast');pt,prov=source_packet('EN',1219340000+d['order'],book=book);key,sigma=draw(1219341000+d['order'],d);ct=encode(d,key,sigma,pt);base=dict(host=d,ct=ct,keys=[key],sigma=sigma,ties=SK);pref='ctrl_'+d['name'];entries=[(pref+'_supplied',base,30),(pref+'_statemutant',base|dict(root_state=1),30)]
 # A wrong entrance map with a complete supplied-key/plaintext witness is a
 # proved fault: the first differing occupied physical cell cannot re-encrypt.
 wrong='SQUARE' if d['chart']!='SQUARE' else 'SHIFT';mut=d|dict(chart=wrong);wrongct=encode(mut,key,sigma,pt);diff=next((dict(body=b,cell=t,expected=ct[b][t],wrong=wrongct[b][t]) for b in range(9) for t in range(L[b]) if ct[b][t]!=wrongct[b][t]),None);assert diff
 entries.append((pref+'_wrongtransform',base|dict(chart_override=wrong,crib=pt),30));contrasts=[]
 for j in range(4):
  lang=('EN','EN','FI','FI')[j];b=next(x['book'] for x in read(R/'SOURCES1219.json')['books'] if x['language']==lang and x['role']=='contrast');pp,provenance=source_packet(lang,1219350000+d['order']*100+j,book=b);kk,ss=draw(1219355000+d['order']*100+j,d);cc=encode(d,kk,ss,pp);assert ties_hold(pp,SK) and replay(d,kk,ss,pp)==cc;ap=G/f'answers/contrast_{d["name"]}_{j}.json';ip=G/f'inputs/contrast_{d["name"]}_{j}.json';write(ap,dict(host=d,key=kk,sigma=ss,plaintext=pp,ciphertext=cc,provenance=provenance,language=lang));write(ip,dict(host=d,ct=cc,ties=SK));contrasts.append(dict(answer=pin(ap),packet=pin(ip)));entries.append((pref+f'_contrast{j}',dict(host=d,ct=cc,keys=[kk],sigma=ss,ties=SK),30))
 oo=wave(entries,'full_controls_'+d['name']);full=[];passed=True
 for tag,o in oo.items():
  pos=tag.endswith('_supplied') or '_contrast' in tag;expect='SAT' if pos else 'UNSAT';ok=o['status']==expect
  if pos and o['status']=='SAT':
   spec=read(G/f'inputs/{tag}.json');verify(o,d,spec['ct'],SK);answer=pt if tag.endswith('_supplied') else read(ROOT/contrasts[int(tag[-1])]['answer']['path'])['plaintext'];ok &= o['plaintext']==answer
  if pos and o['status']=='UNSAT':raise RuntimeError('KNOWN_LEGAL_UNSAT_STOP_DESIGN:'+d['name'])
  passed &= ok;full.append(dict(tag=tag,status=o['status'],required=expect,pass_control=bool(ok),seconds=o['seconds'],correct=1027 if pos and ok else None))
 rr=dict(name=d['name'],status='PASS' if passed else 'FAILED_CONTROL',reduced=red,full=full,contrasts=contrasts,wrong_transform_certificate=diff|dict(wrong_chart=wrong,full_plaintext_and_key_fixed=True),state_fault='Changing initial/reset context0 to1 moves every BOS source stencil to a disjoint slot under supplied key/naming; no plaintext letter can emit the original BOS glyph.',native=pin(ROOT/'scripts/ic1219_solver.cpp'),serializer=pin(ROOT/'scripts/ic1219_engine.py'),binary=pin(G/'solver'));dump('CONTROLS1219_'+d['name'],rr);print('CONTROLS',d['name'],rr['status'],flush=True);return rr

def main():
 clock('stage3_start');dump('STAGE3_START1219',dict(utc=utc(),not_after=(dt.datetime.now(dt.timezone.utc)+dt.timedelta(minutes=45)).isoformat()));d=run(['clang++','-O3','-std=c++17','scripts/ic1219_solver.cpp','-o',str(G/'solver')],'compile_solver',120);assert d['code']==0
 for d in read(R/'ISOCOPY1219.json')['hosts']:
  if d['name'] in read(R/'ROOT1219.json')['retained']:controls(d)
 checkpoint('stage3 transformed-entrance literal full-key fault and contrast controls')
if __name__=='__main__':main()
