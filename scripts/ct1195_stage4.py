"""Frozen Eye prefix legality census, never treating a cap as a proof."""
from ct1195_common import *
from ct1195_controls import prefix_crib
from ct1195_tree import candidates,run_tree

def summarize(case):
 levels=[]
 for d in case['levels']:
  rr=d['rows'];cc=collections.Counter(v['status'] for v in rr);times=[v['seconds'] for v in rr];unrun=len(d['prefixes'])-len(rr);sat=cc['SAT'];nonref=cc['SAT']+cc['CAPPED'];levels.append(dict(depth=d['depth'],total_prefixes=27**d['depth'],expanded_prefixes=len(d['prefixes']),proved_dead_by_ancestor=27**d['depth']-len(d['prefixes']),evaluated=len(rr),UNSAT=cc['UNSAT'],SAT=sat,CAPPED=cc['CAPPED'],unrun=unrun,nonrefuted_evaluated=nonref,legal_prefix_bounds=[sat,sat+cc['CAPPED']+unrun],exact_survivors=sat if not cc['CAPPED'] and not unrun else None,RESOLVED=not cc['CAPPED'] and not unrun,median_seconds=statistics.median(times) if times else None,max_seconds=max(times) if times else None))
 return dict(tag=case['tag'],seconds=case['seconds'],levels=levels)

def census(budget,extension=False):
 clock('census_extension_start' if extension else 'stage4_census_start',budget=budget)
 path=G/'outputs/census_state.json';cases=read(path)['cases'];settings=read(R/'FREEZE1195.json')['census'];tick=time.monotonic();initial=[c['seconds'] for c in cases];limit=budget/5
 targets=[min(24,(c['levels'][-1]['depth']+(len(c['levels'][-1]['rows'])==len(c['levels'][-1]['prefixes']))) if c['levels'] else 1) for c in cases] if extension else [settings['max_depth']]*5
 while True:
  progress=False
  for i,c in enumerate(cases):
   if time.monotonic()-tick+settings['cap']+.5>budget:break
   if c['seconds']-initial[i]+settings['cap']+.5>limit:continue
   if not c['levels']:c['levels'].append(dict(depth=1,prefixes=[list(p) for p in candidates([()])],rows=[]))
   lev=c['levels'][-1]
   if len(lev['rows'])==len(lev['prefixes']):
    surv=[v['prefix'] for v in lev['rows'] if v['status']!='UNSAT']
    if not surv:continue
    if lev['depth']>=targets[i]:continue
    lev=dict(depth=lev['depth']+1,prefixes=[list(p) for p in candidates([tuple(p) for p in surv])],rows=[]);c['levels'].append(lev)
   z=len(lev['rows']);p=lev['prefixes'][z];tag=f'census_{c["tag"]}_d{lev["depth"]}_{z}';r=call(dict(model=host('LP'),ct=c['ct'],crib=prefix_crib(c['ct'],p),engine='A',lookahead=2),settings['cap'],tag);c['seconds']+=r['monitor']['seconds'];lev['rows'].append(dict(prefix=p,status=r['status'],seconds=r['monitor']['seconds'],output=r['output'],seal=f'SEAL_{tag}.json'));progress=True
   if r['status']=='SAT':
    from ct1195_stage5 import score_sat
    lev['rows'][-1]['A27v3']=score_sat(r,tag,c['ct'])
  write(path,dict(cases=cases));summary=[summarize(c) for c in cases];excluded=any(l['RESOLVED'] and l['exact_survivors']==0 for l in summary[0]['levels']);nullkeep=all(any(l['nonrefuted_evaluated'] for l in c['levels']) and not any(l['RESOLVED'] and l['exact_survivors']==0 for l in c['levels']) for c in summary[1:]);out=dict(route='EXHAUSTIVE_PREFIX_LEGALITY_CENSUS',beam=False,cases=summary,excluded_depths=[l['depth'] for l in summary[0]['levels'] if l['RESOLVED'] and l['exact_survivors']==0],nulls_keep_nonrefuted_prefixes=nullkeep,null_survival_is_proved=all(any(l['SAT'] for l in c['levels']) for c in summary[1:]),label='LP_OPENING_EXCLUDED1195' if excluded and nullkeep else 'INDETERMINATE',restriction='Only this binary LP host and framing. Caps and unrun nodes are unresolved; nonrefuted is not proved satisfiable. Exact counts only at RESOLVED depths.',readable=any(v.get('A27v3',{}).get('accepted_v3',False) for c in cases for l in c['levels'] for v in l['rows']),bulk_state=pin(path));write(R/'CENSUS1195.json',out)
  if not progress or time.monotonic()-tick+settings['cap']+.5>budget:break
 clock('census_extension_complete' if extension else 'stage4_census_complete',seconds=time.monotonic()-tick)
 checkpoint('census extension checkpoint' if extension else 'stage4 frozen Eye prefix census and four equal-budget parent nulls')

