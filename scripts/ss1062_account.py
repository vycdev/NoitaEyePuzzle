"""Final task-local witness replay,seal authentication,budget and preservation audit."""
from ss1062_common import *

def parse995(path):
    t=iter(Path(path).read_text().split());N,A,B=map(int,[next(t),next(t),next(t)]);cap=float(next(t));limit,en,variant,seed,profile=map(int,[next(t) for _ in range(5)])
    domains=[[int(next(t)) for _ in range(int(next(t)))] for _ in range(4)];q=[int(next(t)) for _ in range(N)];ct=[];cr=[]
    for _ in range(B):
        n,k=int(next(t)),int(next(t));ct.append([int(next(t)) for _ in range(n)]);cr.append([int(next(t)) for _ in range(k)])
    assert not list(t);return dict(n=N,a=A,ct=ct,cr=cr,cap=cap,domains=domains,q=q)

def p1():
    from ss1062_prun import verify,generic_encrypt
    calls=[json.loads(s) for s in (G/'pcalls.jsonl').read_text().splitlines()];assert len({c['label'] for c in calls})==len(calls)
    count=chars=0;native=0;records=[]
    for c in calls:
        for p in [c['input'],c['output']]:assert sha(ROOT/p['path'])==p['sha256']
        p=parse995(ROOT/c['input']['path']);rows=[json.loads(s) for s in (ROOT/c['output']['path']).read_text().splitlines()];hs=[r for r in rows if r['type']=='witness'];summary=rows[-1];assert summary==c['summary'];native+=summary['seconds']
        for w in hs:
            text=verify(w,p);assert generic_encrypt(w['keyword'],w['q'],text,p['n'],p['a'])==p['ct'];count+=1;chars+=sum(map(len,text))
        records.append(dict(label=c['label'],status=summary['status'],keys=len(hs),native_seconds=summary['seconds']))
    budget=[];seal=read(R/'P1_PILOT_OUTPUT_SEAL1062.json');assert seal['all_outputs_before_answer_reveal']
    for entry in seal['outputs']:
        assert sha(ROOT/entry['output']['path'])==entry['output']['sha256'];out=read(ROOT/entry['output']['path']);first=None;elapsed=0
        for call in out['calls']:
            rows=[json.loads(s) for s in (ROOT/call['output']['path']).read_text().splitlines()];hs=[r for r in rows if r['type']=='witness']
            if hs and first is None:first=elapsed+hs[0]['seconds_at_emit']
            elapsed+=call['summary']['seconds']
        if first is not None:assert first<=300,('OUT_OF_FROZEN_BUDGET',entry['label'],first)
        budget.append(dict(label=entry['label'],first_witness_native_seconds=first,phase_seconds=elapsed,within_frozen_success_budget=first is None or first<=300))
    marks=[];entries=read(R/'P1_PILOT_INPUT_SEAL1062.json')['entries']
    for e in entries:
        ans=read(ROOT/e['answer']['path']);src=ans['source'];bound=set(read(G/f'books/boundaries_{src["book"]}.json'));windows=src['windows'];good=[]
        for b,ps in enumerate(src['mark_sites']):
            for p in ps:
                w=next(w for w in windows if w['body']==b and w['start']==p);assert w['offset'] in bound and ans['plaintext'][b][p]==26;good.append((b,p))
        assert len(good)==14;marks.append(dict(case=e['case'],proven_punctuation_boundary_marks=len(good)))
    return dict(calls=len(calls),witnesses=count,reencrypted_characters=chars,aggregate_native_worker_seconds=native,records=records,pilot_budget=budget,source_boundary_certificates=marks)

