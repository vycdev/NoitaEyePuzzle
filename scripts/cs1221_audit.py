"""Ciphertext-only audit. Keep rule is frozen and pushed before Eye parsing."""
from cs1221_models import *
from cs1221_sources import source_packet
from cs1221_stat import geometry
import ctypes as C
COPIES=[(a,ALIGN[a],b,ALIGN[b],34) for group in (range(3),range(3,9)) for a,b in itertools.combinations(group,2)]

def classes(edges):
 p={}
 def root(v):
  p.setdefault(v,v)
  if p[v]!=v:p[v]=root(p[v])
  return p[v]
 for a,b in edges:
  a,b=tuple(a),tuple(b);p[root(b)]=root(a)
 out=collections.defaultdict(list)
 for v in p:out[root(v)].append(list(v))
 return sorted(sorted(v) for v in out.values() if len(v)>1)
def load_packets():
 ps=read(R/'PINS1221.json')['pins'];out=[]
 for p in ps:
  if p['path'].endswith('cd1186/inputs/eye_cached.json') or re.search(r'Eye_PFX(?:WORD|COUNT)7_parent[0-3]\.json$',p['path']):
   assert pin(p['path'])==p;x=read(p['path']);out.append(('Eye' if p['path'].endswith('eye_cached.json') else Path(p['path']).stem,x.get('ct',x.get('ciphertext'))))
 assert len(out)==9 and out[0][0]=='Eye';return out