def import_packets():
 raw=(ROOT/'generated/m101_1175/inputs/eye_once.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;ct=json.loads(raw)['ciphertext'];assert list(map(len,ct))==L;write(G/'inputs/eye1195.json',dict(ct=ct));ip=G/'inputs/eye_parent_build.json';op=G/'outputs/eye_parent_build.json';write(ip,dict(parent=ct));assert child('scripts/ct1195_stage4.py',['parents',ip,op],240,'eye_parents')['reason']=='EXIT';nn=read(op)
 cases=[dict(tag='Eye',ct=ct,seconds=0,levels=[])]+[dict(tag=f'null{i}',ct=n['ciphertext'],seconds=0,levels=[]) for i,n in enumerate(nn['nulls'])];write(G/'outputs/census_state.json',dict(cases=cases));write(R/'EYE_IMPORT1195.json',dict(after_pushed_freeze=True,source_sha256=SHA,packet=pin(G/'inputs/eye1195.json'),nulls=pin(op),certificates=[n['certificate'] for n in nn['nulls']]))

def main():
 clock('stage4_start');gate=read(R/'OWNER_GATE1195.json');route='GATED_TREE' if gate['status']=='PASS' else 'PREFIX_CENSUS'
 write(R/'FREEZE1195.json',dict(before_Eye_bytes=True,route=route,gate=pin(R/'OWNER_GATE1195.json'),pilot=pin(R/'PILOT1195.json'),census=dict(cap=5,engine='A',step=1,max_depth=24,budget_total=2700,budget_each=540,beam=False,order=pin(R/'LETTER_ORDER1195.json'),rule='Expand all27children in frozen order. Only proved UNSAT prunes. Round-robin Eye and four nulls, equal monitored solver-time budgets. A depth with caps or unrun nodes is not RESOLVED. LP_OPENING_EXCLUDED1195 requires resolved Eye death and nonrefuted tested null prefixes, with no proved null death; capped null survivors remain explicitly unproved. Initial45minutes maximum; absorbing tail continues the next depth, preserving every row.'),tree=pin(R/'TREE_FREEZE1195.json') if (R/'TREE_FREEZE1195.json').exists() else None,packet_sha256_metadata_only=SHA,readonly_input='generated/m101_1175/inputs/eye_once.json',parent_null='Inherited strict body-wise block shuffles preserve first49of E1/W1, shared24opening and detectedisomorph windows, perbodyhistograms and borders; seeded replay before solver. No solver-conditioned selection.',code=[pin(ROOT/f'scripts/ct1195_{n}.py') for n in ('common','driver','tree','stage4','null','controls','limit')]))
 checkpoint('FREEZE1195 before any Eye bytes exact legality fallback scope caps equal null budgets')
 import_packets()
 if route=='GATED_TREE':
  st=read(R/'TREE_FREEZE1195.json')['settings'];cases=read(G/'outputs/census_state.json')['cases'];rows=[]
  for c in cases:rows.append(dict(tag=c['tag'],tree=run_tree(c['ct'],'Eye_tree_'+c['tag'],st,600)))
  write(R/'EYE_TREE1195.json',dict(rows=rows));checkpoint('stage4 one frozen gated Eye tree plus four parent nulls')
 else:census(2700)

if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='parents':
  from ct1195_null import parent_null
  x=read(sys.argv[2]);nn=[]
  for i in range(4):
   a=parent_null(x['parent'],1195300000+i);b=parent_null(x['parent'],1195300000+i);assert a==b and a['status']=='PASS';assert a['ciphertext'][0][:24]==x['parent'][0][:24] and a['ciphertext'][1][:24]==x['parent'][1][:24] and a['ciphertext'][2][:24]==x['parent'][2][:24];nn.append(a)
  write(sys.argv[3],dict(nulls=nn,seed_replayed=True))
 elif len(sys.argv)>1 and sys.argv[1]=='extend':census(float(sys.argv[2]),True)
 else:main()
