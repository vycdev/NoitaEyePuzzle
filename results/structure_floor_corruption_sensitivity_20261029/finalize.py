import json,collections,statistics,sys
from scipy.stats import beta
import study as S

def validate(obs,packets):
 by={q['trial']:q for q in packets}; assert len(obs)==len(by)*5
 assert len({(v['trial'],tuple(v['quota'])) for v in obs})==len(obs)
 for v in obs:
  q=by[v['trial']];H=q['H'];n,d=v['quota'];assert (n,d) in S.Q and v['M']==len(H) and v['selected']==len(H)*n//d
  assert v['order']==S.shuffle(v['trial'],len(H))[:v['selected']] and [e['id'] for e in v['log']]==v['order']
  x=[s[:] for s in q['S']];cuts=[max(S.C.lcp(s,t) for j,t in enumerate(q['S']) if i!=j) for i,s in enumerate(q['S'])]
  for e in v['log']:
   h=H[e['id']];before=S.valid(x,h)
   assert (e['status']=='already_broken' and not before) or (e['status'] in ('UNBREAKABLE','broken') and before)
   for j,t,old,new in e['edits']:
    assert j==h['j'] and h['other_start']<=t<h['other_end'] and t>=cuts[j] and x[j][t]==old and 0<=new<83 and new!=old
    x[j][t]=new
   if e['status']=='broken':assert e['edits'] and not S.valid(x,h)
   else:assert not e['edits']
  assert x==v['S'] and v['doubles']==S.double_count(x) and v['edits']==sum(len(e['edits']) for e in v['log'])
  broken=[i for i,h in enumerate(H) if not S.valid(x,h)];assert broken==v['broken_original'] and all(e['final_broken']==(e['id'] in broken) for e in v['log'])
  assert all(S.valid(x,h) for h in v['H'])
  if n==0:assert x==q['S'] and not v['log']
  assert v['score']==S.C.structure_count(x,v['H']) or v['score']['closure_status']=='UNKNOWN'
 return True

def tables(obs):
 out={};names=list(S.C.FLOORS)+['joint'];base={v['trial']:v for v in obs if v['quota']==[0,1]}
 for lang in ('pooled','en','fi'):
  out[lang]={}
  for quota in S.Q:
   a=[v for v in obs if v['quota']==list(quota) and (lang=='pooled' or v['language']==lang)];assert a
   metrics={}
   for k in names:
    f=lambda v: v['score']['joint'] if k=='joint' else v['score']['hits'][k]
    vals=[f(v) for v in a];yes=vals.count(True);unknown=vals.count(None);N=len(vals)-unknown
    lo=0 if not yes else float(beta.ppf(.025,yes,N-yes+1));hi=1 if yes==N else float(beta.ppf(.975,yes+1,N-yes))
    metrics[k]={'hit':yes,'valid':N,'unknown':unknown,'interval95':[lo,hi],'gain':sum(f(base[v['trial']]) is False and f(v) is True for v in a),'loss':sum(f(base[v['trial']]) is True and f(v) is False for v in a)}
   def dist(xs):
    xs=[x for x in xs if x is not None]
    return {'min':min(xs),'median':statistics.median(xs),'max':max(xs)} if xs else None
   out[lang][f'{quota[0]}/{quota[1]}']={'n':len(a),'items':metrics,'selected_fraction_broken':dist([sum(e['final_broken'] for e in v['log'])/v['selected'] if v['selected'] else None for v in a]),'original_fraction_broken':dist([len(v['broken_original'])/v['M'] if v['M'] else 0 for v in a]),'edits':dist([v['edits'] for v in a]),'unbreakable':sum(e['status']=='UNBREAKABLE' for v in a for e in v['log']),'doubles':sum(v['doubles'] for v in a)}
 return out
if __name__=='__main__':
 tag=sys.argv[1];z=S.rows(S.G/(tag+'_observations.jsonl'));q=S.prepare_packets();ids={v['trial'] for v in z};q=[p for p in q if p['trial'] in ids];validate(z,q);S.dump(S.G/(tag+'_tables.json'),tables(z));print('finalizer PASS',len(z))
