"""Frozen, one-worker exact prefix legality power ladder."""
from nf1138_sources import *
CONFIG=[(b,h)for b in [1,3,9]for h in [8,16,24,32,49]]+[(9,'full')]

def freeze():
    clock('stage2_freeze_before');assert read(R/'CONTROLS1138.json')['status']=='PASS'
    write(R/'LADDER_FREEZE1138.json',dict(before_plants=True,model='STABLE_EXTRACT',settings=list(range(4)),configurations=CONFIG,prefix_cap_seconds=60,full_cap_seconds=600,allocation='Absolute quarter-budget setting deadlines including build; all4settings for every call. Prefix first-witness search, full exhaustive key-set search.',arms=['TABLE','TABLE+PASSAGECORE(floor0)'],arm_equivalence='Only the proved unconditional passage floor0 is enabled; both arms have byte-identical constraints and share numerical calls. No nonzero copy premise is imposed.',plant_seeds=[1138100000,1138100001],null_seeds=list(range(1138150000,1138150004)),null_parents=[0,1,0,1],generator='Uniform synthetic A27 with1054copy/opening geometry,1130fixed49rejoin witnesses, free seed-shuffled naming; no source or key redraw.',null_law=pin(ROOT/'scripts/m86_1084_nulls.py'),Hstar='Largest9body horizon where both plants return a physical witness within60seconds. Missing/capped settings cannot establish UNSAT; any returned witness suffices for a positive prefix.',EXCLUSION_POWERED='At least2of4strict nulls UNSAT for all4settings at a tested horizon no larger than Hstar.',FULL_POWERED='Both full-size plant key sets complete and include their planted naming/mechanical setting.',stage2_deadline_seconds=7200,stopping='All15prefixrungs then full. Exact duplicate clipped inputs are reused with output hash. If stage2deadline would be exceeded, remaining calls are NOT_RUN_TIME_LIMIT, never CAPPED or inferred. No Eye import unless either power rule passes.',files=[pin(ROOT/'scripts'/s)for s in ['nf1138_common.py','nf1138_models.py','nf1138_circuit.py','nf1138_sources.py','nf1138_ladder.py']]))
    checkpoint('stage2 freeze synthetic table ladder before generation')
    rel=str((R/'LADDER_FREEZE1138.json').relative_to(ROOT));assert subprocess.check_output(['git','show','origin/main:'+rel])==(R/'LADDER_FREEZE1138.json').read_bytes()

def main():
    freeze();generate();clock('stage2_ladder_before');rows=[];cache={}
    # Horizon-major order guarantees the shared plant/null comparison is known
    # before spending the large full-set enumeration budget.
    configs=[(b,h)for h in [8,16,24,32,49]for b in [1,3,9]]+[(9,'full')]
    cases=[f'plant_{i}'for i in range(2)]+[f'null_{i}'for i in range(4)]
    for b,h in configs:
        for label in cases:
            now=clock('ladder_call_before',label=label,bodies=b,horizon=h)
            cap=600 if h=='full'else 60
            if now+cap+15>7200:
                rows.append(dict(label=label,bodies=b,horizon=h,status='NOT_RUN_TIME_LIMIT',budget=cap));continue
            parent=read(G/f'inputs/{label}.json')['ciphertext'];ct=parent[:b]if h=='full'else[r[:h]for r in parent[:b]]
            signature=hashlib.sha256(json.dumps(ct).encode()).hexdigest()+str(h=='full')
            if signature in cache:
                o,outpath=cache[signature];rec=dict(reused_exact_input=True,output=pin(outpath))
            else:
                call=f'ladder_{label}_{b}_{h}';o=packet(ct,call,cap,first=h!='full');outpath=G/f'outputs/{call}.json';cache[signature]=(o,outpath);rec=dict(reused_exact_input=False,output=pin(outpath))
            row=dict(label=label,bodies=b,horizon=h,status=o['status'],seconds=o['seconds'],conflicts=o['conflicts'],branches=o['branches'],key_families=o['key_families'],complete_key_set=o['complete_key_set'],settings=o['settings'],call=rec,arms=['TABLE','TABLE+PASSAGECORE(floor0)'])
            if h=='full'and label.startswith('plant'):
                p=read(G/f'answers/{label}.json');row['true_naming_member']=any(w['mechanical']==p['key']['mechanical']and all(g<0 or g==p['key']['naming'][origin]for origin,g in enumerate(w['naming']))for w in o['keys'])
            rows.append(row);write(R/'LADDER1138.json',dict(status='RUNNING',rows=rows))
            print(json.dumps(dict(label=label,bodies=b,horizon=h,status=o['status'],seconds=o['seconds'],conflicts=o['conflicts'])),flush=True)
    horizons=[]
    for h in [8,16,24,32,49]:
        pr=[r for r in rows if r['label'].startswith('plant')and r['bodies']==9 and r['horizon']==h]
        if len(pr)==2 and all(r.get('key_families',0)>0 and r['seconds']<=60.1 for r in pr):horizons.append(h)
    H=max(horizons,default=0)
    dead={r['label']for r in rows if r['label'].startswith('null')and r['status']=='UNSAT'and r['horizon']!='full'and r['horizon']<=H}
    fp=[r for r in rows if r['label'].startswith('plant')and r['horizon']=='full']
    full=len(fp)==2 and all(r.get('complete_key_set')and r.get('true_naming_member')for r in fp)
    write(R/'LADDER1138.json',dict(status='COMPLETE'if all(r['status']!='NOT_RUN_TIME_LIMIT'for r in rows)else'STAGE2_TIME_LIMIT',rows=rows,Hstar=H,baseline1136_clocks=16,horizon_gain_clocks=H-16,EXCLUSION_POWERED=len(dead)>=2,FULL_POWERED=full,nulls_dead_at_or_below_Hstar=sorted(dead),arms_formula_identical=True))
    clock('stage2_complete',Hstar=H,EXCLUSION_POWERED=len(dead)>=2,FULL_POWERED=full);checkpoint('stage2 fresh synthetic horizon power results')
if __name__=='__main__':main()