class Hit(C.Structure):_fields_=[(k,C.c_int)for k in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
def detect(ct):
 lib=C.CDLL(str(G/'core751.dylib'));lib.discover.argtypes=[C.c_void_p,C.c_void_p,C.c_int];a=(C.c_int*1027)(*sum(ct,[]));h=(Hit*4096)();n=lib.discover(a,h,4096);assert 0<=n<4096
 return [{k:getattr(h[j],k)for k in ['i','j','s','t','u','v','d','n','rich','literal']} for j in range(n)]
def conflicts(a,b):return [dict(offsets=[i,j],left=[a[i],a[j]],right=[b[i],b[j]]) for i in range(len(a)) for j in range(i+1,len(a)) if (a[i]==a[j])!=(b[i]==b[j])]
def spans(a,b):
 out=[]
 for s in range(len(a)):
  f={};r={};e=s
  while e<len(a):
   x,y=a[e],b[e]
   if (x in f and f[x]!=y)or(y in r and r[y]!=x):break
   f[x]=y;r[y]=x;e+=1
  if s==0 or pattern(a[s-1:e])!=pattern(b[s-1:e]):out.append([s,e])
 return out

def freeze():
 clock('stage1_freeze');dump('SPANAUDIT_FREEZE1221',dict(utc=utc(),code=pin(Path(__file__)),models=pin(ROOT/'scripts/cs1221_models.py'),pins=pin(R/'PINS1221.json'),Eye_parses=0,keep_rule='At each frozen pair alignment enumerate ALL offset-pair equality-pattern conflicts in34cells. Shifts-3..3 are diagnostic only: never select alignment from Eye. Within each original copy group take the union of every CLOSED conflict interval [i,j] (violating endpoints and all cells bounded by them). Drop group copy ties at precisely those offsets; retain every other original copy offset. Retain S1 opening and E1/W1 mask ties unchanged. No new ties, maps, charts, resets or letters inferred. Kept intervals must have exact fixed-bijection glyph patterns; a retained cell does not prove equal plaintext. Near-copy variant cells are named by group/offset. Sound root/solver copy maps use only offsets whose required previous plaintext histories are also tied, never bridge variant cells.',classification='MISALIGNED if another frozen shift has full34isomorphism and the frozen alignment does not; otherwise INTERIOR if a conflicting endpoint is inside a same-pair/same-offset core751passage; otherwise OVERRUN if all conflicts touch cells outside such a certified passage. Mixed cases reported separately. No alignment correction based on the diagnostic scan.',span_definition='Report all inclusion-maximal bijective intervals within frozen34window, and full physical-overlap maximal intervals after opening cuts, for each relative target shift-3..3. Starts zero-based framed cells, end exclusive.',seeds=list(range(1221100000,1221100200)),plants=200,synthetic_design_rotation='Cycle six1219designs; 100EN100FI; old full S2source',scope='Ciphertext-only audit of Eye/8sealedparents plus legal1219contrasts; no key/letter fitting or recovery. Prior all-nine geometry and1219counterexample disclosed.'))
 checkpoint('stage1 push span audit code and exact keep rule before Eye')

def main():
 clock('stage1_audit');pushed('SPANAUDIT_FREEZE1221');z=run(['clang++','-O2','-std=c++17','-dynamiclib','scripts/m61_core751.cpp','-o',str(G/'core751.dylib')],'compile_core751');assert z['code']==0
 packets=load_packets();audit=[];eye_hits=None;drop={0:set(),3:set()};defects=[]
 names,F,E=geometry();sk=read(ROOT/'results/skelr_1205_20261108/SKELETON1205.json');facts=[]
 for lev in ('S1','S2'):
  for j,cl in enumerate(sk['levels'][lev]):
   if all(t<49 for b,t in cl):source='opening/fork' if cl in sk['levels']['S1'] else 'E1/W1mask'
   else:source='Inherited1183hypothesized34cell map passage; core751certification checked independently below'
   facts.append(dict(level=lev,class_index=j,cells=cl,source=source,length=1,starts=cl,offsets=[t-ALIGN[b] for b,t in cl] if source.startswith('Inherited') else []))
 dump('TIE_PROVENANCE1221',dict(classes=facts,source_pins=sk['public_fact_sources']))
 for pname,ct in packets:
  clock('audit:'+pname);hits=detect(ct);rows=[]
  if pname=='Eye':eye_hits=hits
  for a,s,b,t,n in COPIES:
   shifts=[];bad=conflicts(ct[a][s:s+n],ct[b][t:t+n]);relevant=[h for h in hits if (h['i'],h['j'],h['d'])==(a,b,t-s)]
   for shift in range(-3,4):
    u=t+shift;left=ct[a][s:s+n];right=ct[b][u:u+n];v=conflicts(left,right);wins=spans(left,right)
    cuts=[max((F[min(i,j),max(i,j)] for i in range(j)),default=0) for j in range(9)];d=u-s;lo=max(cuts[a],cuts[b]-d);hi=min(L[a],L[b]-d);full=spans(ct[a][lo:hi],ct[b][lo+d:hi+d])
    shifts.append(dict(shift=shift,source_start=s,target_start=u,length=n,violations=v,maximal_window_spans=wins,longest=max(e-q for q,e in wins),maximal_physical_spans=[[lo+q,lo+e,lo+d+q,lo+d+e]for q,e in full if lo+q<s+n and lo+e>s]))
   for v in bad:
    v['endpoint_locations']=[dict(offset=o,border=o in (0,33),inside_core751=[h for h in relevant if h['s']<=s+o<h['t']])for o in v['offsets']]
   interior=any(q['inside_core751'] for v in bad for q in v['endpoint_locations']);mis=bool(bad)and any(x['longest']==34 for x in shifts if x['shift'])
   cls='EXACT' if not bad else 'MISALIGNED' if mis else 'INTERIOR' if interior else 'OVERRUN'
   if pname=='Eye' and bad:
    group=0 if a<3 else 3
    for v in bad:drop[group].update(range(v['offsets'][0],v['offsets'][1]+1))
    defects.append(dict(bodies=[a,b],classification=cls,violating_pairs=len(bad),violating_offsets=sorted(set(sum([v['offsets']for v in bad],[])))))
   rows.append(dict(bodies=[a,b],source_start=s,target_start=t,offset=t-s,length=n,source_fact='Inherited1183whole-copy hypothesis, not itself a core751passage',certified_passages=relevant,classification=cls,conflicts=bad,shifts=shifts))
  path=G/f'outputs/audit_{pname}.json';write(path,dict(packet=pname,core751=hits,windows=rows));audit.append(dict(packet=pname,artifact=pin(path),windows=18,nonisomorphic=sum(bool(x['conflicts'])for x in rows),violating_pairs=sum(len(x['conflicts'])for x in rows)))
 dump('CORE7511221',dict(hits=eye_hits,source=pin(ROOT/'scripts/m61_core751.cpp'),qualification='Each passage is individually certified; inconsistent overlap unions are never merged into a permutation. MAPW_SIDES prevents treating ciphertext isomorphs as proof of literal plaintext copies.'))
 # Unchanged full S2 plants MUST be legal under the original charted construction.
 proofs=[];ds=designs()[:6];books=read(R/'SOURCES1221.json')['books']
 for j in range(200):
  heartbeat('audit_plant');lang=('EN','FI')[j%2];book=next(x['book'] for x in books if x['language']==lang and x['role']=='panel');d=ds[j%6];pt,_=source_packet(lang,1221100000+j,book=book,full=True);k,sigma=draw(1221110000+j,d);ct=encode(d,k,sigma,pt)
  assert replay(d,k,sigma,pt)==ct
  violations=sum(bool(conflicts(ct[a][s:s+n],ct[b][t:t+n]))for a,s,b,t,n in COPIES);assert violations==0,'BUILDER_ERROR';proofs.append(violations)
 contrasts=[]
 for d in ds:
  controls=read(ROOT/('results/isocopy_1219_20261109/CONTROLS1219_'+d['name']+'.json'))
  for j,c in enumerate(controls['contrasts']):
   p=ROOT/c['packet']['path'];assert pin(p)==c['packet'];ct=read(p)['ct'];v=sum(bool(conflicts(ct[a][s:s+n],ct[b][t:t+n])) for a,s,b,t,n in COPIES);assert v==0;contrasts.append(dict(design=d['name'],case=j,violations=v,packet=pin(p)))
 keep={str(g):sorted(set(range(34))-drop[g])for g in (0,3)};edges=[(cl[0],v)for cl in sk['levels']['S2'] if all(t<49 for b,t in cl)for v in cl[1:]]
 for group in (list(range(3)),list(range(3,9))):
  for off in keep[str(group[0])]:
   for b in group[1:]:edges.append(((group[0],ALIGN[group[0]]+off),(b,ALIGN[b]+off)))
 ties=classes(edges);newrank=sum(len(c)-1 for c in ties);oldrank=sum(len(c)-1 for c in sk['levels']['S2']);sp={}
 for g in (0,3):
  vals=keep[str(g)];sp[str(g)]=[[k,k+len(list(v))]for _,gg in itertools.groupby(enumerate(vals),lambda kv:kv[1]-kv[0]) for v in [[x[1]for x in gg]] for k in [v[0]]]
 skeleton=dict(name='SKELETON1221',alias='S2c',utc=utc(),levels=dict(S1=sk['levels']['S1'],S2c=ties),kept_offsets=keep,spans=sp,variant_offsets={str(g):sorted(drop[g])for g in (0,3)},variant_names={str(g):['V'+str(g)+'_'+str(o)for o in sorted(drop[g])]for g in (0,3)},old_equality_rank=oldrank,equality_rank=newrank,ties_lost=oldrank-newrank,copy_generators_kept=2*len(keep['0'])+5*len(keep['3']),opening_generators=109,mask_generators=17,freeze=pin(R/'SPANAUDIT_FREEZE1221.json'),no_new_resets=True,assumption='Remaining equal-plaintext ties are a reduced model hypothesis only; ciphertext isomorphism alone does not imply plaintext equality.')
 dump('SKELETON1221',skeleton)
 history=[]
 for folder,name in [('carrygate_1212_20261108','DEATH_CERTIFICATES1212.json'),('atlascarry_1217_20261109','DEATH_CERTIFICATES1217.json'),('isocopy_1219_20261109','COPY_CERTIFICATES1219.json')]:
  p=ROOT/'results'/folder/name
  if p.exists():
   x=read(p);out=G/'outputs'/('history_'+name);write(out,x);history.append(dict(receipt=pin(p),top_keys=list(x),rows=len(x.get('rows',[])),note='Original whole-copyS2 necessary obstruction;1219certificates prove this directly. Earlier hosts with time-varying or different-clock emissions need their own laws, so not automatically causally explained.'))
 dump('SPANAUDIT1221',dict(utc=utc(),packets=audit,defects=defects,plants=200,plant_violations=sum(proofs),legal_contrasts=contrasts,history=history,skeleton=pin(R/'SKELETON1221.json'),classification_counts=dict(collections.Counter(x['classification']for x in defects)),past_UNSATs_directly_explained=24,past_Eye_UNSATs_directly_explained=6,qualification='Direct1219proof covers6Eye+18parentUNSATs.1217/CARRY1212have shared copied histories at different model clocks and are cross-referenced without claiming unsupported necessity. Full laws audited in the tail.'))
 with (ROOT/'notes/COPYSPAN_20261109.md').open('a') as f:f.write('\nStage1: '+str(len(defects))+'/18whole-copy windows fail exact isomorphism. Defect classes '+str(dict(collections.Counter(x['classification']for x in defects)))+'. Frozen conservative interval-deletion rule keeps offsets '+str(keep)+'; equality rank '+str(newrank)+' from364, losing'+str(oldrank-newrank)+'ties. All200fresh oldS2plants and24oldlegal contrasts have0violations. Complete offset/shift tables and certified-passage locations are in the manifest-pinned audit bulk. Remaining ties are hypotheses, never recovered plaintext.\n')
 checkpoint('stage1 ciphertext audit and corrected S2c skeleton')
if __name__=='__main__':{'freeze':freeze,'audit':main}[sys.argv[1]]()
