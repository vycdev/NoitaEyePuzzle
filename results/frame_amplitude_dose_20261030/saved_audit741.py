"""Saved-row-only independent physical trace and joint descriptive cross-tab."""
from common741 import *
from second741 import inverse

def trace(k,w):
 n=83;A=k.get('A',len(k.get('read',[])));pos=inverse(k['deck']);out=[];u=0;hist=[0,0,0];debt=list(range(n));pending=[-1]*k.get('d',0)
 for x in w:
  a=k['letter_map'][x] if k.get('kind')=='CAGE' else x;out.append(dict(D=inverse(pos),a=a))
  if k.get('kind')!='CAGE':
   old=pending[0] if k['d'] else a;back=inverse(k['S'] if old<0 else k['actions'][old]);pos=[back[p] for p in pos];pending=(pending[1:]+[a]) if k['d'] else [];continue
  back=list(range(n))
  if k['law']=='FRAME_PRODUCT':
   if a==0:back=debt;debt=list(range(n))
   else:
    ip=inverse(k['P'][a]);debt=[ip[v] for v in debt]
  elif k['law']=='FRAME_SUM':
   u=(u+a)%3
   if a==0:back=inverse(k['T'][u]);u=0
  elif k['law']=='SUFFIX_SHUTTER':
   if a==0:back=inverse(k['T'][(hist[0]+2*hist[1]+hist[2])%3])
   hist=hist[1:]+[a]
  else:raise AssertionError(k['law'])
  pos=[back[(p-32)%n] for p in pos]
 return out

def run():
 clock('saved_anatomy_independent_before');old=list(rows(G/'saved_anatomy.jsonl'));by={(r['id'],r['trial']):r for r in old};checked=0
 for p in rows(G/'saved739_packets.jsonl'):
  if (p['id'],p['trial']) not in by:continue
  tt=[trace(p['key'],w) for w in p['pt']];r=by[p['id'],p['trial']];cats={c:[0]*64 for c in r['categories']}
  for i,j in itertools.combinations(range(9),2):
   d=next(t for t,(a,b) in enumerate(zip(p['S'][i],p['S'][j])) if a!=b)
   for lag in range(1,min(65,len(p['S'][i])-d,len(p['S'][j])-d)):
    t=d+lag
    if p['S'][i][t]!=p['S'][j][t]:continue
    ci=any(z['a']==0 for z in tt[i][d:t]);cj=any(z['a']==0 for z in tt[j][d:t]);c='neither_closed' if not ci and not cj else 'one_closed' if ci!=cj else 'both_closed_merged' if tt[i][t]['D']==tt[j][t]['D'] else 'both_closed_distinct';cats[c][lag-1]+=1
  assert cats==r['categories'],(p['id'],p['trial']);checked+=1
 cross={}
 for a in sorted(set(r['id'] for r in old)):
  v=[r for r in old if r['id']==a];bounds=sorted(r['share'] for r in v);cuts=[bounds[15],bounds[31],bounds[47]];out=[]
  for lang in ('en','fi'):
   for quart in range(4):
    q=[r for r in v if r['language']==lang and sum(r['share']>c for c in cuts)==quart]
    out.append(dict(language=lang,share_quartile=quart+1,n=len(q),share_bounds=cuts,categories={c:[sum(sum(r['categories'][c][lo:hi]) for r in q) for lo,hi in BINS] for c in v[0]['categories']}))
  cross[a]=out
 save('SAVED_ANATOMY_AUDIT.json',dict(status='PASS',saved_groups_independently_physically_traced=checked,new_blocks=0,joint_language_share_bins=cross,quartiles='pooled arm-specific source-weighted delimiter-share quartile cutpoints; ties kept together; n may differ',table_status='DESCRIPTIVE before first new source block'))
 clock('saved_anatomy_independent_checkpoint')
if __name__=='__main__':run()
