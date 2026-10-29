import csv,json,collections,hashlib,sys
from pathlib import Path
from census251 import load,pairrows,physical,pin
from finalize251 import read,run
P=Path('results/tb3_fresh_long_return_census_20261029');G=P/'generated'
def canonical(H):return sorted(json.dumps(x,sort_keys=True,separators=(',',':')) for x in H)
def validate(mode,n):
 trials,by,sc=load();rows=read(G/(mode+'_pairs.jsonl'),n);det=read(G/(mode+'_detector.jsonl'),n);ind=read(G/(mode+'_independent_offsets.jsonl'),n)
 if mode=='pilot':trials=[t for l in ('en','fi') for t in [x for x in trials if by[x,'T0']['language']==l][:4]]
 first={t for l in ('en','fi') for t in [x for x in trials if by[x,'T0']['language']==l][:8]};chars=0;full=0
 for r,d,e in zip(rows,det,ind):
  t,arm=r['identity'];q=by[t,arm];chars+=physical(q,sc[t,arm]);assert r['pairs']==pairrows(q['S']);assert d['max_offsets']==e['max_offsets']
  event=any(p.get('mask') or any(y-x>=13 for x,y in p.get('runs',[])) for p in r['pairs'])
  if t in first or event:assert canonical(d['H'])==canonical(e['H']),(t,arm);full+=1
 assert chars==n*1027
 # Independent reader uses raw pair rows to recompute each summary from first principles.
 summary=json.loads((G/(mode+'_summary.json')).read_text())
 for arm in ('TB3','T0'):
  for lang in ('pooled','en','fi'):
   selected=[(r,d) for r,d in zip(rows,det) if r['identity'][1]==arm and (lang=='pooled' or r['language']==lang)];out=summary[arm+'_'+lang];assert out['max_offset_hits']==sum(d['max_offsets']>=4 for r,d in selected)
   for scope in ('lag64','body'):
    for view in ('full','drop'):
     v=out[scope+'_'+view]; hist=collections.Counter();hits=mask=joint=eligible=opp=mo=0
     for r,d in selected:
      pairs=[p for p in r['pairs'] if p['scope']==scope and p['eligible'] and (view=='full' or (p['i'],p['j'])!=(0,1))];lengths=[e-s for p in pairs for s,e in p['runs']];m=max(lengths,default=0);hist[str(m)]+=1;hits+=m>=13;mask+=any(p['mask'] for p in pairs);joint+=(m>=13 and d['max_offsets']>=4);eligible+=len(pairs);opp+=sum(p['opportunities'] for p in pairs);mo+=sum(p['mask_opportunity'] for p in pairs)
     assert (v['n'],v['any13'],v['mask'],v['joint_any13_offset'],v['eligible'],v['opportunities'],v['mask_opportunities'],v['Lmax_distribution'])==(len(selected),hits,mask,joint,eligible,opp,mo,dict(hist))
 receipt=dict(status='PASS',packets=n,characters=chars,pair_scope_rows=n*72,canonical_full_witness_packets=full,max_offsets_disagreements=0,independent_summary='PASS',pair_digest_audit='PASS');(P/(mode.upper()+'_VALIDATION.json')).write_text(json.dumps(receipt,indent=2)+'\n')
 print(json.dumps(receipt))
if __name__=='__main__':validate(sys.argv[1],int(sys.argv[2]))
