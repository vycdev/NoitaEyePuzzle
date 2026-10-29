#!/usr/bin/env python3
from study import *
from definition_export import export
import sys
levels=('C0','C1','C2'); specs=[('original',n,l,322002000+i) for i,(n,l) in enumerate([(4,4),(4,6),(5,6),(5,8),(6,8),(6,10)])]+[('fresh',6,8,331100000+i) for i in range(6)]
def name(kind,seed,mode):return f'{kind}_{seed}_{mode}'
def compare_def(p):
 x=export(p['n'],p['l'],p['seed']);assert x['deck']==list(p['deck']) and x['actions']==[list(y) for y in p['actions']] and x['words']==p['words'] and x['reads']==[0,2] and x['shuffle']==[(i+1)%p['n'] for i in range(p['n'])] and x['cribs']==[list(y) for y in cribs(p['l'])]
def seal(files):return {str(p.relative_to(R)):{'sha256':sha(p),'bytes':p.stat().st_size} for p in files}
def minacc(s,p):
 m=len(set(sum(p['cipher'],[])));off=m+2*p['n'];target=sum(p['words'],[])
 return min(sum(a==b for a,b in zip(x[off:],target))/len(target) for x in s) if s else None
if __name__=='__main__':
 assert json.loads((R/'FINAL_GATE.json').read_text())['status']=='PASS'
 stamp('freeze')
 files=[R/x for x in ('oracle.py','study.py','gate.py','definition_export.py','run.py','FINAL_GATE.json','PILOT.json','VALIDATION.json')]
 pred=R.parent/'equality_crib_sat_rung_20261029';files += [pred/'experiment.py',pred/'encoding308.py']
 dump(R/'FREEZE.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'code':{str(x):sha(x) for x in files},'specs':specs,'levels':{'original':list(levels),'fresh':['C1']},'cap':4096,'seconds':120,'forecast':json.loads((R/'FINAL_GATE.json').read_text())['forecast_seconds_2x']})
 allp=[];allphys=[]
 for kind,n,l,seed in specs:
  for mode in ('K0','LF4'):
   stamp(f'physical begin {kind} {seed} {mode}');p=packet(n,l,seed,mode);compare_def(p);ph=phys(p);ph.pop('seconds');nam=name(kind,seed,mode);pp=G/(nam+'_packet.json');pf=G/(nam+'_physical.json');dump(pp,p);dump(pf,ph)
   assert set(map(tuple,ph['sets']['C2'])) <= set(map(tuple,ph['sets']['C1'])) <= set(map(tuple,ph['sets']['C0']))
   allp.append(pp);allphys.append(pf);stamp(f'physical checkpoint {nam}')
 dump(R/'PHYSICAL_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':seal(allp+allphys)})
 stamp('physical sets sealed; CNF start')
 rows=[];satfiles=[]
 for kind,n,l,seed in specs:
  for mode in ('K0','LF4'):
   nam=name(kind,seed,mode);p=json.loads((G/(nam+'_packet.json')).read_text());ph=json.loads((G/(nam+'_physical.json')).read_text())
   for lev in (levels if kind=='original' else ('C1',)):
    stamp(f'CNF begin {nam} {lev}');ss,status,sec=sat(n,p['cipher'],mode,lev,p['words'],120,4096);physicalset={tuple(x) for x in ph['sets'][lev]};invalid=sum(not semantic(p,lev,x) for x in ss);extra=len(ss-physicalset);missing=len(physicalset-ss) if status=='EXHAUSTED' else None
    row={'kind':kind,'seed':seed,'n':n,'A':2,'l':l,'mode':mode,'level':lev,'raw':ph['raw'][lev],'projected':len(physicalset),'legal_keys':ph['total'],'sat_count':len(ss),'status':status,'extra':extra,'missing':missing,'invalid':invalid,'minimum_agreement':minacc(physicalset,p),'sat_seconds':sec}
    sf=G/(nam+'_'+lev+'_sat.json');dump(sf,{'status':status,'classes':sortedsets(ss)});satfiles.append(sf);rows.append(row);dump(R/'COMPARISON_CHECKPOINT.json',rows);stamp(f'CNF checkpoint {nam} {lev} {status}')
 verdict='INCOMPLETE' if any(r['status']!='EXHAUSTED' for r in rows) else ('DISCREPANCY' if any(r['extra'] or r['missing'] or r['invalid'] for r in rows) else 'EXACT_AGREEMENT')
 dump(R/'COMPARISON.json',{'verdict':verdict,'rows':rows});dump(R/'NEW_STUDY_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':seal(allp+allphys+satfiles+[R/'COMPARISON.json',R/'PHYSICAL_SEAL.json',R/'FREEZE.json'])})
 # Complete report for the independent study, sealed before historical access.
 note=R.parent.parent/'notes'/'UNKNOWN_TEXT_FIBRES_INDEPENDENT_REDTEAM_20261029.md'
 counts={mode:{lev:[r['projected'] for r in rows if r['kind']=='original' and r['mode']==mode and r['level']==lev] for lev in levels} for mode in ('K0','LF4')}
 fresh={mode:[r['projected'] for r in rows if r['kind']=='fresh' and r['mode']==mode] for mode in ('K0','LF4')}
 lines=['# Independent unknown-text fibres — October 29, 2026','',f'**{verdict}**: {len(rows)} complete-set outputs; {sum(r["status"]=="EXHAUSTED" for r in rows)} SAT-exhausted; {sum(r["extra"]+r["invalid"]+(r["missing"] or 0) for r in rows)} mismatches. Synthetic only; no readable Eye text appeared or was sought.','',f'Original projected vectors: `{json.dumps(counts,sort_keys=True)}`. Fresh C1 projected vectors: `{json.dumps(fresh,sort_keys=True)}`. Raw multiplicities, minimum named-plaintext agreement and individual solver statuses appear in [comparison](../results/unknown_text_fibres_independent_redteam_20261029/COMPARISON.json).','','K0 guard-zero follows because legal T maps every bank site away from the just-emitted symbol’s next position under the +1 gather. LF4 can read a different site; the explicit active witness and 19,200 N4 key/word/reader checks are in [validation](../results/unknown_text_fibres_independent_redteam_20261029/VALIDATION.json). Initial positions of observed card names, complete named actions, and complete named plaintext form each projection; only absent card names are quotiented.','',f'The repeated development gate, including physical/SAT N6 pilot and 2x forecast, passed: [gate](../results/unknown_text_fibres_independent_redteam_20261029/FINAL_GATE.json). The 4,096-class and 120-second whole-case limits yield INCOMPLETE if reached; solver exhaustion has no independent proof certificate. The physically exhaustive enumerator is a separate finite oracle.','', 'The physical sets and packets were sealed before CNF comparison; [independent study seal](../results/unknown_text_fibres_independent_redteam_20261029/NEW_STUDY_SEAL.json) was written before any historical outcome access. This is finite counting capability, not cipher identification, a recovery gate, or a claim about Eye plaintext.']
 note.write_text('\n'.join(lines)+'\n');dump(R/'PRE_HISTORICAL_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'note_sha256':sha(note),'study_seal_sha256':sha(R/'NEW_STUDY_SEAL.json')});stamp('complete independent report sealed; historical comparison permitted')
 print('VERDICT',verdict, 'COUNTS',json.dumps(counts),'FRESH',json.dumps(fresh),flush=True)