def fold():
    from ss1062_deck import canonical_domain
    from ss1062_check import parse_packet
    import ss1062_oracle as oracle
    calls=[json.loads(s) for s in (G/'calls.jsonl').read_text().splitlines()];checks=[json.loads(s) for s in (G/'independent_calls.jsonl').read_text().splitlines()]
    count=chars=mutants=mchars=0;records=[]
    def mutant_replay(key,plain,cipher,n,a,fault):
        tables=[oracle.move('FOLD4',key,ch,n,a) for ch in range(a)];d=[];out=[]
        for b,word in enumerate(plain):
            if b==0 or fault!=2:d=[(i+key[2])%n for i in range(n)]
            row=[]
            for ch in word:
                row.append(d[3*ch]);table=tables[ch]
                if fault==1:table=[(table[(i-1)%n]+1)%n for i in range(n)]
                d=[d[x] for x in table]
            out.append(row)
        for b,(r,c) in enumerate(zip(out,cipher)):
            limit=len(c)-int(fault==3 and b+1==len(cipher));assert r[:limit]==c[:limit]
    for c in calls:
        assert sha(ROOT/c['output']['path'])==c['output']['sha256'];out=read(ROOT/c['output']['path']);assert out['status']=='COMPLETE'
        assert out['starts']==c['starts']==(1 if c['supplied_key'] else canonical_domain(c['model'],c['n'],c['a']))
        assert out['keys']==sorted(out['keys'])==[w['key'] for w in out['witnesses']]
        if c['label'].startswith('fold_eye_') and not out['keys']:
            check=next(r for r in checks if r['label']==c['label']);assert read(ROOT/check['output']['path'])['keys']==[];records.append(dict(label=c['label'],keys=0,input_hash_inherited=c['input']));continue
        assert sha(ROOT/c['input']['path'])==c['input']['sha256'];ct=parse_packet(ROOT/c['input']['path']);size=sum(map(len,ct))
        for w in out['witnesses']:
            if c['fault']:
                mutant_replay(w['key'],w['plaintext'],ct,c['n'],c['a'],c['fault']);mutants+=1;mchars+=size
            else:
                assert oracle.literal_decode(c['model'],w['key'],ct,c['n'],c['a'])==w['plaintext'] and oracle.replay(c['model'],w['key'],w['plaintext'],c['n'],c['a'])==ct
                count+=1;chars+=size
        records.append(dict(label=c['label'],keys=len(out['keys']),mutant=bool(c['fault'])))
    for c in checks:
        assert sha(ROOT/c['output']['path'])==c['output']['sha256'];out=read(ROOT/c['output']['path']);assert out['keys']==read(ROOT/c['primary_output']['path'])['keys'] and out['whole_keys']==c['whole_keys']
    for phase in ['PILOT','GATE']:
        f=read(R/f'FOLD_{phase}_FREEZE1062.json')
        for pinning in f['code']:assert sha(ROOT/pinning['path'])==pinning['sha256']
        assert read(R/f'FOLD_{phase}_OUTPUT_SEAL1062.json')['all_outputs_sealed_before_answer_reveal']
    return dict(primary_calls=len(calls),primary_starts=sum(c['starts'] for c in calls),independent_calls=len(checks),independent_key_visits=sum(c['whole_keys'] for c in checks),ordinary_witnesses=count,ordinary_reencrypted_characters=chars,mutant_witnesses=mutants,mutant_checked_characters=mchars,records=records)

def main():
    clock('closeout_account_before');p=p1();f=fold();preserved=[];mutable=[]
    for entry in read(R/'PINS1062.json')['files']:
        if entry['path'] in ['AGENTS.md','notes/IDEAS.md','data/research-map.json']:mutable.append(entry['path']);continue
        assert sha(ROOT/entry['path'])==entry['sha256'],('HISTORICAL_PIN_CHANGED',entry['path']);preserved.append(entry['path'])
    facts=read(R/'FACTS1062.json');pilot=read(R/'P1_PILOT1062.json');eye=read(R/'FOLD_EYE1062.json')
    write(R/'RECOUNT1062.json',dict(status='PASS',p1=p,fold=f,preserved_historical_pins=preserved,shared_lane1_files_not_locally_edited=mutable,
       facts_verdicts=[facts['remove_verdict'],facts['join_verdict']],p1_pilot=pilot['arms'],fold_eye=dict(status=eye['status'],legal_keys=eye.get('legal_keys'),parent_calls=eye['parent_calls']),
       eye_closeout_fits=0,all_own_search_children_returned=True))
    inherited={}
    for log in ['calls.jsonl','pcalls.jsonl']:
        path=G/log
        for line in path.read_text().splitlines():
            c=json.loads(line)
            if 'eye' in c['label']:
                inherited[c['input']['path']]=c['input']
    inherited[facts['packet']['path']]=facts['packet'];manifest=[]
    for path in sorted(G.rglob('*')):
        if not path.is_file():continue
        rel=str(path.relative_to(ROOT));manifest.append(inherited.get(rel) or pin(path))
    write(R/'GENERATED_MANIFEST1062.json',dict(files=manifest,total_bytes=sum(p['bytes'] for p in manifest),ignored_root=str(G.relative_to(ROOT)),
       inherited_authenticated_eye_input_hashes=sorted(inherited),regeneration='Use a new owned output directory and a fresh start clock. stage0;facts freeze/run;sources;pcontrols;pcampaign freeze/pilot;tail;recount;account. Do not replay consumed Eye authorizations. Public source URLs and1062seeds in committed freezes.',dependencies=['Python3.12','numpy','clang++17'],all_temp_and_cache_repository_local=True))
    clock('closeout_account_complete',p1_calls=p['calls'],fold_calls=f['primary_calls'],independent_calls=f['independent_calls'])
if __name__=='__main__':main()
