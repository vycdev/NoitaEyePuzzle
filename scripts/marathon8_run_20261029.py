"""Marathon 8 synthetic-only stage driver. Exactly one child at a time."""
import collections, hashlib, json, math, os, subprocess, sys, time
from pathlib import Path
import marathon8_card_20261029 as C

ROOT, OUT, GEN = C.ROOT, C.OUT, C.GEN

def balanced(base,n):
    en,fi=[],[]
    while len(en)<n//2 or len(fi)<n//2:
        a=en if base%9<3 else fi
        if len(a)<n//2:a.append(base)
        base+=1
    return [x for pair in zip(en,fi) for x in pair]

def run(label,jobs):
    C.checkpoint(label+'_before')
    src,dst=GEN/(label+'_jobs.json'),GEN/(label+'_packets.jsonl')
    src.write_text(json.dumps(jobs)+'\n')
    with (GEN/(label+'_worker.log')).open('w') as log:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1','scripts/marathon8_worker_20261029.cjs',str(src),str(dst)],cwd=ROOT,env=C.env(),stdout=log,stderr=log,check=True,timeout=1800)
    rows=[];groups=collections.defaultdict(list)
    with (GEN/(label+'_scores.jsonl')).open('w') as out, dst.open() as packets:
        for i,line in enumerate(packets):
            q=json.loads(line);assert q['roundtrip_characters']==1027
            s,detail=C.score(q);s.update(id=q['id'],trial=q['trial'],language=q['language'],source_sha=q['source_sha'],key_hash=q['key_hash'])
            rows.append(s);groups[s['id']].append(s);out.write(json.dumps(s)+'\n')
            if i%128==0:print(json.dumps({'label':label,'scored':i,'total':len(jobs)}),flush=True)
    summary={k:C.summarize(v) for k,v in groups.items()}
    C.save(label.upper()+'.json',{'summary':summary,'packets':len(rows),'roundtrip_characters':len(rows)*1027})
    C.checkpoint(label+'_after')
    return rows,summary

def controls():
    jobs=[{'id':law,'trial':t} for t in balanced(85000000,128) for law in ['m8','full','shuffled']]
    rows,s=run('controls',jobs)
    checks={'m8_full_card':s['m8']['pass'],'full_expected_only':bool(s['full']['failed']) and set(s['full']['failed'])<= {'b','T_b'},'shuffled_every_structure_fails':all(x['pass'] is False for x in s['shuffled']['structure'].values())}
    C.save('CONTROL_GATE.json',{'checks':checks,'pass':all(checks.values()),'failures':{k:v['failed'] for k,v in s.items()}})
    print(json.dumps({'controls':checks,'failures':{k:v['failed'] for k,v in s.items()}}),flush=True)

if __name__=='__main__':globals()[sys.argv[1]]()
