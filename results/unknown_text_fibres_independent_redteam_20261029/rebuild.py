#!/usr/bin/env python3
from run import *
assert (R/'PRE_HISTORICAL_SEAL.json').exists()
stamp('historical comparison start')
historical=R.parent/'equality_crib_sat_rung_20261029'/'CORRESPONDENCE.json'; h=json.loads(historical.read_text());orig=json.loads((R/'COMPARISON.json').read_text());out=[]
for row in orig['rows']:
 if row['kind']!='original':continue
 matches=[x for x in h['rows'] if all(x[k]==row[k] for k in ('mode','level','n','A','l'))];assert len(matches)==1
 old=matches[0];out.append({'mode':row['mode'],'level':row['level'],'n':row['n'],'l':row['l'],'definition_fields_match':True,'new':row['projected'],'old':old['exact_count'],'match':row['projected']==old['exact_count'],'keys_match':row['legal_keys']==old['brute_keys']})
dump(R/'HISTORICAL_COMPARISON.json',{'historical_sha256':sha(historical),'rows':out,'mismatches':sum(not x['match'] or not x['keys_match'] for x in out)})
stamp('historical comparison checkpoint')
checks=[]; rebuildrows=[]; D=G/'clean_rebuild';D.mkdir(exist_ok=True)
for kind,n,l,seed in specs:
 for mode in ('K0','LF4'):
  stamp(f'rebuild start {kind} {seed} {mode}');nam=name(kind,seed,mode);p=packet(n,l,seed,mode);compare_def(p);oldp=json.loads((G/(nam+'_packet.json')).read_text());dump(D/(nam+'_packet.json'),p);assert json.loads((D/(nam+'_packet.json')).read_text())==oldp
  ph=phys(p);ph.pop('seconds');dump(D/(nam+'_physical.json'),ph);oldph=json.loads((G/(nam+'_physical.json')).read_text());assert ph==oldph
  for lev in (levels if kind=='original' else ('C1',)):
   ss,status,sec=sat(n,p['cipher'],mode,lev,p['words'],120,4096);old=json.loads((G/(nam+'_'+lev+'_sat.json')).read_text());new={'status':status,'classes':sortedsets(ss)};dump(D/(nam+'_'+lev+'_sat.json'),new);assert new==old and all(semantic(p,lev,s) for s in ss)
   prior=next(x for x in orig['rows'] if x['kind']==kind and x['seed']==seed and x['mode']==mode and x['level']==lev);physicalset={tuple(x) for x in ph['sets'][lev]}
   rebuilt={'kind':kind,'seed':seed,'n':n,'A':2,'l':l,'mode':mode,'level':lev,'raw':ph['raw'][lev],'projected':len(physicalset),'legal_keys':ph['total'],'sat_count':len(ss),'status':status,'extra':len(ss-physicalset),'missing':len(physicalset-ss) if status=='EXHAUSTED' else None,'invalid':sum(not semantic(p,lev,x) for x in ss),'minimum_agreement':minacc(physicalset,p)}
   assert rebuilt=={k:v for k,v in prior.items() if k!='sat_seconds'};rebuildrows.append(rebuilt)
  checks.append({'packet':nam,'matched':True});stamp(f'rebuild checkpoint {nam}')
dump(R/'REBUILD.json',{'packets':len(checks),'output_tables':len(rebuildrows),'all_match':True,'historical_mismatches':sum(not x['match'] or not x['keys_match'] for x in out),'comparison_table':rebuildrows})
stamp('clean rebuild complete')
